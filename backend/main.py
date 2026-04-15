from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from backend.routers import upload, expenses, summary

load_dotenv()

app = FastAPI(
    title="영수증 지출 관리 API",
    description="Upstage Vision LLM 기반 영수증 OCR 및 지출 관리 서비스",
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


@app.get("/", tags=["health"])
def health_check():
    return {"status": "ok", "message": "영수증 지출 관리 API가 실행 중입니다."}
