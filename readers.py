import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

KINDS = {"+": "income", "-": "expense"}

VALID_KINDS = ("income", "expense", "transfer")


def parse_row(date_s, kind, category, amount_s, desc=""):
    """Проверяет поля одной строки и возвращает словарь-операцию, иначе бросает ValueError."""
    try:
        d = datetime.strptime(date_s.strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError(f"неверная дата '{date_s.strip()}', нужен формат ГГГГ-ММ-ДД")

    kind = KINDS.get(kind.strip(), kind.strip())
    if kind not in VALID_KINDS:
        raise ValueError(f"неизвестный тип операции '{kind}'")

    try:
        amount = Decimal(amount_s.strip().replace(",", "."))
    except InvalidOperation:
        raise ValueError(f"сумма '{amount_s.strip()}' не число")
    if amount <= 0:
        raise ValueError("сумма должна быть больше нуля")

    return {
        "date": d,
        "kind": kind,
        "category": category.strip(),
        "amount": amount,
        "description": desc.strip(),
    }


def read_csv(path):
    """Читает CSV-файл. Возвращает (список операций, список ошибок)."""
    ops, errors = [], []

    with open(path, encoding="utf-8", newline="") as f:
        for n, row in enumerate(csv.DictReader(f), start=2):
            try:
                ops.append(parse_row(row["date"], row["type"], row["category"],
                                     row["amount"], row.get("description") or ""))
            except (ValueError, KeyError) as e:
                errors.append(f"{path}, строка {n}: {e}")
    return ops, errors


def read_txt(path):
    """Читает TXT-файл с полями через "|". Возвращает (список операций, список ошибок)."""
    ops, errors = [], []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, start=1):
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            parts = line.split("|")

            if len(parts) < 4:
                errors.append(f"{path}, строка {n}: неполная строка")
                continue
            try:
                ops.append(parse_row(*parts[:5]))
            except ValueError as e:
                errors.append(f"{path}, строка {n}: {e}")
    return ops, errors


READERS = {".csv": read_csv, ".txt": read_txt}


def load(path):
    """Читает файл любого поддерживаемого формата. Возвращает (операции, ошибки)."""
    ext = Path(path).suffix.lower()
    if ext not in READERS:
        raise ValueError(f"формат {ext} не поддерживается")
    return READERS[ext](path)
