import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from backend.routers import upload, expenses, summary

load_dotenv()

app = FastAPI(
    title="영수증 지출 관리 API",
    description="Upstage Document OCR 기반 영수증 파싱 및 지출 관리 서비스",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(expenses.router, prefix="/api", tags=["expenses"])
app.include_router(summary.router, prefix="/api", tags=["summary"])


@app.on_event("startup")
async def startup_event():
    """서버 시작 시 필요한 디렉토리 및 파일 초기화 (PRD 2-1-2, 2-1-3)"""
    # uploads/ 디렉토리 자동 생성
    os.makedirs("uploads", exist_ok=True)

    # expenses.json 초기화 (없을 경우에만)
    data_file = Path("backend/data/expenses.json")
    data_file.parent.mkdir(parents=True, exist_ok=True)
    if not data_file.exists():
        data_file.write_text("[]", encoding="utf-8")


@app.get("/", tags=["health"])
def health_check():
    return {"status": "ok", "message": "영수증 지출 관리 API가 실행 중입니다."}
