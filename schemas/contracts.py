from typing import Any


def ok_payload(**data: Any) -> dict[str, Any]:
    """Standard success envelope returned by tool handlers."""
    return {"status": "ok", **data}


def error_payload(code: str, message: str, *, retryable: bool = False) -> dict[str, Any]:
    """Standard structured error envelope so Gemini can reason or fall back cleanly."""
    return {
        "status": "error",
        "code": code,
        "retryable": retryable,
        "message": message,
    }
