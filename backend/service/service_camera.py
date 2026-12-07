"""Business logic for capturing camera images."""

from typing import Protocol

from backend.utils.api_error import AppError
from backend.utils.api_result import Result


class CameraHardware(Protocol):
    """Hardware operation required by the camera service."""

    def capture_image(self) -> tuple[bytes, object]: ...


class CameraService:
    """Coordinate image capture through the hardware adapter."""

    def __init__(self, hardware: CameraHardware | None = None) -> None:
        self._hardware = hardware

    def capture_image(self) -> Result[bytes, AppError]:
        """Capture a JPEG, or report that the camera could not provide one."""
        if self._hardware is None:
            return Result.fail(
                AppError.service_unavailable("Camera hardware is not configured.")
            )

        try:
            jpeg, _image_buffer = self._hardware.capture_image()
        except Exception:
            return Result.fail(
                AppError.service_unavailable("Unable to capture an image.")
            )

        if not jpeg:
            return Result.fail(
                AppError.service_unavailable("Camera returned an empty image.")
            )
        return Result.ok(jpeg)
