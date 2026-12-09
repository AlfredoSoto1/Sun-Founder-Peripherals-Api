"""USB camera capture operations for Raspberry Pi and Linux systems."""

from __future__ import annotations

import glob
import logging
import os
from threading import Lock
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import numpy as np


IMAGE_WIDTH = 1920
IMAGE_HEIGHT = 1080
WARMUP_FRAMES = 10
JPEG_QUALITY = 95

_camera_lock = Lock()
_logger = logging.getLogger(__name__)


class RaspberryPiCamera:
    """Capture one JPEG image and its RGB pixel buffer from a USB camera."""

    def capture_image(self) -> tuple[bytes, np.ndarray]:
        """Return a JPEG and RGB buffer captured from the connected camera."""
        try:
            import cv2
        except ImportError as error:
            raise RuntimeError(
                "Camera support dependencies are unavailable."
            ) from error

        with _camera_lock:
            devices = _find_camera_devices()
            if not devices:
                raise RuntimeError("No USB camera detected.")

            for device in devices:
                camera = cv2.VideoCapture(device, cv2.CAP_V4L2)
                try:
                    if not camera.isOpened():
                        continue

                    camera.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
                    camera.set(cv2.CAP_PROP_FRAME_WIDTH, IMAGE_WIDTH)
                    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, IMAGE_HEIGHT)

                    frame = None
                    success = False
                    for _ in range(WARMUP_FRAMES):
                        success, frame = camera.read()

                    if not success or frame is None:
                        continue

                    actual_height, actual_width = frame.shape[:2]
                    if (actual_width, actual_height) != (IMAGE_WIDTH, IMAGE_HEIGHT):
                        _logger.warning(
                            "Camera %s returned %sx%s; requested %sx%s. "
                            "Check supported formats with v4l2-ctl --list-formats-ext -d %s.",
                            device, actual_width, actual_height,
                            IMAGE_WIDTH, IMAGE_HEIGHT, device,
                        )

                    success, jpeg = cv2.imencode(
                        ".jpg",
                        frame,
                        [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY],
                    )
                    if not success:
                        raise RuntimeError("JPEG encoding failed.")

                    image_buffer = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    return jpeg.tobytes(), image_buffer
                except cv2.error as error:
                    raise RuntimeError(f"OpenCV camera error: {error}") from error
                finally:
                    camera.release()

            raise RuntimeError("Could not capture an image from any USB camera.")

    def close(self) -> None:
        """No persistent camera handle is held between captures."""


def _find_camera_devices() -> list[str]:
    """Find V4L2 USB camera paths through Linux device discovery."""
    devices = sorted(glob.glob("/dev/v4l/by-id/usb-*-video-index0"))
    devices += sorted(glob.glob("/dev/v4l/by-path/*usb*-video-index0"))

    for entry in sorted(glob.glob("/sys/class/video4linux/video*")):
        path = os.path.realpath(entry)
        if any(
            part.startswith("usb") and part[3:].isdigit()
            for part in path.split("/")
        ):
            devices.append("/dev/" + os.path.basename(entry))

    unique_devices = []
    seen = set()
    for device in devices:
        real_path = os.path.realpath(device)
        if real_path not in seen:
            seen.add(real_path)
            unique_devices.append(device)

    return unique_devices
