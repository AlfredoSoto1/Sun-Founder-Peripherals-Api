"""Raspberry Pi adapter for a servo-driven gate."""

from threading import Lock
from time import sleep

from backend.hardware.hw_raspberry_pi_5 import configure_gpio


SERVO_PIN = 18
SERVO_MIN_PULSE_WIDTH_SECONDS = (1.0 - 0.45) / 1000
SERVO_MAX_PULSE_WIDTH_SECONDS = (1.5 + 0.45) / 1000
SERVO_STEP_DELAY_SECONDS = 0.5
SERVO_MOVEMENT_STEPS = 4
SERVO_CLOSED_POSITION = 0.0
SERVO_OPEN_POSITION = 1.0


class RaspberryPiGateServo:
    """Move a gate servo between its minimum and maximum positions."""

    def __init__(self) -> None:
        self._pin = SERVO_PIN
        self._servo = None
        self._lock = Lock()
        self._position = SERVO_CLOSED_POSITION

    def open_gate(self) -> None:
        """Move the servo from straight ahead to fully open in four steps."""
        with self._lock:
            self._move_to(SERVO_OPEN_POSITION)

    def close_gate(self) -> None:
        """Return the servo to its straight-ahead position in four gradual steps."""
        with self._lock:
            self._move_to(SERVO_CLOSED_POSITION)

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

            self._servo = Servo(
                self._pin,
                min_pulse_width=SERVO_MIN_PULSE_WIDTH_SECONDS,
                max_pulse_width=SERVO_MAX_PULSE_WIDTH_SECONDS,
                initial_value=SERVO_CLOSED_POSITION,
            )
        return self._servo

    def _move_to(self, target: float) -> None:
        servo = self._get_servo()
        start = self._position
        step_size = (target - start) / SERVO_MOVEMENT_STEPS

        for step in range(1, SERVO_MOVEMENT_STEPS + 1):
            self._position = start + step_size * step
            servo.value = self._position
            sleep(SERVO_STEP_DELAY_SECONDS)
