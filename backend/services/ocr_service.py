"""
OCR 서비스 — Upstage Document OCR API + LangChain Chain (ChatUpstage + JsonOutputParser)

처리 흐름:
  1. 파일 수신: JPG/PNG/PDF 모두 Upstage API가 직접 지원 (변환 불필요)
  2. Upstage Document OCR API (document-parse) → 원문 텍스트 추출
  3. LangChain Chain (PromptTemplate | ChatUpstage | JsonOutputParser) → 구조화 JSON

참조: https://console.upstage.ai/docs/capabilities/parse/document-ocr
지원 형식: JPEG, PNG, PDF, BMP, TIFF, HEIC, DOCX, PPTX, XLSX, HWP, HWPX
"""

import os
import requests

from langchain_upstage import ChatUpstage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

# ──────────────────────────────────────────────
# 시스템 프롬프트 (PRD 2-3-3)
# ──────────────────────────────────────────────
SYSTEM_PROMPT = """당신은 영수증 OCR 전문가입니다.
주어진 OCR 텍스트에서 아래 JSON 형식으로만 응답하세요. 다른 텍스트는 포함하지 마세요.

{{
  "store_name": "string",
  "receipt_date": "YYYY-MM-DD",
  "receipt_time": "HH:MM or null",
  "category": "식료품|외식|카페|교통|쇼핑|의료|편의점|기타",
  "items": [{{"name": "string", "quantity": 1, "unit_price": 0, "total_price": 0}}],
  "subtotal": 0,
  "discount": 0,
  "tax": 0,
  "total_amount": 0,
  "payment_method": "string or null"
}}"""

# LangChain Chain 구성 (PRD 2-3-2)
_prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "다음 영수증 OCR 텍스트에서 정보를 추출하세요:\n\n{ocr_text}"),
])
_llm = None  # 지연 초기화 (환경변수 로드 후 사용)
_parser = JsonOutputParser()


def _get_chain():
    global _llm
    if _llm is None:
        _llm = ChatUpstage()
    return _prompt | _llm | _parser


# ──────────────────────────────────────────────
# Step 1: Upstage Document OCR API 호출
# ──────────────────────────────────────────────
def _call_document_ocr(file_bytes: bytes, filename: str) -> str:
    """
    Upstage Document Digitization API로 원문 텍스트를 추출한다.
    참조: https://console.upstage.ai/docs/capabilities/parse/document-ocr

    응답 구조가 이미지/PDF에 따라 다름:
      - 이미지(OCR): { "text": "...", "pages": [{text: ...}] }
      - PDF(document-parse): { "content": { "text": "", "html": "<p>...</p>" }, "elements": [...] }
    """
    import re

    api_key = os.environ["UPSTAGE_API_KEY"]
    url = "https://api.upstage.ai/v1/document-digitization"
    headers = {"Authorization": f"Bearer {api_key}"}
    files = {"document": (filename, file_bytes)}
    data = {"model": "document-parse"}

    resp = requests.post(url, headers=headers, files=files, data=data, timeout=30)
    resp.raise_for_status()

    result = resp.json()

    # Case 1: 이미지 OCR 응답 — result.text 또는 result.pages[n].text
    if "text" in result and result["text"]:
        return result["text"].strip()
    if "pages" in result and result["pages"]:
        return "\n".join(p.get("text", "") for p in result["pages"]).strip()

    # Case 2: document-parse 응답 — content.text → content.html(태그 제거)
    content = result.get("content", {})
    if isinstance(content, dict):
        if content.get("text"):
            return content["text"].strip()
        if content.get("html"):
            text = re.sub(r"<[^>]+>", " ", content["html"])
            return re.sub(r"\s+", "\n", text).strip()

    return ""


# ──────────────────────────────────────────────
# Step 2: LangChain Chain으로 구조화 JSON 추출
# ──────────────────────────────────────────────
def _extract_structured(ocr_text: str) -> dict:
    chain = _get_chain()
    return chain.invoke({"ocr_text": ocr_text})


# ──────────────────────────────────────────────
# 메인 함수 (PRD 2-3-4)
# ──────────────────────────────────────────────
def parse_receipt(file_bytes: bytes, content_type: str, filename: str) -> dict:
    """
    영수증 파일을 OCR 처리하여 구조화된 지출 데이터를 반환한다.

    Args:
        file_bytes:   업로드된 파일의 바이트
        content_type: MIME 타입 (image/jpeg, image/png, application/pdf)
        filename:     원본 파일명

    Returns:
        구조화된 지출 데이터 dict (id, created_at 미포함 — storage_service.append_expense에서 부여)
    """
    # Upstage Document OCR API는 JPG/PNG/PDF 직접 지원 — 별도 변환 불필요
    # Step 1: OCR 텍스트 추출
    ocr_text = _call_document_ocr(file_bytes, filename)
    if not ocr_text:
        raise ValueError("OCR 결과가 비어 있습니다. 파일을 확인해 주세요.")

    # Step 2: 구조화 JSON 추출
    structured: dict = _extract_structured(ocr_text)

    # 필수 필드 기본값 보정
    structured.setdefault("store_name", "알 수 없음")
    structured.setdefault("receipt_date", None)
    structured.setdefault("receipt_time", None)
    structured.setdefault("category", "기타")
    structured.setdefault("items", [])
    structured.setdefault("subtotal", 0)
    structured.setdefault("discount", 0)
    structured.setdefault("tax", 0)
    structured.setdefault("total_amount", 0)
    structured.setdefault("payment_method", None)
    structured["raw_image_path"] = f"uploads/{filename}"

    return structured
