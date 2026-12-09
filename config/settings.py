from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    cost_mode: str = os.getenv("COST_MODE", "ZERO_COST_0USD")
    model_name: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemma_model: str = os.getenv("GEMMA_MODEL", "gemma-3-4b-it")
    gemma_base_url: str = os.getenv("GEMMA_BASE_URL", "http://host.docker.internal:11434/v1")
    gemma_api_key: str = os.getenv("GEMMA_API_KEY", "local-gemma-zero-cost")
    use_adk: bool = os.getenv("USE_ADK", "true").lower() in {"1", "true", "yes"}
    max_turns: int = int(os.getenv("MAX_TURNS", "6"))
    trace_path: Path = Path(os.getenv("TRACE_PATH", "logs/traces.jsonl"))
    default_recipient: str = os.getenv("DEFAULT_ALERT_EMAIL", "commuter.ops@example.ca")
    compliance_regime: str = os.getenv("COMPLIANCE_REGIME", "CA-NB-RTIPPA-PIPEDA")
    default_language: str = os.getenv("DEFAULT_LANGUAGE", "en")
    retention_hours: int = int(os.getenv("RETENTION_HOURS", "24"))

    push_webhook_url: str = os.getenv("PUSH_WEBHOOK_URL", "")
    push_webhook_token: str = os.getenv("PUSH_WEBHOOK_TOKEN", "")
    smtp_host: str = os.getenv("SMTP_HOST", "")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_user: str = os.getenv("SMTP_USER", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    smtp_from: str = os.getenv("SMTP_FROM", "alerts@brunswick.example.ca")


SETTINGS = Settings()
