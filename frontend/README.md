# Python Peripherals API client

This dependency-free Python library wraps the backend's session, camera, ultrasonic, buzzer, gate, and robot controllers.

## Install

From the repository root, install it into the Python environment used by your client:

```bash
python -m pip install ./frontend
```

NumPy is optional. Install it if you want to turn a camera RGB buffer into an ndarray:

```bash
python -m pip install "./frontend[numpy]"
```

## Use

```python
from peripherals_client import PeripheralsClient

client = PeripheralsClient("http://192.168.1.40:8000")
client.acquire_session()

try:
    reading = client.read_ultrasonic(1)
    print(f"{reading.distance_cm} cm")

    client.set_buzzer(True, duration_seconds=2)
    client.open_gate()

    capture = client.capture_image()
    print(capture.width, capture.height, len(capture.image_buffer))
    rgb = capture.to_numpy()  # optional; requires NumPy
finally:
    client.drop_session()
```

Available methods are `acquire_session`, `drop_session`, `capture_image`, `read_ultrasonic(1 or 2)`, `set_buzzer(bool, duration_seconds=None)`, `open_gate`, `close_gate`, `send_coordinates(coordinate_id, x, y, theta)`, and `reset_robot`. Set `duration_seconds` to a value greater than 0 and at most 120 to turn the buzzer off automatically. Leave it out to keep the buzzer active until another command changes its state.

`capture_image()` returns a `CameraCapture` with only the RGB pixel buffer as row-major `uint8` `bytes`. `shape` is `(height, width, 3)`. Call `to_numpy()` to get a writable RGB ndarray.

API failures raise `PeripheralsApiError`, which includes `status_code`, `code`, and `payload`. Sessions are associated with the client IP address seen by the backend, so acquire and peripheral requests must come from the same client address.

## Robot commands

Acquire a session before sending robot commands:

```python
client.acquire_session()
try:
    result = client.send_coordinates(coordinate_id=1, x=1.0, y=2.0, theta=0.0)
    print(result.id, result.x, result.y, result.theta)
    reset = client.reset_robot()
    print(reset.reset)
finally:
    client.drop_session()
```

`coordinate_id` must be a non-negative integer; coordinates must be finite numbers.
Reset uses the pose configured on the server. These responses confirm that the
command file was written; they do not confirm that the robot completed movement.
