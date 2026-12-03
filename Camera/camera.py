import os
import glob
import cv2
import numpy as np

from threading import Lock

IMAGE_WIDTH = 1280
IMAGE_HEIGHT = 720
WARMUP_FRAMES = 10
JPEG_QUALITY = 95

camera_lock = Lock()


def _find_camera_devices() -> list[str]:
    """
    Find available USB camera devices.

    CAMERA_DEVICE can be used to manually specify
    a camera device if necessary.
    """
    configured_device = os.getenv("CAMERA_DEVICE")

    if configured_device:
        return [configured_device]

    devices = sorted(
        glob.glob("/dev/v4l/by-id/usb-*-video-index0")
    )

    devices += sorted(
        glob.glob("/dev/v4l/by-path/*usb*-video-index0")
    )

    # Fallback: identify USB video devices through sysfs.
    for entry in sorted(glob.glob("/sys/class/video4linux/video*")):
        path = os.path.realpath(entry)

        if any(
            part.startswith("usb") and part[3:].isdigit()
            for part in path.split("/")
        ):
            devices.append(
                "/dev/" + os.path.basename(entry)
            )

    # Remove duplicate references to the same device.
    unique_devices = []
    seen = set()

    for device in devices:
        real_path = os.path.realpath(device)

        if real_path not in seen:
            seen.add(real_path)
            unique_devices.append(device)

    return unique_devices


def getImage() -> tuple[bytes, np.ndarray]:
    """
    Capture a single image from the connected USB camera.

    Returns:
        jpeg (bytes):
            JPEG-encoded image.

        image_buffer (numpy.ndarray):
            Three-dimensional RGB image matrix with shape
            (height, width, 3) and dtype uint8.

    Raises:
        RuntimeError:
            If no camera is available or image capture fails.
    """

    with camera_lock:
        devices = _find_camera_devices()

        if not devices:
            raise RuntimeError("No USB camera detected")

        for device in devices:
            camera = cv2.VideoCapture(
                device,
                cv2.CAP_V4L2
            )

            try:
                if not camera.isOpened():
                    continue

                camera.set(
                    cv2.CAP_PROP_FRAME_WIDTH,
                    IMAGE_WIDTH
                )

                camera.set(
                    cv2.CAP_PROP_FRAME_HEIGHT,
                    IMAGE_HEIGHT
                )

                success = False
                frame = None

                # Allow the camera exposure to stabilize.
                for _ in range(WARMUP_FRAMES):
                    success, frame = camera.read()

                if not success or frame is None:
                    continue

                # Encode the captured frame as JPEG.
                success, jpeg = cv2.imencode(
                    ".jpg",
                    frame,
                    [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY]
                )

                if not success:
                    raise RuntimeError("JPEG encoding failed")

                # Convert OpenCV BGR format to RGB.
                image_buffer = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                return jpeg.tobytes(), image_buffer

            except cv2.error as error:
                raise RuntimeError(
                    f"OpenCV camera error: {error}"
                ) from error

            finally:
                camera.release()

        raise RuntimeError(
            "Could not capture an image from any USB camera"
        )