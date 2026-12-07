"""Business logic for servo-driven gate control."""

from typing import Protocol

from backend.utils.api_error import AppError
from backend.utils.api_result import Result


class ServoHardware(Protocol):
    """Hardware operations required by the servo service."""

    def open_gate(self) -> None: ...

    def close_gate(self) -> None: ...


class ServoService:
    """Coordinate gate commands with the servo hardware adapter."""

    def __init__(self, hardware: ServoHardware | None = None) -> None:
        self._hardware = hardware

    def open_gate(self) -> Result[dict[str, bool], AppError]:
        """Open the gate, or report that servo hardware is not configured."""
        if self._hardware is None:
            return Result.fail(
                AppError.service_unavailable("Servo hardware is not configured.")
            )
        try:
            self._hardware.open_gate()
        except Exception:
            return Result.fail(
                AppError.service_unavailable("Unable to open the gate.")
            )
        return Result.ok({"open": True})

    def close_gate(self) -> Result[dict[str, bool], AppError]:
        """Close the gate, or report that servo hardware is not configured."""
        if self._hardware is None:
            return Result.fail(
                AppError.service_unavailable("Servo hardware is not configured.")
            )
        try:
            self._hardware.close_gate()
        except Exception:
            return Result.fail(
                AppError.service_unavailable("Unable to close the gate.")
            )
        return Result.ok({"open": False})
