"""Business logic for acquiring the client session."""

from backend.repository.repository_session import SessionRepository
from backend.utils.api_error import AppError
from backend.utils.api_result import Result


class SessionService:
    """Coordinate session acquisition requests."""

    def __init__(self, repository: SessionRepository) -> None:
        self._repository = repository

    def acquire(self, ip_address: str) -> Result[dict[str, str | bool], AppError]:
        """Acquire the session or return a conflict for a different IP."""
        if not self._repository.acquire(ip_address):
            return Result.fail(
                AppError.conflict(
                    "The session is already acquired by another IP address."
                )
            )
        return Result.ok({"acquired": True, "ip_address": ip_address})

    def drop(self, ip_address: str) -> Result[dict[str, bool], AppError]:
        """Remove the active session when it belongs to this IP."""
        if not self._repository.drop(ip_address):
            return Result.fail(
                AppError.not_found("No active session exists for this IP address.")
            )
        return Result.ok({"dropped": True})
