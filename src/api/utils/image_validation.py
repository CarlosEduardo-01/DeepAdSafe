"""Validation of uploaded image files.

Author: Carlos Almeida
Created: 2026-12-22
"""
from fastapi import HTTPException, UploadFile

MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB

def is_supported_image(data: bytes) -> bool:
    """Recognize JPEG, PNG and WebP by signature, without trusting the name or Content-Type."""
    return (
        data.startswith(b"\xff\xd8\xff")
        or data.startswith(b"\x89PNG\r\n\x1a\n")
        or (data[:4] == b"RIFF" and data[8:12] == b"WEBP")
    )

def read_image(file: UploadFile) -> bytes:
    # Read at most one byte past the limit, to avoid loading huge files into memory
    data = file.file.read(MAX_IMAGE_BYTES + 1)
    if not data:
        raise HTTPException(status_code=400, detail="Empty file.")
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image larger than the 10 MB limit.")
    if not is_supported_image(data):
        raise HTTPException(status_code=415, detail="Unsupported format. Send JPEG, PNG or WebP.")
    return data
