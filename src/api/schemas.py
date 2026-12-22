from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

MAX_TEXT_LENGTH = 10_000

class TextInput(BaseModel):
    text: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_TEXT_LENGTH),
    ]

class DetectionResponse(BaseModel):
    # Allow the "model_" prefix, reserved by default in Pydantic
    model_config = ConfigDict(protected_namespaces=())

    explanation: str
    model_version: str
    is_mock: bool = Field(
        description="If true, the result is simulated and must not be used for decisions."
    )

class TextDetectionResponse(DetectionResponse):
    fraud_probability: float = Field(ge=0, le=1)

class ImageDetectionResponse(DetectionResponse):
    ai_generated_probability: float = Field(
        ge=0, le=1, description="Model score, not yet calibrated with project data."
    )
