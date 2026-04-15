import os
import re
import json
import uuid
import requests
from datetime import datetime, timezone


def parse_receipt_image(file_bytes: bytes, filename: str) -> dict:
    api_key = os.environ["UPSTAGE_API_KEY"]

    # Step 1: Upstage Document OCR
    url = "https://api.upstage.ai/v1/document-digitization"
    headers = {"Authorization": f"Bearer {api_key}"}
    files = {"document": (filename, file_bytes)}
    data = {"model": "document-parse"}

    resp = requests.post(url, headers=headers, files=files, data=data)
    resp.raise_for_status()

    ocr_result = resp.json()
    raw_text = ocr_result.get("text") or "\n".join(
        page.get("text", "") for page in ocr_result.get("pages", [])
    )

    # Step 2: Extract structured data with ChatUpstage
    from langchain_upstage import ChatUpstage
    from langchain_core.messages import HumanMessage, SystemMessage

    llm = ChatUpstage()

    system_prompt = """당신은 영수증 텍스트에서 구조화된 지출 정보를 추출하는 전문가입니다.
주어진 OCR 텍스트에서 아래 JSON 형식으로 데이터를 추출하세요.
값이 없으면 null을 사용하세요. 반드시 유효한 JSON만 반환하세요. 설명 없이 JSON만 출력하세요.

{
  "store_name": "가게명",
  "receipt_date": "YYYY-MM-DD",
  "receipt_time": "HH:MM",
  "category": "카테고리(식료품/외식/카페/편의점/기타 중 하나)",
  "items": [
    {"name": "상품명", "quantity": 1, "unit_price": 1000, "total_price": 1000}
  ],
  "subtotal": 10000,
  "discount": 0,
  "tax": 0,
  "total_amount": 10000,
  "payment_method": "결제수단(신용카드/현금/간편결제/기타)"
}"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"다음 영수증 텍스트에서 정보를 추출하세요:\n\n{raw_text}"),
    ]

    response = llm.invoke(messages)
    content = response.content

    # JSON 파싱
    json_match = re.search(r'\{.*\}', content, re.DOTALL)
    structured = json.loads(json_match.group()) if json_match else {}

    now = datetime.now(timezone.utc)
    expense = {
        "id": str(uuid.uuid4()),
        "created_at": now.isoformat(),
        "store_name": structured.get("store_name") or "알 수 없음",
        "receipt_date": structured.get("receipt_date") or now.strftime("%Y-%m-%d"),
        "receipt_time": structured.get("receipt_time"),
        "category": structured.get("category") or "기타",
        "items": structured.get("items") or [],
        "subtotal": structured.get("subtotal") or 0,
        "discount": structured.get("discount") or 0,
        "tax": structured.get("tax") or 0,
        "total_amount": structured.get("total_amount") or 0,
        "payment_method": structured.get("payment_method") or "기타",
        "raw_image_path": f"uploads/{filename}",
    }

    return expense
