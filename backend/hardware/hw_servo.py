"""Raspberry Pi adapter for a servo-driven gate."""

from threading import Lock

from backend.hardware.hw_raspberry_pi_5 import configure_gpio


SERVO_PIN = 18


class RaspberryPiGateServo:
    """Move a gate servo between its minimum and maximum positions."""

    def __init__(self) -> None:
        self._pin = SERVO_PIN
        self._servo = None
        self._lock = Lock()

    def open_gate(self) -> None:
        """Move the servo to the open position."""
        with self._lock:
            self._get_servo().max()

    def close_gate(self) -> None:
        """Move the servo to the closed position."""
        with self._lock:
            self._get_servo().min()

    def close(self) -> None:
        """Release the GPIO resource if it was initialized."""
        with self._lock:
            servo = self._servo
            self._servo = None
            if servo is not None:
                servo.close()

    def _get_servo(self):
        if self._servo is None:
            configure_gpio()
            from gpiozero import Servo

            min_pulse_width = 1300 / 1_000_000
            max_pulse_width = 1700 / 1_000_000
            self._servo = Servo(
                self._pin,
                min_pulse_width=min_pulse_width,
                max_pulse_width=max_pulse_width,
            )
        return self._servo
