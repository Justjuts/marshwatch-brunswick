import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
from agents.coordinator import BrunswickCoordinator
from observability.tracer import JsonlTracer
from tools.notify_tools import AlertDispatcher
from tools.road_tools import assess_brunswick_road_security, recommend_practical_brunswick_route


class MarshWatchWorkflowTests(unittest.TestCase):
    def test_mock_workflow_dispatches_push_and_email_and_writes_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            trace_file = Path(tmpdir) / "traces.jsonl"
            coordinator = BrunswickCoordinator(tracer=JsonlTracer(trace_file))
            result = coordinator.run(
                alert_id="BWK-TEST-101",
                origin="Newcastle St & Marsh Edge",
                destination="Glynn County Civic Hub",
                zone="Lanier Blvd & Marsh Edge",
                rainfall_mm_per_hr=44.0,
                tide_status="KING_TIDE",
                recipient="alerts@brunswick.example.ca",
                mock=True,
            )

            called_tools = [entry["tool"] for entry in result.tool_calls]
            self.assertIn("assess_brunswick_road_security", called_tools)
            self.assertIn("recommend_practical_brunswick_route", called_tools)
            self.assertIn("send_push_notification", called_tools)
            self.assertIn("send_advisory_email", called_tools)

            lines = trace_file.read_text(encoding="utf-8").strip().splitlines()
            self.assertGreaterEqual(len(lines), 4)
            for line in lines:
                parsed = json.loads(line)
                self.assertEqual(parsed["run_id"], result.run_id)
                self.assertIn("status", parsed)
                if parsed.get("tool") == "send_advisory_email":
                    self.assertEqual(parsed.get("args", {}).get("recipient"), "[REDACTED_RECIPIENT]")

    def test_idempotent_notifications_and_structured_errors(self) -> None:
        dispatcher = AlertDispatcher()
        first = dispatcher.send_push_notification("ALERT-9", "Flood Caution", "Use high road")
        second = dispatcher.send_push_notification("ALERT-9", "Flood Caution", "Use high road")
        self.assertEqual(first["status"], "ok")
        self.assertFalse(first["deduplicated"])
        self.assertTrue(second["deduplicated"])

        bad_rain = assess_brunswick_road_security("Lanier Blvd", -5.0)
        self.assertEqual(bad_rain["status"], "error")
        self.assertEqual(bad_rain["code"], "INVALID_RAINFALL")

        route = recommend_practical_brunswick_route("Downtown Brunswick", "St. Simons Island", "Torras Causeway Approach", 40.0, "HIGH_TIDE")
        self.assertEqual(route["status"], "ok")
        self.assertGreater(route["estimated_extra_minutes"], 0)

    def test_max_turns_triggers_deterministic_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            trace_file = Path(tmpdir) / "traces.jsonl"
            coordinator = BrunswickCoordinator(tracer=JsonlTracer(trace_file), max_turns=2)
            result = coordinator._deterministic_fallback(
                run_id="fb-001",
                turn=2,
                alert_id="BWK-FB-1",
                origin="Downtown Brunswick",
                destination="St. Simons Island",
                zone="Torras Causeway Approach",
                rainfall_mm_per_hr=45.0,
                tide_status="FLOOD_STAGE",
                recipient="ops@brunswick.example.ca",
                reason="MAX_TURNS_REACHED",
                result_log=[],
            )
            self.assertTrue(result.used_fallback)
            lines = [json.loads(line) for line in trace_file.read_text(encoding="utf-8").splitlines()]
            self.assertTrue(any(entry["status"] == "fallback_triggered" for entry in lines))


    def test_webhook_ssrf_targets_are_rejected(self) -> None:
        blocked_urls = [
            "http://example.com/hook",
            "https://127.0.0.1:8443/hook",
            "https://localhost/hook",
            "https://169.254.169.254/latest/meta-data/",
            "https://10.0.0.5/internal-hook",
        ]
        for idx, bad_url in enumerate(blocked_urls):
            with mock.patch("socket.getaddrinfo", return_value=[]):
                dispatcher = AlertDispatcher(webhook_url=bad_url)
                res = dispatcher.send_push_notification(
                    f"SSRF-{idx}", "Flood Alert", "Avoid low causeway"
                )
            self.assertEqual(res["status"], "error")
            self.assertEqual(res["code"], "PUSH_DELIVERY_FAILED")
            self.assertTrue(res.get("retryable", False))

    def test_smtp_failure_returns_structured_retryable_error(self) -> None:
        dispatcher = AlertDispatcher(
            smtp_host="smtp.example.ca",
            smtp_port=587,
            smtp_from="alerts@brunswick.example.ca",
        )
        with mock.patch("smtplib.SMTP", side_effect=ConnectionRefusedError("SMTP refused")) as mock_smtp:
            res = dispatcher.send_advisory_email(
                "SMTP-ERR-1",
                "commuter.ops@example.ca",
                "MarshWatch Advisory",
                "Security Road Warning: Lanier Blvd closed.",
            )
            mock_smtp.assert_called_once()
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["code"], "EMAIL_DELIVERY_FAILED")
        self.assertTrue(res.get("retryable", False))


if __name__ == "__main__":
    unittest.main()
