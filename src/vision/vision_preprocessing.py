"""Open the uploaded image and prepare it in the format the detector expects."""
import io

import numpy as np
from PIL import Image, ImageOps

INPUT_SIZE = 256
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

MIN_SIDE = 64
MAX_PIXELS = 50_000_000
MAX_ASPECT_RATIO = 10  # the square resize would distort longer images too much


class InvalidImageError(ValueError):
    """Corrupted image or unsupported dimensions."""


def open_image(data: bytes) -> Image.Image:
    try:
        image = Image.open(io.BytesIO(data), formats=["JPEG", "PNG", "WEBP"])
        # Dimensions come from the header: check them before decoding the pixels
        _check_dimensions(*image.size)
        image = ImageOps.exif_transpose(image)
        return image.convert("RGB")
    except InvalidImageError:
        raise
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as error:
        raise InvalidImageError("Corrupted or unreadable image.") from error


def _check_dimensions(width: int, height: int) -> None:
    shortest, longest = sorted((width, height))
    if shortest < MIN_SIDE:
        raise InvalidImageError(f"Image too small. The shortest side must have at least {MIN_SIDE} pixels.")
    if width * height > MAX_PIXELS:
        raise InvalidImageError("Image resolution above the 50 megapixel limit.")
    if longest > shortest * MAX_ASPECT_RATIO:
        raise InvalidImageError("Unsupported image aspect ratio.")


def to_model_input(image: Image.Image) -> np.ndarray:
    """Resize to the square size used in training and normalize. Output: (1, 3, 256, 256)."""
    image = image.resize((INPUT_SIZE, INPUT_SIZE), Image.Resampling.BICUBIC)
    pixels = np.asarray(image, dtype=np.float32) / 255
    return ((pixels - MEAN) / STD).transpose(2, 0, 1)[None]
