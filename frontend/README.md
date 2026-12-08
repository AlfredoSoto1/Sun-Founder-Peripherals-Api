# Python Peripherals API client

This dependency-free Python library wraps the backend's session, camera, ultrasonic, buzzer, and gate controllers.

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
    print(capture.width, capture.height, len(capture.jpeg))
    rgb = capture.to_numpy()  # optional; requires NumPy
finally:
    client.drop_session()
```

Available methods are `acquire_session`, `drop_session`, `capture_image`, `read_ultrasonic(1 or 2)`, `set_buzzer(bool, duration_seconds=None)`, `open_gate`, and `close_gate`. Set `duration_seconds` to a value greater than 0 and at most 120 to turn the buzzer off automatically. Leave it out to keep the buzzer active until another command changes its state.

`capture_image()` returns a `CameraCapture` with JPEG `bytes` and the RGB pixel buffer as row-major `uint8` `bytes`. `shape` is `(height, width, 3)`. Call `to_numpy()` to get a writable RGB ndarray.

API failures raise `PeripheralsApiError`, which includes `status_code`, `code`, and `payload`. Sessions are associated with the client IP address seen by the backend, so acquire and peripheral requests must come from the same client address.
