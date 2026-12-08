"""Business logic for acquiring the client session."""

from backend.repository.repository_session import SessionRepository
from backend.utils.api_error import AppError
from backend.utils.api_result import Result


class SessionService:
    """Coordinate session acquisition requests."""

    def __init__(self, repository: SessionRepository) -> None:
        self._repository = repository

    def is_acquired(self) -> bool:
        """Return whether any IP currently owns the singleton session slot."""
        self.expire_idle()
        return self._repository.has_active_session()

    def authorize_owner(self, ip_address: str) -> bool:
        """Authorize an owner and reset the idle clock for its request."""
        return self._repository.refresh_if_active(ip_address)

    def refresh_activity(self, ip_address: str) -> None:
        """Restart the idle clock when an authorized request finishes."""
        self._repository.refresh_if_active(ip_address)

    def expire_idle(self) -> None:
        """Release a session that has been idle for two minutes."""
        self._repository.expire_idle()

    def acquire(self, ip_address: str) -> Result[dict[str, bool], AppError]:
        """Acquire the empty session slot or return unauthorized if occupied."""
        self.expire_idle()
        if not self._repository.acquire(ip_address):
            return Result.fail(
                AppError.unauthorized(
                    "The session is already acquired by a client IP address."
                )
            )
        return Result.ok({"acquired": True})

    def drop(self, ip_address: str) -> Result[dict[str, bool], AppError]:
        """Remove the active session only when it belongs to this IP."""
        if not self._repository.drop(ip_address):
            return Result.fail(
                AppError.unauthorized(
                    "This client IP does not own the active session."
                )
            )
        return Result.ok({"dropped": True})
