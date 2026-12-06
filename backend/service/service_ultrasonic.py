"""Business logic for ultrasonic sensor readings."""

from typing import Protocol

from backend.utils.api_error import AppError
from backend.utils.api_result import Result


class UltrasonicHardware(Protocol):
    """Hardware operation required by the ultrasonic service."""

    def read_distance_cm(self) -> float: ...


class UltrasonicService:
    """Read distance measurements from the ultrasonic hardware adapter."""

    def __init__(self, hardware: UltrasonicHardware | None = None) -> None:
        self._hardware = hardware

    def read_distance(self) -> Result[dict[str, float], AppError]:
        """Return a distance reading in centimeters."""
        if self._hardware is None:
            return Result.fail(
                AppError.service_unavailable(
                    "Ultrasonic hardware is not configured."
                )
            )
        return Result.ok({"distance_cm": self._hardware.read_distance_cm()})
