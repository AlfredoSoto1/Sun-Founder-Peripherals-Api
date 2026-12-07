"""Shared Pydantic DTO configuration for camelCase API fields."""

from pydantic import BaseModel, ConfigDict


def to_camel(value: str) -> str:
    """Convert a snake_case field name to the API's camelCase spelling."""
    first, *remaining = value.split("_")
    return first + "".join(part[:1].upper() + part[1:] for part in remaining)


class ApiDTO(BaseModel):
    """Base model for DTOs with camelCase-only API field names."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        extra="forbid",
        populate_by_name=False,
    )
