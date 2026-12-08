"""Authorization guards for routes protected by the active client session."""

from fastapi import Request

from backend.service.service_session import SessionService


class SessionAuthorizationError(Exception):
    """Raised when the requesting IP does not meet session access rules."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


def _get_client_ip(request: Request) -> str:
    """Return the request IP or reject requests without a client address."""
    if request.client is None:
        raise SessionAuthorizationError("Client IP address is unavailable.")
    return request.client.host


def _get_session_service(request: Request) -> SessionService:
    """Get the session service configured for the current application."""
    return request.app.state.session_service


def require_unacquired_session(request: Request) -> None:
    """Allow acquisition requests only while the singleton slot is empty."""
    client_ip = _get_client_ip(request)
    request.state.client_ip = client_ip

    if _get_session_service(request).is_acquired():
        raise SessionAuthorizationError(
            "The session is already acquired by a client IP address."
        )


def require_session_owner(request: Request) -> None:
    """Allow protected requests only from the IP that owns the active session."""
    client_ip = _get_client_ip(request)
    request.state.client_ip = client_ip

    if not _get_session_service(request).authorize_owner(client_ip):
        raise SessionAuthorizationError(
            "This client IP does not own the active session."
        )
    request.state.session_owner_ip = client_ip
