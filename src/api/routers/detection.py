from fastapi import APIRouter, HTTPException, UploadFile, File
from ..services.inference import analyze_image, analyze_text, nlp_model, vision_model
from ..schemas import (
    TextInput,
    TextDetectionResponse,
    ImageDetectionResponse,
)
from ..utils.image_validation import read_image
from ...vision.vision_preprocessing import InvalidImageError

router = APIRouter()

@router.post("/text", response_model=TextDetectionResponse)
def detect_text_fraud(payload: TextInput):
    probability, explanation = analyze_text(payload.text)
    return TextDetectionResponse(
        fraud_probability=probability,
        explanation=explanation,
        model_version=nlp_model.version,
        is_mock=nlp_model.is_mock,
    )

@router.post("/image", response_model=ImageDetectionResponse)
def detect_ai_generated_image(file: UploadFile = File(...)):
    image_bytes = read_image(file)
    try:
        probability, explanation = analyze_image(image_bytes)
    except InvalidImageError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return ImageDetectionResponse(
        ai_generated_probability=probability,
        explanation=explanation,
        model_version=vision_model.version,
        is_mock=vision_model.is_mock,
    )
