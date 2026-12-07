"""Client-safe application errors and their HTTP status mapping."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class AppErrorKind(str, Enum):
    """Application error kinds with their HTTP status categories."""

    NOT_FOUND = "not_found"
    FALLBACK = "fallback"
    SERVER_ERROR = "server_error"
    BAD_REQUEST = "bad_request"
    VALIDATION_FAILED = "validation_failed"
    UNAUTHORIZED = "unauthorized"
    CONFLICT = "conflict"
    UNKNOWN = "unknown"
    FORBIDDEN = "forbidden"
    TOO_MANY_REQUESTS = "too_many_requests"
    SERVICE_UNAVAILABLE = "service_unavailable"


_STATUS_CODES: dict[AppErrorKind, int] = {
    AppErrorKind.NOT_FOUND: 404,
    AppErrorKind.FALLBACK: 500,
    AppErrorKind.SERVER_ERROR: 500,
    AppErrorKind.BAD_REQUEST: 400,
    AppErrorKind.VALIDATION_FAILED: 422,
    AppErrorKind.UNAUTHORIZED: 401,
    AppErrorKind.CONFLICT: 409,
    AppErrorKind.UNKNOWN: 500,
    AppErrorKind.FORBIDDEN: 403,
    AppErrorKind.TOO_MANY_REQUESTS: 429,
    AppErrorKind.SERVICE_UNAVAILABLE: 503,
}


@dataclass(frozen=True, slots=True)
class AppError:
    """An immutable application failure with a client-safe message."""

    kind: AppErrorKind
    message: str

    @property
    def status_code(self) -> int:
        """Return the HTTP status associated with this error kind."""
        return _STATUS_CODES[self.kind]

    @classmethod
    def not_found(cls, message: str = "The requested resource was not found.") -> AppError:
        return cls(AppErrorKind.NOT_FOUND, message)

    @classmethod
    def fallback(cls, message: str = "The request could not be completed.") -> AppError:
        return cls(AppErrorKind.FALLBACK, message)

    @classmethod
    def server_error(
        cls,
        message: str = "An unexpected server error occurred.",
    ) -> AppError:
        return cls(AppErrorKind.SERVER_ERROR, message)

    @classmethod
    def bad_request(cls, message: str = "The request is invalid.") -> AppError:
        return cls(AppErrorKind.BAD_REQUEST, message)

    @classmethod
    def validation_failed(
        cls,
        message: str = "Request validation failed.",
    ) -> AppError:
        return cls(AppErrorKind.VALIDATION_FAILED, message)

    @classmethod
    def unauthorized(cls, message: str = "Authentication is required.") -> AppError:
        return cls(AppErrorKind.UNAUTHORIZED, message)

    @classmethod
    def conflict(cls, message: str = "The request conflicts with existing data.") -> AppError:
        return cls(AppErrorKind.CONFLICT, message)

    @classmethod
    def unknown(cls, message: str = "An unexpected server error occurred.") -> AppError:
        return cls(AppErrorKind.UNKNOWN, message)

    @classmethod
    def forbidden(cls, message: str = "The operation is not permitted.") -> AppError:
        return cls(AppErrorKind.FORBIDDEN, message)

    @classmethod
    def too_many_requests(cls, message: str = "Too many requests.") -> AppError:
        return cls(AppErrorKind.TOO_MANY_REQUESTS, message)

    @classmethod
    def service_unavailable(
        cls,
        message: str = "The service is temporarily unavailable.",
    ) -> AppError:
        return cls(AppErrorKind.SERVICE_UNAVAILABLE, message)
