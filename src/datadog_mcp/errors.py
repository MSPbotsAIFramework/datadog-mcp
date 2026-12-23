"""Structured error envelope shared by every tool (SOP section 4.2).

Tools never raise exceptions to the caller: upstream failures are caught
and mapped to one of a fixed, small set of error codes, then returned as
a normal (string) tool result so the Agent can branch on `code` and
`retryable` instead of having the call chain interrupted.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

# Fixed error code vocabulary -- do not invent new codes (SOP section 4.2).
NOT_CONFIGURED = "not_configured"
UNAUTHORIZED = "unauthorized"
NOT_FOUND = "not_found"
INVALID_ARGUMENT = "invalid_argument"
RATE_LIMITED = "rate_limited"
UPSTREAM_ERROR = "upstream_error"

_RETRYABLE = {RATE_LIMITED, UPSTREAM_ERROR}


class UpstreamError(Exception):
    """Raised by api_client.py for any non-2xx Datadog response.

    Carries the HTTP status code so the tool layer can map it to the
    fixed error-code vocabulary without re-parsing the exception message.
    """

    def __init__(self, status_code: int, message: str, *, write: bool = False) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.write = write  # raised for a change: worded by write_error(), never retryable except 429

    def to_envelope(self) -> str:
        """Used by the generated-tool template for changes (exc.write is true)."""
        return from_upstream_error(self)


@dataclass(frozen=True)
class ToolError:
    code: str
    message: str
    retryable: bool

    def to_json(self) -> str:
        return json.dumps(
            {
                "error": {
                    "code": self.code,
                    "message": self.message,
                    "retryable": self.retryable,
                }
            },
            separators=(",", ":"),
            ensure_ascii=False,
        )


def from_status_code(status_code: int, message: str) -> ToolError:
    """Map an upstream HTTP status code to the fixed error-code vocabulary."""
    if status_code in (401, 403):
        code = UNAUTHORIZED
    elif status_code == 404:
        code = NOT_FOUND
    elif status_code in (400, 422):
        code = INVALID_ARGUMENT
    elif status_code == 429:
        code = RATE_LIMITED
    elif status_code >= 500:
        code = UPSTREAM_ERROR
    else:
        code = UPSTREAM_ERROR
    return ToolError(code=code, message=message, retryable=code in _RETRYABLE)


def not_configured(message: str) -> str:
    return ToolError(NOT_CONFIGURED, message, retryable=False).to_json()


def invalid_argument(message: str) -> str:
    return ToolError(INVALID_ARGUMENT, message, retryable=False).to_json()


def from_upstream_error(exc: UpstreamError) -> str:
    if exc.write:
        return write_error(exc.status_code, exc.message).to_json()
    return from_status_code(exc.status_code, exc.message).to_json()


UNKNOWN_RESULT = (
    "Result unknown: the change may already have been carried out. "
    "Check in Datadog first; do not run it again before that."
)
NOT_CARRIED_OUT = (
    "Not carried out: Datadog is rate limiting (HTTP 429). Nothing was changed. "
    "Wait a moment, then it can be sent again."
)


def write_error(status_code: int, message: str) -> ToolError:
    """Error for a change that is sent once: 429 = not carried out (retry ok),
    other 4xx = Datadog's own reason, anything else (timeout, 3xx, 5xx, bad body) = outcome unknown."""
    if status_code == 429:
        return ToolError(RATE_LIMITED, NOT_CARRIED_OUT, retryable=True)
    if 400 <= status_code < 500 and status_code != 408:
        return ToolError(from_status_code(status_code, message).code, message, retryable=False)
    return ToolError(UPSTREAM_ERROR, UNKNOWN_RESULT, retryable=False)
