"""Expose the picture retrieval endpoint."""

from typing import ClassVar

from fastapi import APIRouter, Depends, Path, Response

from backend.middleware.middleware_session import require_session_owner
from backend.service.service_get_picture import GetPictureService
from backend.utils.api_response import ApiResponse
from backend.utils.api_envelope import send


class GetPictureController:
    """Handle picture HTTP requests through the service layer."""

    router = APIRouter()
    _service: ClassVar[GetPictureService]

    def __init__(self, service: GetPictureService) -> None:
        GetPictureController._service = service

    @staticmethod
    @router.get(
        "/pictures/{picture_id}",
        tags=["pictures"],
        response_model=ApiResponse[dict[str, int | str]],
        responses={401: {"description": "The client IP does not own the session."}},
        dependencies=[Depends(require_session_owner)],
    )
    async def get_picture(
        picture_id: int = Path(gt=0),
    ) -> ApiResponse[dict[str, int | str]] | Response:
        """Return the requested picture metadata, if it exists."""
        return send(GetPictureController._service.get_picture(picture_id))
