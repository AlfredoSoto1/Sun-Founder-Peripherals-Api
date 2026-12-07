"""Raspberry Pi 5 hardware I/O entry points.

Keep GPIO and peripheral calls in `backend/hardware/hw_*.py` modules. This
module configures the shared GPIO Zero pin factory; controllers and repositories
must not access hardware directly.
"""

from threading import Lock


_gpio_configuration_lock = Lock()
_gpio_configured = False


def configure_gpio(chip: int = 0) -> None:
    """Configure GPIO Zero to use the lgpio backend on Raspberry Pi 5.

    Call this before constructing any GPIO Zero devices. The chip argument
    allows deployments with a different GPIO chip mapping to override the
    default Raspberry Pi 5 mapping.
    """
    global _gpio_configured

    with _gpio_configuration_lock:
        if _gpio_configured:
            return

        from gpiozero import Device
        from gpiozero.pins.lgpio import LGPIOFactory

        Device.pin_factory = LGPIOFactory(chip=chip)
        _gpio_configured = True
