"""Raspberry Pi 5 hardware I/O entry points.

Keep GPIO reads, writes, and pin setup in this module. Add hardware operations
here as application services need them; do not access GPIO from controllers or
repositories.
"""


def configure_gpio(chip: int = 0) -> None:
    """Configure GPIO Zero to use the lgpio backend on Raspberry Pi 5.

    Call this before constructing any GPIO Zero devices. The chip argument
    allows deployments with a different GPIO chip mapping to override the
    default Raspberry Pi 5 mapping.
    """
    from gpiozero import Device
    from gpiozero.pins.lgpio import LGPIOFactory

    Device.pin_factory = LGPIOFactory(chip=chip)
