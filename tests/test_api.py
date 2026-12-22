"""Tests of the detection API.

Author: Carlos Almeida
Created: 2026-12-22
"""
import io
from types import SimpleNamespace

import pytest
import torch
from PIL import Image
from fastapi.testclient import TestClient

from src.api.main import app
from src.api.schemas import MAX_TEXT_LENGTH
from src.api.services.inference import vision_model
from src.api.utils.image_validation import MAX_IMAGE_BYTES

client = TestClient(app)



def make_image(image_format, size=(100, 80)):
    buffer = io.BytesIO()
    Image.new("RGB", size, "red").save(buffer, image_format)
    return buffer.getvalue()


JPEG, PNG, WEBP = (make_image(name) for name in ("JPEG", "PNG", "WEBP"))


class LogitsStub:
    """Replace the neural network: the rest of the image flow is real."""

    config = SimpleNamespace(label2id={"real": 0, "artificial": 1})

    def __call__(self, pixel_values):
        assert pixel_values.shape == (1, 3, 256, 256)
        return SimpleNamespace(logits=torch.tensor([[0.0, 2.0]]))


@pytest.fixture(autouse=True)
def stub_network(monkeypatch):
    monkeypatch.setattr(vision_model, "_model", LogitsStub())


def send_image(data, name="photo.jpg", content_type="image/jpeg"):
    return client.post("/detect/image", files={"file": (name, data, content_type)})


def test_openapi_lists_detection_routes():
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert {"/detect/text", "/detect/image"} <= set(response.json()["paths"])


def test_text_result_is_identified_as_mock():
    response = client.post("/detect/text", json={"text": "Ganhe dinheiro rápido!"})
    assert response.status_code == 200
    body = response.json()
    assert 0 <= body["fraud_probability"] <= 1
    assert body["is_mock"] is True
    assert body["model_version"] == "mock-nlp-0"
    assert body["explanation"]


@pytest.mark.parametrize(
    "payload",
    [{}, {"text": ""}, {"text": "   "}, {"text": None}, {"text": "a" * (MAX_TEXT_LENGTH + 1)}],
)
def test_invalid_text_is_rejected(payload):
    assert client.post("/detect/text", json=payload).status_code == 422


def test_text_at_limit_is_accepted():
    assert client.post("/detect/text", json={"text": "a" * MAX_TEXT_LENGTH}).status_code == 200


@pytest.mark.parametrize("data", [JPEG, PNG, WEBP], ids=["jpeg", "png", "webp"])
def test_image_returns_model_score(data):
    response = send_image(data)
    assert response.status_code == 200
    body = response.json()
    assert body["ai_generated_probability"] == pytest.approx(0.8808, abs=1e-4)  # softmax([0, 2])[1]
    assert body["is_mock"] is False
    assert body["model_version"] == vision_model.version
    assert body["explanation"]


def test_missing_image_is_rejected():
    assert client.post("/detect/image").status_code == 422


def test_empty_image_is_rejected():
    assert send_image(b"").status_code == 400


def test_disguised_file_is_rejected():
    assert send_image(b"this is not an image").status_code == 415


def test_corrupted_image_is_rejected():
    assert send_image(JPEG[: len(JPEG) // 2]).status_code == 422
    assert send_image(b"\xff\xd8\xff" + b"\x00" * 50).status_code == 422


def test_unsupported_dimensions_are_rejected():
    assert send_image(make_image("PNG", (20, 20))).status_code == 422
    assert send_image(make_image("PNG", (64, 2000))).status_code == 422


def test_image_size_limit():
    at_limit = JPEG + b"\x00" * (MAX_IMAGE_BYTES - len(JPEG))
    assert send_image(at_limit).status_code == 200
    assert send_image(at_limit + b"\x00").status_code == 413
