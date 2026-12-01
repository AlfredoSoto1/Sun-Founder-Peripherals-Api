
class UltrasonicSensor:
    def __init__(self, trigger_pin, echo_pin):
        from gpiozero import DistanceSensor

        self.sensor = DistanceSensor(
            trigger=trigger_pin,
            echo=echo_pin,
            max_distance=4.0
        )

    def read_distance(self):
        # Convert distance from meters to centimeters
        distance_cm = self.sensor.distance * 100

        return round(distance_cm, 2)

    def close(self):
        # Release GPIO resources
        self.sensor.close()
