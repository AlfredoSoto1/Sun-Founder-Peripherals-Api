"""Business logic for camera image retrieval."""

from backend.repository.repository_camera import CameraRepository
from backend.utils.api_error import AppError
from backend.utils.api_result import Result


class CameraService:
    """Coordinate camera image retrieval."""

    def __init__(self, repository: CameraRepository) -> None:
        self._repository = repository

    def get_picture(self, picture_id: int) -> Result[dict[str, int | str], AppError]:
        """Look up a picture by its identifier."""
        picture = self._repository.get_picture(picture_id)
        if picture is None:
            return Result.fail(AppError.not_found("Picture not found."))
        return Result.ok(picture)
