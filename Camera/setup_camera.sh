#!/bin/bash

set -e

echo "========================================"
echo " Raspberry Pi Camera Setup"
echo "========================================"

echo "Updating package lists..."

sudo apt update

echo "Installing camera dependencies..."

sudo apt install -y \
    python3 \
    python3-opencv \
    python3-numpy \
    python3-venv \
    v4l-utils

echo "Verifying Python dependencies..."

/usr/bin/python3 -c "
import cv2
import numpy

print('OpenCV version:', cv2.__version__)
print('NumPy version:', numpy.__version__)
"

echo ""
echo "Checking connected cameras..."

v4l2-ctl --list-devices || echo "No video devices detected."

echo ""
echo "========================================"
echo " Camera setup completed successfully"
echo "========================================"

echo ""
echo "Run the camera test using:"
echo "/usr/bin/python3 test_camera.py"