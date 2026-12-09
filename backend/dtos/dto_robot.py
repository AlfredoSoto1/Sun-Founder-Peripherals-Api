"""Request bodies for robot-related API operations."""

from pydantic import Field

from backend.dtos.dto_base import ApiDTO


class RobotCoordinatesRequest(ApiDTO):
    """Coordinates received from a client for the robot command file."""

    id: int = Field(ge=0)
    x: float
    y: float
    theta: float
