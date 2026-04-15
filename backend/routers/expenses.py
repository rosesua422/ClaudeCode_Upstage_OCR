from typing import Optional
from fastapi import APIRouter, HTTPException
from backend.services import expense_service

router = APIRouter()


@router.get("/expenses")
def get_expenses(from_date: Optional[str] = None, to_date: Optional[str] = None):
    return expense_service.get_all(from_date, to_date)


@router.delete("/expenses/{expense_id}")
def delete_expense(expense_id: str):
    if not expense_service.delete(expense_id):
        raise HTTPException(404, "해당 지출 항목을 찾을 수 없습니다.")
    return {"message": "삭제되었습니다.", "id": expense_id}


@router.put("/expenses/{expense_id}")
def update_expense(expense_id: str, updates: dict):
    updated = expense_service.update(expense_id, updates)
    if not updated:
        raise HTTPException(404, "해당 지출 항목을 찾을 수 없습니다.")
    return updated
