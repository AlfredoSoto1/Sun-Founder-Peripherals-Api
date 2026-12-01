
# Ultrasonic Sensor API

REST API for reading ultrasonic sensors connected to a
Raspberry Pi 5 for the CETL Logistics Challenge.

## Dependencies

- Python 3
- gpiozero
- FastAPI
- Uvicorn
- Requests

Install the Python dependencies:

```bash
python -m pip install gpiozero fastapi uvicorn requests
```

## API Endpoint

GET /sensors/ultrasonic/{sensor_id}

### Parameters

- sensor_id: Ultrasonic sensor ID (1 or 2).

### Example Response

```json
{
    "sensor_id": 1,
    "distance_cm": 15.4
}
```


## Server Integration

Import the ultrasonic sensor class and router into
the main FastAPI application:

```python
from ultrasonic.sensor import UltrasonicSensor
from ultrasonic.routes import router
```

Initialize both sensors during server startup:

```python
app.state.ultrasonic_sensors = {
    1: UltrasonicSensor(trigger_pin=23, echo_pin=24),
    2: UltrasonicSensor(trigger_pin=17, echo_pin=27)
}

app.include_router(router)
```

The GPIO pin numbers above are examples and must be
updated according to actual hardware configuration.



## Example

The example.py file demonstrates how contestants
can request distance measurements.

Update SERVER_URL with the master Raspberry Pi's
IP address before running the client.

```python
distance = read_ultrasonic_sensor(1)

if distance < 10:
    print("Object detected nearby!")
```

Distances are returned in centimeters. Contestants
are responsible for implementing their own detection
thresholds and robot behavior.


## Reference

SunFounder Raphael Ultimate Kit - Ultrasonic Sensor
Module (Raspberry Pi 5):

https://docs.sunfounder.com/projects/raphael-kit/en/latest/python_pi5/pi5_2.2.8_ultrasonic_sensor_module_python.html
