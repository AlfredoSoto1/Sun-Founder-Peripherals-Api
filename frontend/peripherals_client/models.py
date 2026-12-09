"""Typed values returned by the Peripherals API client."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SessionResult:
    acquired: bool


@dataclass(frozen=True, slots=True)
class SessionDropResult:
    dropped: bool


@dataclass(frozen=True, slots=True)
class UltrasonicReading:
    sensor_id: int
    distance_cm: float


@dataclass(frozen=True, slots=True)
class BuzzerResult:
    active: bool


@dataclass(frozen=True, slots=True)
class GateResult:
    open: bool


@dataclass(frozen=True, slots=True)
class RobotCoordinatesResult:
    """Coordinates accepted for writing to the robot command file."""

    id: int
    x: float
    y: float
    theta: float


@dataclass(frozen=True, slots=True)
class RobotResetResult:
    reset: bool


@dataclass(frozen=True, slots=True)
class CameraCapture:
    """The captured RGB buffer as row-major uint8 bytes with its metadata."""

    image_buffer: bytes
    shape: tuple[int, int, int]
    dtype: str
    color_format: str

    @property
    def height(self) -> int:
        return self.shape[0]

    @property
    def width(self) -> int:
        return self.shape[1]

    @property
    def channels(self) -> int:
        return self.shape[2]

    def to_numpy(self):
        """Return a writable RGB ndarray; requires the optional NumPy package."""
        try:
            import numpy as np
        except ImportError as error:
            raise RuntimeError(
                "NumPy is required for to_numpy(); install the client with its numpy extra."
            ) from error

        return np.frombuffer(self.image_buffer, dtype=np.uint8).reshape(self.shape).copy()
