import os
from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.services import ocr_service, expense_service

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "application/pdf"}
UPLOAD_DIR = "uploads"


@router.post("/upload")
async def upload_receipt(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, "지원하지 않는 파일 형식입니다. (JPG, PNG, PDF만 가능)")

    file_bytes = await file.read()

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    save_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(save_path, "wb") as f:
        f.write(file_bytes)

    try:
        expense = ocr_service.parse_receipt_image(file_bytes, file.filename)
    except Exception as e:
        raise HTTPException(500, f"OCR 처리 중 오류 발생: {str(e)}")

    return expense_service.save(expense)
