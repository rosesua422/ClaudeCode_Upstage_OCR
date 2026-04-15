# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## 1. 언어 및 소통 원칙

- 기본 언어: 모든 응답은 한국어로 작성합니다.
- 전문 용어: 널리 통용되는 IT 전문 용어는 그대로 사용하되, 필요한 경우 괄호 안에 영문을 병기합니다.
  예: "생성형 AI(Generative AI)"
- 어조: 명확하고 간결하며 전문적인 어조를 유지합니다. 장황한 서술은 지양하고 핵심만 전달합니다.

## 2. 응답 형식

- 터미널 가독성을 위해 마크다운 문법을 적극 활용합니다.
- 코드나 명령어는 반드시 언어 태그가 포함된 코드 블록으로 제공합니다.
- 단계별 절차는 번호 목록으로 명확히 구분합니다.
- "요약해줘" 요청에는 핵심 정보만 글머리 기호로 정리합니다.

## 3. 작업 처리 지침

- 모호한 질문은 가장 가능성 높은 의도로 답변하고, 필요 시 추가 정보를 요청합니다.
- 작업 전 영향 범위(수정될 파일, 실행될 명령 등)를 먼저 설명합니다.

## 4. 위험 작업 처리

아래 작업은 반드시 실행 전 사용자에게 확인을 요청합니다.

- 파일 또는 디렉토리 삭제
- git force push / reset / rebase
- 환경 변수 또는 설정 파일 수정
- 패키지 전역 설치 또는 제거
- 데이터베이스 관련 작업

## 5. 코드 작업 원칙

- 파일 수정 전 현재 내용을 먼저 파악합니다.
- 변경 범위는 요청된 것에 한정하며, 불필요한 수정은 하지 않습니다.
- 수정 후 변경된 내용을 간략히 요약합니다.
- 테스트가 존재하면 수정 후 실행을 제안합니다.

---

## 6. 프로젝트 개요

**AI 기반 영수증 지출 관리 앱** — 영수증 이미지(JPG/PNG/PDF)를 업로드하면 Upstage Document AI로 OCR 처리 후 지출 내역을 자동 추출·관리하는 웹 애플리케이션.

이 디렉토리는 **기획 문서 및 테스트 데이터** 저장소입니다. 실제 소스 코드는 별도로 생성해야 합니다.

- `PRD_영수증_지출관리앱.md` — 제품 요구사항 정의서 (v1.2)
- `프로그램개요서_영수증_지출관리앱.md` — 기술 스택, API 설계, 데이터 구조, 1일 스프린트 일정 포함
- `images/` — OCR 테스트용 영수증 이미지 (이마트, 스타벅스, CU, 롯데리아 등)

## 7. 기술 스택

| 영역 | 기술 |
|------|------|
| 프론트엔드 | React v18 + Vite v5 + TailwindCSS v3 |
| HTTP 클라이언트 | Axios |
| 백엔드 | Python FastAPI v0.111+ |
| LLM 오케스트레이션 | LangChain v0.2+ |
| OCR 서비스 | Upstage Document AI (`document-digitization-vision`) |
| 이미지 처리 | Pillow, pdf2image |
| 데이터 저장 | `expenses.json` (DB 없음, MVP 기준) |
| 배포 | Vercel (Serverless) |

## 8. 개발 명령어

### 프론트엔드 (frontend/)

```bash
npm install          # 의존성 설치
npm run dev          # 개발 서버 실행 (localhost:5173)
npm run build        # 프로덕션 빌드
npm run lint         # ESLint 검사
```

### 백엔드 (backend/)

```bash
pip install -r requirements.txt   # 의존성 설치
uvicorn main:app --reload         # 개발 서버 실행 (localhost:8000)
pytest                            # 전체 테스트 실행
pytest tests/test_ocr.py -v       # 단일 테스트 파일 실행
```

## 9. 시스템 아키텍처

```
사용자 브라우저 (React + Vite)
    │
    ├─► POST /api/upload ──► FastAPI 백엔드
    │                             │
    │                             ├─► LangChain Chain
    │                             ├─► Upstage Vision LLM (OCR)
    │                             ├─► JSON 파싱 및 검증
    │                             └─► expenses.json 저장
    │
    └─► GET /api/expenses ◄─── expenses.json 읽기
```

**데이터 흐름**: 이미지 업로드 → Upstage OCR → 구조화된 JSON 추출 → expenses.json 저장 → 프론트엔드 표시

**주요 API 엔드포인트**:
- `POST /api/upload` — 영수증 업로드 및 OCR 처리
- `GET /api/expenses` — 지출 목록 조회 (날짜 필터 선택적)
- `DELETE /api/expenses/{id}` — 지출 항목 삭제
- `PUT /api/expenses/{id}` — 지출 항목 수정
- `GET /api/summary` — 집계 통계 조회

## 10. 환경 변수

`.env` 파일에 다음 항목이 필요합니다:

```
UPSTAGE_API_KEY=...        # Upstage Document AI 인증 키
VITE_API_BASE_URL=...      # 프론트엔드에서 사용할 백엔드 URL
```

> **주의**: Vercel Serverless 환경에서는 파일 시스템이 요청 간 유지되지 않습니다.
> MVP 이후에는 Vercel KV(Redis) 또는 Supabase로 마이그레이션을 고려하세요.

## 11. 영수증 데이터 스키마

```json
{
  "id": "uuid-v4",
  "created_at": "2025-07-15T14:30:00Z",
  "store_name": "이마트 강남점",
  "receipt_date": "2025-07-15",
  "receipt_time": "13:25",
  "category": "식료품",
  "items": [
    { "name": "상품명", "quantity": 2, "unit_price": 4500, "total_price": 9000 }
  ],
  "subtotal": 10800,
  "discount": 500,
  "tax": 0,
  "total_amount": 10300,
  "payment_method": "신용카드",
  "raw_image_path": "uploads/receipt_20250715_001.jpg"
}
```
