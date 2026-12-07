"""Business logic for ultrasonic sensor readings."""

from typing import Protocol

from backend.utils.api_error import AppError
from backend.utils.api_result import Result


class UltrasonicHardware(Protocol):
    """Hardware operation required by the ultrasonic service."""

    def read_distance_cm(self, sensor_id: int) -> float: ...


class UltrasonicService:
    """Read distance measurements from the ultrasonic hardware adapter."""

    def __init__(self, hardware: UltrasonicHardware | None = None) -> None:
        self._hardware = hardware

    def read_distance(
        self,
        sensor_id: int,
    ) -> Result[dict[str, int | float], AppError]:
        """Return one configured sensor's distance reading in centimeters."""
        if sensor_id not in (1, 2):
            return Result.fail(
                AppError.not_found("Invalid sensor ID. Use 1 or 2.")
            )
        if self._hardware is None:
            return Result.fail(
                AppError.service_unavailable(
                    "Ultrasonic hardware is not configured."
                )
            )
        try:
            distance_cm = self._hardware.read_distance_cm(sensor_id)
        except Exception:
            return Result.fail(
                AppError.service_unavailable(
                    f"Unable to read ultrasonic sensor {sensor_id}."
                )
            )
        return Result.ok({"sensor_id": sensor_id, "distance_cm": distance_cm})
