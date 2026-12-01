
import requests

SERVER_URL = "http://127.0.0.1:8000"


def read_ultrasonic_sensor(sensor_id):
    response = requests.get(
        f"{SERVER_URL}/sensors/ultrasonic/{sensor_id}",
        timeout=5
    )

    response.raise_for_status()

    return response.json()["distance_cm"]


if __name__ == "__main__":
    distance = read_ultrasonic_sensor(1)

    print(f"Distance: {distance} cm")
