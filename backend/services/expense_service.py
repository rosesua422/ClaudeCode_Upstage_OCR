import json
from pathlib import Path

DATA_FILE = Path(__file__).parent.parent / "data" / "expenses.json"


def _load() -> list:
    if not DATA_FILE.exists():
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(data: list):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_all(from_date: str = None, to_date: str = None) -> list:
    expenses = _load()
    if from_date:
        expenses = [e for e in expenses if e.get("receipt_date", "") >= from_date]
    if to_date:
        expenses = [e for e in expenses if e.get("receipt_date", "") <= to_date]
    return expenses


def save(expense: dict) -> dict:
    expenses = _load()
    expenses.append(expense)
    _save(expenses)
    return expense


def delete(expense_id: str) -> bool:
    expenses = _load()
    new_expenses = [e for e in expenses if e["id"] != expense_id]
    if len(new_expenses) == len(expenses):
        return False
    _save(new_expenses)
    return True


def update(expense_id: str, updates: dict) -> dict | None:
    expenses = _load()
    for i, e in enumerate(expenses):
        if e["id"] == expense_id:
            expenses[i] = {**e, **updates, "id": expense_id}
            _save(expenses)
            return expenses[i]
    return None
