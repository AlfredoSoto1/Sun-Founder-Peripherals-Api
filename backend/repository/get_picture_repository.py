"""In-memory placeholder data source for pictures."""


class GetPictureRepository:
    """Provide a single dummy picture until persistent storage is added."""

    def get_picture(self, picture_id: int) -> dict[str, int | str] | None:
        """Return dummy picture metadata for ID 1."""
        if picture_id != 1:
            return None
        return {
            "id": 1,
            "filename": "sample-picture.jpg",
            "url": "https://example.com/sample-picture.jpg",
        }
