"""Expose robot coordinate command handling."""

from typing import ClassVar

from fastapi import APIRouter, Depends, Response

from backend.dtos.dto_robot import RobotCoordinatesRequest
from backend.middleware.middleware_session import require_session_owner
from backend.service.service_robot import RobotService
from backend.utils.api_envelope import send
from backend.utils.api_response import ApiResponse


class RobotController:
    """Handle coordinate requests through the robot service."""

    router = APIRouter(dependencies=[Depends(require_session_owner)])
    _service: ClassVar[RobotService]

    def __init__(self, service: RobotService) -> None:
        RobotController._service = service

    @staticmethod
    @router.post(
        "/robot/coordinates",
        tags=["robot"],
        response_model=ApiResponse[dict[str, int | float]],
        responses={
            401: {"description": "The client IP does not own the session."},
            503: {"description": "The command file could not be written."},
        },
    )
    def send_coordinates(coordinates: RobotCoordinatesRequest) -> Response:
        """Write the requested x, y, and theta values to the command file."""
        return send(
            RobotController._service.send_coordinates(
                coordinates.id,
                coordinates.x,
                coordinates.y,
                coordinates.theta,
            )
        )

    @staticmethod
    @router.post(
        "/robot/reset",
        tags=["robot"],
        response_model=ApiResponse[dict[str, bool]],
        responses={
            401: {"description": "The client IP does not own the session."},
            503: {"description": "The command file could not be written."},
        },
    )
    def reset_robot() -> Response:
        """Write the robot's zero position and heading to the command file."""
        return send(RobotController._service.reset_robot())
