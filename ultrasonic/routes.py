
from fastapi import APIRouter, HTTPException, Request

router = APIRouter(prefix="/sensors/ultrasonic")


@router.get("/{sensor_id}")
def read_ultrasonic_sensor(sensor_id: int, request: Request):

    if sensor_id not in (1, 2):
        raise HTTPException(
            status_code=404,
            detail="Invalid sensor ID. Use 1 or 2."
        )

    sensors = getattr(request.app.state, "ultrasonic_sensors", {})

    if sensor_id not in sensors:
        raise HTTPException(
            status_code=503,
            detail="Sensor unavailable."
        )

    try:
        distance = sensors[sensor_id].read_distance()

        return {
            "sensor_id": sensor_id,
            "distance_cm": distance
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to read ultrasonic sensor."
        )
