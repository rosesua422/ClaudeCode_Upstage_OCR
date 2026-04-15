from typing import Optional
from fastapi import APIRouter, HTTPException
from backend.services import storage_service

router = APIRouter()


@router.get("/expenses")
def get_expenses(from_date: Optional[str] = None, to_date: Optional[str] = None):
    return storage_service.get_filtered_expenses(from_date, to_date)


@router.delete("/expenses/{expense_id}")
def delete_expense(expense_id: str):
    if not storage_service.delete_expense(expense_id):
        raise HTTPException(status_code=404, detail="해당 지출 항목을 찾을 수 없습니다.")
    return {"message": "삭제되었습니다.", "id": expense_id}


@router.put("/expenses/{expense_id}")
def update_expense(expense_id: str, updates: dict):
    updated = storage_service.update_expense(expense_id, updates)
    if not updated:
        raise HTTPException(status_code=404, detail="해당 지출 항목을 찾을 수 없습니다.")
    return updated
