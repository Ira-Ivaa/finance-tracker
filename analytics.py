from collections import defaultdict
from decimal import Decimal


def totals(ops):
    """Доходы, расходы, баланс. Переводы (transfer) не учитываются."""
    income = sum((o["amount"] for o in ops if o["kind"] == "income"), Decimal(0))
    expense = sum((o["amount"] for o in ops if o["kind"] == "expense"), Decimal(0))
    return income, expense, income - expense


def by_category(ops):
    """Расходы по категориям, от больших к меньшим: [(категория, сумма), ...]"""
    result = defaultdict(Decimal)
    for o in ops:
        if o["kind"] == "expense":
            result[o["category"]] += o["amount"]
    return sorted(result.items(), key=lambda x: x[1], reverse=True)


def by_month(ops):
    """Доходы и расходы по месяцам: {'2026-10': [доходы, расходы], ...}"""
    result = defaultdict(lambda: [Decimal(0), Decimal(0)])
    for o in ops:
        month = o["date"].strftime("%Y-%m")
        if o["kind"] == "income":
            result[month][0] += o["amount"]
        elif o["kind"] == "expense":
            result[month][1] += o["amount"]
    return dict(sorted(result.items()))


def filter_ops(ops, date_from=None, date_to=None, kind=None, category=None):
    """Оставляет операции, подходящие под все заданные условия (None = условие не задано)."""
    result = []
    for o in ops:
        if date_from and o["date"] < date_from:
            continue
        if date_to and o["date"] > date_to:
            continue
        if kind and o["kind"] != kind:
            continue
        if category and o["category"].lower() != category.lower():
            continue
        result.append(o)
    return result
