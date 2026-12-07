"""Raspberry Pi adapter for the SunFounder active buzzer."""

from threading import Lock, Timer

from backend.hardware.hw_raspberry_pi_5 import configure_gpio


BUZZER_PIN = 17


class RaspberryPiActiveBuzzer:
    """Drive an active buzzer through GPIO Zero."""

    def __init__(self) -> None:
        self._pin = BUZZER_PIN
        self._buzzer = None
        self._lock = Lock()
        self._timer: Timer | None = None
        self._generation = 0

    def set_active(self, active: bool, duration_seconds: float | None = None) -> None:
        """Set the buzzer state, replacing any pending automatic shutoff."""
        with self._lock:
            buzzer = self._get_buzzer()
            self._generation += 1
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None

            if active:
                buzzer.on()
                if duration_seconds is not None:
                    timer = Timer(
                        duration_seconds,
                        self._turn_off_if_current,
                        args=(self._generation,),
                    )
                    timer.daemon = True
                    try:
                        timer.start()
                    except Exception:
                        buzzer.off()
                        raise
                    self._timer = timer
            else:
                buzzer.off()

    def _turn_off_if_current(self, generation: int) -> None:
        """Turn off only the activation that scheduled this timer."""
        with self._lock:
            if generation != self._generation:
                return
            self._timer = None
            if self._buzzer is not None:
                self._buzzer.off()

    def close(self) -> None:
        """Release the GPIO resource if it was initialized."""
        with self._lock:
            self._generation += 1
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None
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
