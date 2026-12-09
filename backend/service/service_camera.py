"""Business logic for capturing camera images."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    import numpy as np

from backend.utils.api_error import AppError
from backend.utils.api_result import Result


class CameraHardware(Protocol):
    """Hardware operation required by the camera service."""

    def capture_image(self) -> np.ndarray: ...


class CameraService:
    """Coordinate image capture through the hardware adapter."""

    def __init__(self, hardware: CameraHardware | None = None) -> None:
        self._hardware = hardware

    def capture_image(self) -> Result[np.ndarray, AppError]:
        """Capture an RGB buffer, or report a camera failure."""
        if self._hardware is None:
            return Result.fail(
                AppError.service_unavailable("Camera hardware is not configured.")
            )

        try:
            image_buffer = self._hardware.capture_image()
        except Exception:
            return Result.fail(
                AppError.service_unavailable("Unable to capture an image.")
            )

        if image_buffer is None or image_buffer.size == 0:
            return Result.fail(
                AppError.service_unavailable("Camera returned an empty image.")
            )
        return Result.ok(image_buffer)
