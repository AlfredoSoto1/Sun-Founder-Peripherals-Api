"""Request bodies for peripheral operations."""

from pydantic import BaseModel, Field, model_validator


class BuzzerStateRequest(BaseModel):
    """Desired buzzer state and optional automatic shutoff delay."""

    active: bool
    duration_seconds: float | None = Field(default=None, gt=0, le=120)

    @model_validator(mode="after")
    def duration_requires_active_buzzer(self) -> "BuzzerStateRequest":
        if not self.active and self.duration_seconds is not None:
            raise ValueError("duration_seconds can only be set when active is true.")
        return self
