# Raspberry Pi Camera Module

THIS FOLDER IS OLD CODE USED FOR TESTING, THIS WILL BE REMOVED

## Overview

This module provides on-demand image capture from a USB
camera connected to a Raspberry Pi.

The getImage() function captures a single image and returns
both its JPEG representation and its raw RGB image buffer.

The module does not provide video streaming, video recording,
networking, or REST API endpoints.

## Requirements

- Raspberry Pi running Raspberry Pi OS
- USB camera compatible with Video4Linux2 (V4L2)
- Python 3.9 or newer
- OpenCV
- NumPy

## Installation

Connect the USB camera to the Raspberry Pi.

Install the required dependencies:

```bash
bash setup_camera.sh
```

Verify that the camera is detected:

```bash
v4l2-ctl --list-devices
```

## Usage

Import the getImage() function:

```python
from camera import getImage

jpeg, image_buffer = getImage()
```

The function does not require any arguments.

Every invocation captures a new image.

## Return Values

### JPEG

- Type: bytes
- Format: JPEG
- Compression quality: 95
- Suitable for displaying, saving, or transmitting images.

### Image Buffer

- Type: numpy.ndarray
- Shape: (height, width, 3)
- Color format: RGB
- Data type: uint8
- Pixel values: 0 through 255
- Requested resolution: 1280 x 720

The actual resolution depends on the connected camera.

The matrix can be accessed using:

```python
pixel = image_buffer[y, x]

red = image_buffer[y, x, 0]
green = image_buffer[y, x, 1]
blue = image_buffer[y, x, 2]
```

Both return values originate from the same captured frame.

## Testing

Run:

```bash
/usr/bin/python3 test_camera.py
```

The testing script saves both representations inside the
captures directory.

- .jpg: JPEG image
- .npy: Raw RGB image buffer

The production getImage() function does not save files.

## Loading a Saved Image Buffer

```python
import numpy as np

buffer = np.load("captures/example.npy")

print(buffer.shape)
print(buffer.dtype)
```

## Camera Configuration

The module automatically detects USB cameras.

If necessary, a specific camera device can be selected
using the CAMERA_DEVICE environment variable:

```bash
export CAMERA_DEVICE=/dev/video0
```

To restore automatic detection:

```bash
unset CAMERA_DEVICE
```

If multiple cameras are connected, explicitly configure
the intended camera.

## Error Handling

getImage() raises RuntimeError when:

- No USB camera is detected.
- The camera cannot be opened.
- Image capture fails.
- JPEG encoding fails.

The camera is released after every capture.

## REST API Integration

The function is framework-independent and can be imported
directly into the existing backend.

```python
from camera import getImage

jpeg, image_buffer = getImage()
```

The caller is responsible for serializing and transmitting
the returned data to remote clients.

NumPy arrays are not directly JSON-serializable.

## Scope

This module is responsible exclusively for capturing
individual images and returning their representations.

Client access management, networking, REST API integration,
request scheduling, and robot detection are handled by
other components of the project.

## Troubleshooting

List connected USB devices:

```bash
lsusb
```

List available cameras:

```bash
v4l2-ctl --list-devices
```

Check whether another process is using the camera:

```bash
sudo fuser -v /dev/video*
```

Close camera applications such as GUVCView before running
the test.

If using a Python virtual environment, create it with access
to system-installed dependencies:

```bash
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
```
