"""Raspberry Pi adapters for two GPIO Zero ultrasonic sensors."""

from threading import Lock

from backend.hardware.hw_raspberry_pi_5 import configure_gpio


DEFAULT_SENSOR_PINS: dict[int, tuple[int, int]] = {
    1: (23, 24),
    2: (5, 6),
}


class RaspberryPiUltrasonicSensors:
    """Read distance measurements from configured trigger/echo pin pairs."""

    def __init__(self) -> None:
        self._sensor_pins = dict(DEFAULT_SENSOR_PINS)
        self._sensors = {}
        self._lock = Lock()

    def read_distance_cm(self, sensor_id: int) -> float:
        """Read one sensor and return its distance in centimeters."""
        with self._lock:
            sensor = self._get_sensor(sensor_id)
            return round(float(sensor.distance) * 100, 2)

    def close(self) -> None:
        """Release all initialized ultrasonic sensor GPIO resources."""
        with self._lock:
            sensors = tuple(self._sensors.values())
            self._sensors.clear()
            close_error: Exception | None = None
            for sensor in sensors:
                try:
                    sensor.close()
                except Exception as error:
                    if close_error is None:
                        close_error = error
            if close_error is not None:
                raise close_error

    def _get_sensor(self, sensor_id: int):
        if sensor_id not in self._sensor_pins:
            raise ValueError(f"Ultrasonic sensor {sensor_id} is not configured.")

        if sensor_id not in self._sensors:
            configure_gpio()
            from gpiozero import DistanceSensor

            trigger_pin, echo_pin = self._sensor_pins[sensor_id]
            self._sensors[sensor_id] = DistanceSensor(
                trigger=trigger_pin,
                echo=echo_pin,
                max_distance=4.0,
            )
        return self._sensors[sensor_id]
