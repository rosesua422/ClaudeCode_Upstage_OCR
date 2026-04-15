from typing import Optional
from collections import defaultdict
from fastapi import APIRouter
from backend.services import expense_service

router = APIRouter()


@router.get("/summary")
def get_summary(month: Optional[str] = None):
    expenses = expense_service.get_all()

    if month:
        expenses = [e for e in expenses if e.get("receipt_date", "").startswith(month)]

    total = sum(e.get("total_amount", 0) for e in expenses)
    by_category: dict = defaultdict(int)
    for e in expenses:
        by_category[e.get("category", "기타")] += e.get("total_amount", 0)

    return {
        "total_amount": total,
        "count": len(expenses),
        "by_category": dict(by_category),
        "month": month,
    }
