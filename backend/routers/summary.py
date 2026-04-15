from typing import Optional
from collections import defaultdict
from fastapi import APIRouter
from backend.services import storage_service

router = APIRouter()


@router.get("/summary")
def get_summary(month: Optional[str] = None):
    expenses = storage_service.load_expenses()

    if month:
        expenses = [e for e in expenses if e.get("receipt_date", "").startswith(month)]

    total_amount = sum(e.get("total_amount", 0) for e in expenses)
    this_month_amount = 0
    if not month:
        from datetime import datetime
        current_month = datetime.now().strftime("%Y-%m")
        this_month_amount = sum(
            e.get("total_amount", 0)
            for e in expenses
            if e.get("receipt_date", "").startswith(current_month)
        )

    by_category: dict = defaultdict(int)
    for e in expenses:
        by_category[e.get("category", "기타")] += e.get("total_amount", 0)

    return {
        "total_amount": total_amount,
        "this_month_amount": this_month_amount if not month else total_amount,
        "count": len(expenses),
        "category_summary": [
            {"category": k, "amount": v} for k, v in by_category.items()
        ],
        "month": month,
    }
