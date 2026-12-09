"""Business logic for writing robot coordinate commands."""

from pathlib import Path

from backend.utils.api_error import AppError
from backend.utils.api_result import Result


COMMAND_FILE = Path(
    "/home/pi/Documentos/mentorpi/mentorpi-base/comandos/MoveRobotXY.txt"
)


class RobotService:
    """Write coordinate commands for the robot-side process to consume."""

    def __init__(self, command_file: Path = COMMAND_FILE) -> None:
        self._command_file = command_file

    def send_coordinates(
        self,
        coordinate_id: int,
        x: float,
        y: float,
        theta: float,
    ) -> Result[dict[str, int | float], AppError]:
        """Atomically replace the command file with the requested coordinates."""
        command = f"{coordinate_id}\n{x},{y},{theta}\n"
        temporary_file = self._command_file.with_name(
            self._command_file.name + ".tmp"
        )

        try:
            self._command_file.parent.mkdir(parents=True, exist_ok=True)
            temporary_file.write_text(command, encoding="utf-8")
            temporary_file.replace(self._command_file)
        except OSError:
            return Result.fail(
                AppError.service_unavailable(
                    "Unable to write the robot coordinate command."
                )
            )

        return Result.ok(
            {"id": coordinate_id, "x": x, "y": y, "theta": theta}
        )

    def reset_robot(self) -> Result[dict[str, bool], AppError]:
        """Write the origin pose to the robot command file."""
        result = self.send_coordinates(2, 0.625, 1.025, -1.5707963267948966)
        if result.is_failure:
            return Result.fail(result.error)
        return Result.ok({"reset": True})
