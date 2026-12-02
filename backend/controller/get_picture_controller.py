"""Expose the picture retrieval endpoint."""

from typing import ClassVar

from fastapi import APIRouter, Path

from backend.service.get_picture_service import GetPictureService


class GetPictureController:
    """Handle picture HTTP requests through the service layer."""

    router = APIRouter()
    _service: ClassVar[GetPictureService]

    def __init__(self, service: GetPictureService) -> None:
        GetPictureController._service = service

    @staticmethod
    @router.get("/pictures/{picture_id}", tags=["pictures"])
    async def get_picture(
        picture_id: int = Path(gt=0),
    ) -> dict[str, int | str] | None:
        """Return the requested picture metadata, if it exists."""
        return GetPictureController._service.get_picture(picture_id)
