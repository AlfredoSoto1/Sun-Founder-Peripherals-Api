"""In-memory placeholder data source for camera images."""


class CameraRepository:
    """Provide a single placeholder image until camera capture is added."""

    def get_picture(self, picture_id: int) -> dict[str, int | str] | None:
        """Return dummy picture metadata for ID 1."""
        if picture_id != 1:
            return None
        return {
            "id": 1,
            "filename": "sample-picture.jpg",
            "url": "https://example.com/sample-picture.jpg",
        }
