"""Detector of AI-generated images, using a pretrained model."""
import threading

import torch
from transformers import AutoModelForImageClassification

from .vision_preprocessing import open_image, to_model_input

MODEL_ID = "haywoodsloan/ai-image-detector-deploy"
# Pinned revision: guarantees the same weights in every installation
MODEL_REVISION = "4ae1822603cb1ec980c217cfde1ef1b8e0477a16"
AI_LABEL = "artificial"


class AIImageDetector:
    version = f"{MODEL_ID}@{MODEL_REVISION[:7]}"
    is_mock = False

    def __init__(self):
        self._model = None
        self._load_lock = threading.Lock()

    def load(self) -> None:
        """Load the model only once. The first run downloads about 781 MB."""
        with self._load_lock:
            if self._model is None:
                model = AutoModelForImageClassification.from_pretrained(
                    MODEL_ID, revision=MODEL_REVISION, use_safetensors=True
                )
                self._model = model.eval()

    def predict(self, image_bytes: bytes) -> float:
        """Return a score from 0 to 1; the higher it is, the stronger the signs of AI generation."""
        pixels = torch.from_numpy(to_model_input(open_image(image_bytes)))
        self.load()
        with torch.inference_mode():
            logits = self._model(pixel_values=pixels).logits[0]
        ai_index = self._model.config.label2id[AI_LABEL]
        return logits.softmax(-1)[ai_index].item()
