"""Raspberry Pi adapter for the SunFounder active buzzer."""

from threading import Lock

from backend.hardware.hw_raspberry_pi_5 import configure_gpio


BUZZER_PIN = 17


class RaspberryPiActiveBuzzer:
    """Drive an active buzzer through GPIO Zero."""

    def __init__(self) -> None:
        self._pin = BUZZER_PIN
        self._buzzer = None
        self._lock = Lock()

    def set_active(self, active: bool) -> None:
        """Turn the buzzer on or off."""
        with self._lock:
            buzzer = self._get_buzzer()
            if active:
                buzzer.on()
            else:
                buzzer.off()

    def close(self) -> None:
        """Release the GPIO resource if it was initialized."""
        with self._lock:
            buzzer = self._buzzer
            self._buzzer = None
            if buzzer is not None:
                try:
                    buzzer.off()
                finally:
                    buzzer.close()

    def _get_buzzer(self):
        if self._buzzer is None:
            configure_gpio()
            from gpiozero import Buzzer

            self._buzzer = Buzzer(self._pin, active_high=True)
        return self._buzzer
