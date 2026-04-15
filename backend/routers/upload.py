import os
from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.services import ocr_service
from backend.services import storage_service

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "application/pdf"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
UPLOAD_DIR = "uploads"


@router.post("/upload")
async def upload_receipt(file: UploadFile = File(...)):
    # 파일 형식 검증 (PRD 2-4-2)
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="지원하지 않는 파일 형식입니다. JPG, PNG, PDF만 업로드 가능합니다.",
        )

    file_bytes = await file.read()

    # 파일 크기 검증 10MB (PRD 2-4-2)
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="파일 크기는 10MB를 초과할 수 없습니다.",
        )

    # 원본 파일 저장
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    save_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(save_path, "wb") as f:
        f.write(file_bytes)

    # OCR 처리 (PRD 2-4-3)
    try:
        parsed = ocr_service.parse_receipt(file_bytes, file.content_type, file.filename)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR 처리 중 오류 발생: {e}")

    # UUID 부여 후 저장
    return storage_service.append_expense(parsed)
