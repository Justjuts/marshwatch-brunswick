from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
from typing import Any

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RE = re.compile(r"(?<!\w)(\+?\d[\d\s\-().]{7,}\d)(?!\w)")


def _scrub_value(val: Any, *, is_recipient: bool = False) -> Any:
    if is_recipient and isinstance(val, str):
        return "[REDACTED_RECIPIENT]"
    if isinstance(val, str):
        scrubbed = _EMAIL_RE.sub("[REDACTED_EMAIL]", val)
        return _PHONE_RE.sub("[REDACTED_PHONE]", scrubbed)
    if isinstance(val, list):
        return [_scrub_value(item) for item in val]
    if isinstance(val, dict):
        return {k: _scrub_value(v, is_recipient=(k == "recipient")) for k, v in val.items()}
    return val


class JsonlTracer:
    """Append-only structured trace logger with retention pruning and PII scrubbing."""

    def __init__(self, trace_path: Path, retention_hours: int = 24) -> None:
        self.trace_path = trace_path
        self.retention_hours = max(1, int(retention_hours))
        self.trace_path.parent.mkdir(parents=True, exist_ok=True)

    def prune_expired(self) -> None:
        if not self.trace_path.exists():
            return
        cutoff = datetime.now(timezone.utc) - timedelta(hours=self.retention_hours)
        kept: list[str] = []
        for line in self.trace_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                ts = datetime.fromisoformat(obj.get("timestamp", ""))
                if ts.tzinfo is None:
                    ts = ts.replace(tzinfo=timezone.utc)
                if ts >= cutoff:
                    kept.append(line)
            except Exception:
                continue
        self.trace_path.write_text(("\n".join(kept) + "\n") if kept else "", encoding="utf-8")

    def record(
        self,
        *,
        run_id: str,
        agent: str,
        turn: int,
        tool: str,
        args: dict[str, Any] | None,
        status: str,
        latency_ms: int,
        tokens_in: int = 0,
        tokens_out: int = 0,
        reason: str | None = None,
        extra: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        self.prune_expired()
        event: dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "run_id": run_id,
            "agent": agent,
            "turn": turn,
            "tool": tool,
            "args": _scrub_value(args or {}),
            "status": status,
            "latency_ms": latency_ms,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "governance": "CA-NB-RTIPPA-PIPEDA",
        }
        if reason:
            event["reason"] = reason
        if extra:
            event["meta"] = _scrub_value(extra)
        with self.trace_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=False) + "\n")
        return event
