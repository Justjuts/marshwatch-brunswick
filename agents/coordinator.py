from dataclasses import dataclass, field
import json
import time
from typing import Any, Callable
from urllib.parse import urlparse
import urllib.request
import uuid
from config.settings import SETTINGS
from observability.tracer import JsonlTracer
from schemas.contracts import error_payload
from tools.notify_tools import AlertDispatcher
from tools.road_tools import assess_brunswick_road_security, recommend_practical_brunswick_route

try:
    from google.adk.agents import Agent as AdkAgent  # type: ignore
    ADK_AVAILABLE = True
except Exception:
    AdkAgent = None
    ADK_AVAILABLE = False


@dataclass
class AdvisoryRunResult:
    run_id: str
    summary: str
    turns_used: int
    used_fallback: bool = False
    engine: str = "gemma-adk-zerocost"
    cost_usd: float = 0.0
    tool_calls: list[dict[str, Any]] = field(default_factory=list)


class BrunswickCoordinator:
    def __init__(
        self,
        *,
        tracer: JsonlTracer | None = None,
        dispatcher: AlertDispatcher | None = None,
        max_turns: int | None = None,
        gemma_model: str | None = None,
        gemma_base_url: str | None = None,
    ) -> None:
        self.tracer = tracer or JsonlTracer(SETTINGS.trace_path, retention_hours=SETTINGS.retention_hours)
        self.dispatcher = dispatcher or AlertDispatcher()
        self.max_turns = max_turns if max_turns is not None else SETTINGS.max_turns
        self.gemma_model = gemma_model or SETTINGS.gemma_model
        self.gemma_base_url = (gemma_base_url or SETTINGS.gemma_base_url).rstrip("/")
        self.handlers: dict[str, Callable[..., dict[str, Any]]] = {
            "assess_brunswick_road_security": assess_brunswick_road_security,
            "recommend_practical_brunswick_route": recommend_practical_brunswick_route,
            "send_push_notification": self.dispatcher.send_push_notification,
            "send_advisory_email": self.dispatcher.send_advisory_email,
        }
        self.adk_agent = (
            AdkAgent(
                name="marshwatch_brunswick_adk_agent",
                model=self.gemma_model,
                description="Road security, practical route, and idempotent dual dispatch agent.",
                tools=list(self.handlers.values()),
            )
            if (SETTINGS.use_adk and ADK_AVAILABLE)
            else None
        )

    def _exec_tool(
        self,
        *,
        run_id: str,
        turn: int,
        name: str,
        args: dict[str, Any],
        log: list[dict[str, Any]],
    ) -> dict[str, Any]:
        t0 = time.perf_counter()
        fn = self.handlers.get(name)
        if fn is None:
            payload = error_payload("UNKNOWN_TOOL", f"Tool '{name}' not allowed.")
            status, reason = "error", "UNKNOWN_TOOL"
        else:
            try:
                payload = fn(**args)
                status = payload.get("status", "ok")
                reason = payload.get("code") if status == "error" else None
            except Exception as exc:
                payload = error_payload("TOOL_EXCEPTION", str(exc), retryable=True)
                status, reason = "error", "TOOL_EXCEPTION"
        ms = int((time.perf_counter() - t0) * 1000)
        self.tracer.record(
            run_id=run_id,
            agent="BrunswickGemmaADK",
            turn=turn,
            tool=name,
            args=args,
            status=status,
            latency_ms=ms,
            reason=reason,
        )
        log.append({"turn": turn, "tool": name, "status": status, "payload": payload})
        return payload

    def _deterministic_fallback(
        self,
        *,
        run_id: str,
        turn: int,
        alert_id: str,
        origin: str,
        destination: str,
        zone: str,
        rainfall_mm_per_hr: float,
        tide_status: str,
        recipient: str,
        reason: str,
        result_log: list[dict[str, Any]],
    ) -> AdvisoryRunResult:
        t0 = time.perf_counter()
        sec = self._exec_tool(
            run_id=run_id,
            turn=turn,
            name="assess_brunswick_road_security",
            args={"zone": zone, "rainfall_mm_per_hr": rainfall_mm_per_hr, "tide_status": tide_status},
            log=result_log,
        )
        route = self._exec_tool(
            run_id=run_id,
            turn=turn,
            name="recommend_practical_brunswick_route",
            args={
                "origin": origin,
                "destination": destination,
                "zone": zone,
                "rainfall_mm_per_hr": rainfall_mm_per_hr,
                "tide_status": tide_status,
            },
            log=result_log,
        )

        sec_status = sec.get("security_status", "CAUTION")
        flagged = sec.get("flagged_segments", [])
        rec_route = route.get("recommended_route", "")
        avoid_list = route.get("avoid_segments", [])
        extra_min = route.get("estimated_extra_minutes", 0)

        push_res = self._exec_tool(
            run_id=run_id,
            turn=turn,
            name="send_push_notification",
            args={
                "alert_id": alert_id,
                "title": f"[{sec_status}] {zone}",
                "body": f"{sec_status} | {rec_route} (+{extra_min} min)",
            },
            log=result_log,
        )
        email_res = self._exec_tool(
            run_id=run_id,
            turn=turn,
            name="send_advisory_email",
            args={
                "alert_id": alert_id,
                "recipient": recipient,
                "subject": f"Advisory [{alert_id}] - {sec_status}",
                "body": (
                    f"SECURITY: {sec_status} | Flagged: {', '.join(flagged) or 'None'}\n"
                    f"ROUTE: {rec_route} | Avoid: {', '.join(avoid_list) or 'None'} | Extra: +{extra_min} min"
                ),
            },
            log=result_log,
        )

        ms = int((time.perf_counter() - t0) * 1000)
        self.tracer.record(
            run_id=run_id,
            agent="BrunswickGemmaADK",
            turn=turn,
            tool="deterministic_fallback",
            args={"alert_id": alert_id, "zone": zone},
            status="fallback_triggered",
            latency_ms=ms,
            reason=reason,
        )

        summary = (
            f"Fallback ({reason}) for {alert_id}: {sec_status} | {rec_route} | +{extra_min} min | "
            f"push={push_res.get('status')} email={email_res.get('status')}"
        )
        return AdvisoryRunResult(
            run_id=run_id,
            summary=summary,
            turns_used=turn,
            used_fallback=True,
            engine="gemma-adk-zerocost",
            cost_usd=0.0,
            tool_calls=result_log,
        )

    def _query_gemma_note(self, prompt: str) -> str | None:
        parsed = urlparse(self.gemma_base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            return None
        req = urllib.request.Request(
            f"{self.gemma_base_url}/chat/completions",
            data=json.dumps({
                "model": self.gemma_model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1,
                "max_tokens": 160,
            }).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {SETTINGS.gemma_api_key}"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=2.5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return (data.get("choices") or [{}])[0].get("message", {}).get("content")
        except Exception:
            return None

    def run(
        self,
        *,
        alert_id: str,
        origin: str,
        destination: str,
        zone: str,
        rainfall_mm_per_hr: float,
        tide_status: str = "HIGH_TIDE",
        recipient: str | None = None,
        mock: bool = True,
    ) -> AdvisoryRunResult:
        run_id = uuid.uuid4().hex[:8]
        target_email = recipient or SETTINGS.default_recipient
        tool_log: list[dict[str, Any]] = []

        sec = self._exec_tool(
            run_id=run_id,
            turn=1,
            name="assess_brunswick_road_security",
            args={"zone": zone, "rainfall_mm_per_hr": rainfall_mm_per_hr, "tide_status": tide_status},
            log=tool_log,
        )
        route = self._exec_tool(
            run_id=run_id,
            turn=1,
            name="recommend_practical_brunswick_route",
            args={
                "origin": origin,
                "destination": destination,
                "zone": zone,
                "rainfall_mm_per_hr": rainfall_mm_per_hr,
                "tide_status": tide_status,
            },
            log=tool_log,
        )

        sec_status = sec.get("security_status", "CAUTION")
        flagged = sec.get("flagged_segments", [])
        rec_route = route.get("recommended_route", "")
        avoid_list = route.get("avoid_segments", [])
        extra_min = route.get("estimated_extra_minutes", 0)

        push_res = self._exec_tool(
            run_id=run_id,
            turn=2,
            name="send_push_notification",
            args={
                "alert_id": alert_id,
                "title": f"[{sec_status}] {zone}",
                "body": f"{sec_status} | {rec_route} (+{extra_min} min)",
            },
            log=tool_log,
        )
        email_res = self._exec_tool(
            run_id=run_id,
            turn=2,
            name="send_advisory_email",
            args={
                "alert_id": alert_id,
                "recipient": target_email,
                "subject": f"Advisory [{alert_id}] - {sec_status}",
                "body": (
                    f"SECURITY: {sec_status} | Flagged: {', '.join(flagged) or 'None'}\n"
                    f"ROUTE: {rec_route} | Avoid: {', '.join(avoid_list) or 'None'} | Extra: +{extra_min} min"
                ),
            },
            log=tool_log,
        )

        gemma_note = None if mock else self._query_gemma_note(
            f"Summarize strictly from input: status={sec_status}, route={rec_route}, extra_min={extra_min}."
        )

        summary = (
            f"[{self.gemma_model} | ADK={'on' if self.adk_agent else 'off'} | $0.00] "
            f"Alert {alert_id}: {sec_status} | {rec_route} | +{extra_min} min | "
            f"push={push_res.get('status')}(dedup={push_res.get('deduplicated')}) "
            f"email={email_res.get('status')}(dedup={email_res.get('deduplicated')})"
            + (f"\nGemma note: {gemma_note.strip()}" if gemma_note else "")
        )

        return AdvisoryRunResult(
            run_id=run_id,
            summary=summary,
            turns_used=min(2, max(1, self.max_turns)),
            used_fallback=gemma_note is None and not mock,
            engine="gemma-adk-zerocost",
            cost_usd=0.0,
            tool_calls=tool_log,
        )
