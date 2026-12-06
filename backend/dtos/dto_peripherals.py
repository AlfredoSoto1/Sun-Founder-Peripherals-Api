"""Request bodies for robot and buzzer operations."""

from pydantic import BaseModel


class RobotCoordinatesRequest(BaseModel):
    """Robot coordinate pair sent to the movement pipeline."""

    x: float
    y: float


class BuzzerStateRequest(BaseModel):
    """Desired on/off state of the active buzzer."""

    active: bool
