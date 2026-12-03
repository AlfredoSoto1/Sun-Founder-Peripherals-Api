import cv2
import numpy as np

from pathlib import Path
from datetime import datetime
from camera import getImage


def main():
    print("Capturing image...")

    jpeg, image_buffer = getImage()

    # Verify JPEG.
    assert isinstance(jpeg, bytes)
    assert len(jpeg) > 0

    decoded_image = cv2.imdecode(
        np.frombuffer(jpeg, dtype=np.uint8),
        cv2.IMREAD_COLOR
    )

    assert decoded_image is not None

    # Verify image buffer.
    assert isinstance(image_buffer, np.ndarray)
    assert image_buffer.ndim == 3
    assert image_buffer.shape[2] == 3
    assert image_buffer.dtype == np.uint8

    # Verify that both representations have the same dimensions.
    assert decoded_image.shape == image_buffer.shape

    # Create output directory.
    output_dir = Path(__file__).resolve().parent / "captures"
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    jpeg_path = output_dir / f"{timestamp}.jpg"
    buffer_path = output_dir / f"{timestamp}.npy"

    # Save JPEG image.
    jpeg_path.write_bytes(jpeg)

    # Save raw RGB matrix.
    np.save(buffer_path, image_buffer, allow_pickle=False)

    # Display capture information.
    print("\nImage captured successfully!")
    print("-" * 40)

    print("JPEG size:", len(jpeg), "bytes")
    print("Buffer shape:", image_buffer.shape)
    print("Buffer type:", type(image_buffer))
    print("Buffer dtype:", image_buffer.dtype)
    print("Buffer size:", image_buffer.nbytes, "bytes")
    print("First pixel (RGB):", image_buffer[0, 0])

    print("\nJPEG saved to:", jpeg_path)
    print("Buffer saved to:", buffer_path)


if __name__ == "__main__":
    main()