"""Request bodies for peripheral operations."""

from pydantic import BaseModel


class BuzzerStateRequest(BaseModel):
    """Desired on/off state of the active buzzer."""

    active: bool
