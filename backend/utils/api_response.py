"""Models for API responses and pagination queries.

Successful response:
```json
{
  "status": "success",
  "data": {
    "courseId": 42
  },
  "meta": {
  },
  "error": null
}
```

Paginated response:
```json
{
  "status": "success",
  "data": [
    {
      "courseId": 42
    }
  ],
  "meta": {
    "limit": 1,
    "pageIndex": 0,
    "total": 2,
    "remaining": 1
  },
  "error": null
}
```

Error response:
```json
{
  "status": "error",
  "data": null,
  "meta": {
  },
  "error": {
    "code": 404,
    "message": "Course not found"
  }
}
```
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, Literal, NotRequired, TypedDict, TypeVar

from pydantic import BaseModel, ConfigDict, Field, model_serializer

from backend.dtos.dto_base import ApiDTO

T = TypeVar("T")


# Keep the generated API schema limited to metadata fields that can appear.
class MetaEnvelopeOutput(TypedDict):
    """Page metadata keys included only when their values are set."""

    limit: NotRequired[int]
    pageIndex: NotRequired[int]
    total: NotRequired[int]
    remaining: NotRequired[int]


class ErrorInfo(BaseModel):
    """Client-safe error details.

    Example:
    ```json
    {
      "code": 404,
      "message": "Course not found"
    }
    ```
    """

    code: int = Field(ge=100, le=599)
    message: str


class ApiResponse(BaseModel, Generic[T]):
    """Standard response wrapper: status, data, metadata, and optional error."""

    status: Literal["success", "error"]
    data: T | None = None
    error: ErrorInfo | None = None


@dataclass(frozen=True, slots=True)
class Paged(Generic[T]):
    """Items and total count before they are wrapped in an API response."""

    items: list[T]
    total: int


class PageQueryDTO(ApiDTO):
    """Pagination query example:
    ```json
    {
      "limit": 20,
      "pageIndex": 1
    }
    ```
    """

    limit: int = Field(default=20, ge=1, le=100)
    page_index: int = Field(default=0, ge=0)

    @property
    def offset(self) -> int:
        return self.page_index * self.limit
