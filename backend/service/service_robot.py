"""Business logic for robot movement operations."""

from typing import Protocol

from backend.utils.api_error import AppError
from backend.utils.api_result import Result


class RobotHardware(Protocol):
    """Hardware operations required by the robot service."""

    def reset(self) -> None: ...

    def send_coordinates(self, x: float, y: float) -> None: ...


class RobotService:
    """Coordinate robot commands with the hardware adapter."""

    def __init__(self, hardware: RobotHardware | None = None) -> None:
        self._hardware = hardware

    def reset_robot(self) -> Result[dict[str, bool], AppError]:
        """Reset the robot, or report that its hardware is not configured."""
        if self._hardware is None:
            return Result.fail(
                AppError.service_unavailable("Robot hardware is not configured.")
            )
        self._hardware.reset()
        return Result.ok({"reset": True})

    def send_coordinates(
        self,
        x: float,
        y: float,
    ) -> Result[dict[str, bool], AppError]:
        """Send coordinates to the robot hardware adapter."""
        if self._hardware is None:
            return Result.fail(
                AppError.service_unavailable("Robot hardware is not configured.")
            )
        self._hardware.send_coordinates(x, y)
        return Result.ok({"sent": True})
