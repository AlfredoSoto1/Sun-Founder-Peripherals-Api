"""Business logic for retrieving pictures."""

from backend.repository.get_picture_repository import GetPictureRepository


class GetPictureService:
    """Coordinate picture retrieval."""

    def __init__(self, repository: GetPictureRepository) -> None:
        self._repository = repository

    def get_picture(self, picture_id: int) -> dict[str, int | str] | None:
        """Look up a picture by its identifier."""
        if picture_id <= 0:
            return None
        return self._repository.get_picture(picture_id)
