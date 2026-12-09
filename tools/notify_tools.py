from email.message import EmailMessage
import ipaddress
import json
import os
import re
import smtplib
import socket
import ssl
from typing import Any
from urllib.parse import urlparse
import urllib.request
from schemas.contracts import error_payload, ok_payload

_CTRL_RE = re.compile(r"[\r\n\x00-\x1f\x7f]")
_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def _clean_single_line(value: str, max_len: int) -> str:
    return _CTRL_RE.sub(" ", value).strip()[:max_len]


def _validate_public_https_url(raw_url: str) -> str | None:
    parsed = urlparse(raw_url.strip())
    if parsed.scheme.lower() != "https" or not parsed.hostname:
        return None
    if parsed.username or parsed.password:
        return None
    host = parsed.hostname.lower().rstrip(".")
    if host == "localhost" or host.endswith((".local", ".internal", ".localhost")):
        return None
    port = parsed.port or 443
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except socket.gaierror:
        return None
    if not infos:
        return None
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            return None
    return raw_url.strip()


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class AlertDispatcher:
    """Idempotent dispatch for push webhooks and STARTTLS advisory emails."""

    def __init__(
        self,
        *,
        webhook_url: str | None = None,
        webhook_token: str | None = None,
        smtp_host: str | None = None,
        smtp_port: int | None = None,
        smtp_user: str | None = None,
        smtp_password: str | None = None,
        smtp_from: str | None = None,
    ) -> None:
        self._sent_push: dict[str, dict[str, Any]] = {}
        self._sent_email: dict[str, dict[str, Any]] = {}

        self.webhook_url = (
            webhook_url if webhook_url is not None else os.getenv("PUSH_WEBHOOK_URL", "")
        ).strip()
        self.webhook_token = (
            webhook_token if webhook_token is not None else os.getenv("PUSH_WEBHOOK_TOKEN", "")
        ).strip()
        self.smtp_host = (
            smtp_host if smtp_host is not None else os.getenv("SMTP_HOST", "")
        ).strip()
        self.smtp_port = int(
            smtp_port if smtp_port is not None else os.getenv("SMTP_PORT", "587")
        )
        self.smtp_user = (
            smtp_user if smtp_user is not None else os.getenv("SMTP_USER", "")
        ).strip()
        self.smtp_password = (
            smtp_password if smtp_password is not None else os.getenv("SMTP_PASSWORD", "")
        )
        self.smtp_from = (
            smtp_from
            if smtp_from is not None
            else os.getenv("SMTP_FROM", "alerts@brunswick.example.ca")
        ).strip()

    def _post_webhook(self, alert_id: str, title: str, body: str) -> None:
        safe_url = _validate_public_https_url(self.webhook_url)
        if not safe_url:
            raise ValueError("PUSH_WEBHOOK_URL must be a public https:// endpoint.")

        payload = json.dumps(
            {
                "alert_id": alert_id,
                "title": title,
                "body": body,
                "source": "marshwatch-brunswick",
            },
            ensure_ascii=False,
        ).encode("utf-8")

        headers = {"Content-Type": "application/json"}
        if self.webhook_token:
            headers["Authorization"] = f"Bearer {_clean_single_line(self.webhook_token, 512)}"

        req = urllib.request.Request(safe_url, data=payload, headers=headers, method="POST")
        opener = urllib.request.build_opener(
            urllib.request.HTTPSHandler(context=ssl.create_default_context()),
            _NoRedirectHandler(),
        )
        with opener.open(req, timeout=6.0) as resp:
            if resp.status >= 400:
                raise RuntimeError(f"Webhook returned HTTP {resp.status}")

    def _send_smtp(self, alert_id: str, recipient: str, subject: str, body: str) -> None:
        msg = EmailMessage()
        msg["From"] = self.smtp_from
        msg["To"] = recipient
        msg["Subject"] = subject
        msg["X-Alert-ID"] = alert_id
        msg.set_content(body)

        ctx = ssl.create_default_context()
        with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=8.0) as server:
            server.ehlo()
            server.starttls(context=ctx)
            server.ehlo()
            if self.smtp_user and self.smtp_password:
                server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)

    def send_push_notification(
        self, alert_id: str, title: str, body: str
    ) -> dict[str, Any]:
        if not isinstance(alert_id, str) or not alert_id.strip():
            return error_payload("MISSING_ALERT_ID", "alert_id is required.")
        if (
            not isinstance(title, str)
            or not isinstance(body, str)
            or not title.strip()
            or not body.strip()
        ):
            return error_payload("INVALID_NOTIFICATION", "title and body are required.")

        key = _clean_single_line(alert_id, 64)
        clean_title = _clean_single_line(title, 160)
        clean_body = body.replace("\r\n", "\n").replace("\r", "\n").strip()[:2000]

        if key in self._sent_push:
            existing = dict(self._sent_push[key])
            existing["deduplicated"] = True
            return existing

        transport = "simulated"
        if self.webhook_url:
            try:
                self._post_webhook(key, clean_title, clean_body)
                transport = "https_webhook"
            except Exception as exc:
                return error_payload("PUSH_DELIVERY_FAILED", str(exc), retryable=True)

        record = ok_payload(
            channel="push_notification",
            transport=transport,
            alert_id=key,
            title=clean_title,
            body=clean_body,
            delivered=True,
            deduplicated=False,
        )
        self._sent_push[key] = record
        return dict(record)

    def send_advisory_email(
        self, alert_id: str, recipient: str, subject: str, body: str
    ) -> dict[str, Any]:
        if not isinstance(alert_id, str) or not alert_id.strip():
            return error_payload("MISSING_ALERT_ID", "alert_id is required.")
        if not isinstance(recipient, str) or not _EMAIL_RE.match(recipient.strip()):
            return error_payload("INVALID_RECIPIENT", "A valid recipient email is required.")
        if (
            not isinstance(subject, str)
            or not isinstance(body, str)
            or not subject.strip()
            or not body.strip()
        ):
            return error_payload("INVALID_EMAIL", "subject and body are required.")

        key = _clean_single_line(alert_id, 64)
        clean_recipient = _clean_single_line(recipient.lower(), 254)
        clean_subject = _clean_single_line(subject, 200)
        clean_body = body.replace("\r\n", "\n").replace("\r", "\n").strip()[:8000]

        dedup_key = f"{key}:{clean_recipient}"
        if dedup_key in self._sent_email:
            existing = dict(self._sent_email[dedup_key])
            existing["deduplicated"] = True
            return existing

        transport = "simulated"
        if self.smtp_host:
            try:
                self._send_smtp(key, clean_recipient, clean_subject, clean_body)
                transport = "smtp_starttls"
            except Exception as exc:
                return error_payload("EMAIL_DELIVERY_FAILED", str(exc), retryable=True)

        record = ok_payload(
            channel="email",
            transport=transport,
            alert_id=key,
            recipient=clean_recipient,
            subject=clean_subject,
            body=clean_body,
            delivered=True,
            deduplicated=False,
        )
        self._sent_email[dedup_key] = record
        return dict(record)
