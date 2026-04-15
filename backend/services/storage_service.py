import json
import uuid
from pathlib import Path
from datetime import datetime, timezone

DATA_FILE = Path(__file__).parent.parent / "data" / "expenses.json"


def load_expenses() -> list:
    if not DATA_FILE.exists():
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_expenses(data: list) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def append_expense(item: dict) -> dict:
    """UUID와 created_at을 부여하고 expenses.json에 추가 저장한다."""
    item["id"] = str(uuid.uuid4())
    item["created_at"] = datetime.now(timezone.utc).isoformat()
    expenses = load_expenses()
    expenses.append(item)
    save_expenses(expenses)
    return item


def get_filtered_expenses(from_date: str = None, to_date: str = None) -> list:
    expenses = load_expenses()
    if from_date:
        expenses = [e for e in expenses if e.get("receipt_date", "") >= from_date]
    if to_date:
        expenses = [e for e in expenses if e.get("receipt_date", "") <= to_date]
    return expenses


def delete_expense(expense_id: str) -> bool:
    expenses = load_expenses()
    filtered = [e for e in expenses if e["id"] != expense_id]
    if len(filtered) == len(expenses):
        return False
    save_expenses(filtered)
    return True


def update_expense(expense_id: str, updates: dict) -> dict | None:
    expenses = load_expenses()
    for i, e in enumerate(expenses):
        if e["id"] == expense_id:
            # id, created_at은 변경 불가
            updates.pop("id", None)
            updates.pop("created_at", None)
            expenses[i] = {**e, **updates}
            save_expenses(expenses)
            return expenses[i]
    return None
