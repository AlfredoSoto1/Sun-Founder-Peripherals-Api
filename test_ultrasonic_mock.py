
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.main import app


with TestClient(app) as client:
    response = client.post("/sessions/acquire")
    assert response.status_code == 200

    try:
        with patch(
            "backend.hardware.hw_ultrasonic."
            "RaspberryPiUltrasonicSensors.read_distance_cm",
            side_effect=lambda sensor_id: {
                1: 15.4,
                2: 85.7
            }[sensor_id]
        ):
            for sensor_id, expected in [(1, 15.4), (2, 85.7)]:
                response = client.get(
                    f"/sensors/ultrasonic/{sensor_id}"
                )

                assert response.status_code == 200
                assert response.json()["data"]["sensor_id"] == sensor_id
                assert response.json()["data"]["distance_cm"] == expected

                print(f"[PASS] Sensor {sensor_id}: {expected} cm")
    finally:
        client.delete("/sessions/drop")

print("RESULT: 2/2 simulated tests passed")
