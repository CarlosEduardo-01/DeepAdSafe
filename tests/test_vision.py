"""Tests of image preprocessing and the detector.

Author: Carlos Almeida
Created: 2026-12-22
"""
import io

import numpy as np
import pytest
from PIL import Image

from src.vision import vision_preprocessing as prep
from src.vision.vision_inference import AIImageDetector


def encode(image, image_format="PNG", **options):
    buffer = io.BytesIO()
    image.save(buffer, image_format, **options)
    return buffer.getvalue()


@pytest.mark.parametrize("size", [(64, 64), (1000, 100), (100, 1000), (801, 603)])
def test_model_input_shape(size):
    pixels = prep.to_model_input(Image.new("RGB", size))
    assert pixels.shape == (1, 3, 256, 256)
    assert pixels.dtype == np.float32


@pytest.mark.parametrize("mode", ["L", "RGBA", "P"])
def test_other_color_modes_become_rgb(mode):
    assert prep.open_image(encode(Image.new(mode, (100, 100)))).mode == "RGB"


def test_exif_rotation_is_applied():
    exif = Image.Exif()
    exif[0x0112] = 6  # camera rotated 90 degrees
    data = encode(Image.new("RGB", (200, 100)), "JPEG", exif=exif)
    assert prep.open_image(data).size == (100, 200)


def test_excessive_resolution_is_rejected(monkeypatch):
    monkeypatch.setattr(prep, "MAX_PIXELS", 9_999)
    with pytest.raises(prep.InvalidImageError):
        prep.open_image(encode(Image.new("RGB", (100, 100))))


@pytest.mark.model
def test_real_model_is_deterministic_and_depends_on_the_image():
    detector = AIImageDetector()
    noise = np.random.default_rng(0).integers(0, 256, (400, 400, 3), dtype=np.uint8)
    noise_data = encode(Image.fromarray(noise))
    flat_data = encode(Image.new("RGB", (400, 400), "blue"))

    first = detector.predict(noise_data)
    assert 0 <= first <= 1
    assert detector.predict(noise_data) == pytest.approx(first, abs=1e-6)
    assert detector.predict(flat_data) != pytest.approx(first, abs=1e-6)
