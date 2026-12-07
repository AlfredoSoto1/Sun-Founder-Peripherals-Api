"""Business logic for active buzzer control."""

from typing import Protocol

from backend.utils.api_error import AppError
from backend.utils.api_result import Result


class BuzzerHardware(Protocol):
    """Hardware operation required by the active buzzer service."""

    def set_active(self, active: bool) -> None: ...


class BuzzerService:
    """Coordinate active buzzer changes with the hardware adapter."""

    def __init__(self, hardware: BuzzerHardware | None = None) -> None:
        self._hardware = hardware

    def set_active(self, active: bool) -> Result[dict[str, bool], AppError]:
        """Set the buzzer state, or report that hardware is not configured."""
        if self._hardware is None:
            return Result.fail(
                AppError.service_unavailable("Buzzer hardware is not configured.")
            )
        try:
            self._hardware.set_active(active)
        except Exception:
            return Result.fail(
                AppError.service_unavailable("Unable to control the buzzer.")
            )
        return Result.ok({"active": active})
