import argparse
from readers import load
from datetime import datetime
from analytics import totals, by_category, by_month, filter_ops

KIND_SIGNS = {"income": "+", "expense": "-", "transfer": "↔"}


def load_all(paths):
    """Читает все файлы, возвращает общий список операций (по дате) и список ошибок."""
    all_ops, all_errors = [], []

    for path in paths:
        try:
            ops, errors = load(path)
        except FileNotFoundError:
            all_errors.append(f"{path}: файл не найден")
            continue
        except ValueError as e:
            all_errors.append(f"{path}: {e}")
            continue
        all_ops.extend(ops)
        all_errors.extend(errors)

    all_ops.sort(key=lambda o: o["date"])
    return all_ops, all_errors


def parse_date(s):
    """Превращает строку из --from/--to в дату; при ошибке argparse выводит сообщение."""
    try:
        return datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"неверная дата '{s}', нужен формат ГГГГ-ММ-ДД")


def print_errors(errors):
    """Печатает блок предупреждений, если ошибки есть."""
    if errors:
        print(f"\nПредупреждения ({len(errors)}):")
        for e in errors:
            print("  " + e)


BAR_WIDTH = 20


def make_bar(value, max_value):
    """Столбик из █: самая большая сумма = BAR_WIDTH символов, остальные пропорционально."""
    if max_value == 0:
        return ""
    return "█" * round(value / max_value * BAR_WIDTH)


def cmd_show(args):
    """Команда show: список операций с фильтрами."""
    ops, errors = load_all(args.files)
    ops = filter_ops(ops, date_from=args.date_from, date_to=args.date_to,
                     kind=args.kind, category=args.category)

    print(f"{'Дата':<12}{'Тип':<5}{'Категория':<18}{'Сумма':>10}  Описание")

    for o in ops:
        print(f"{str(o['date']):<12}{KIND_SIGNS[o['kind']]:<5}"
              f"{o['category']:<18}{o['amount']:>10.2f}  {o['description']}")

    print(f"\nВсего операций: {len(ops)}")

    print_errors(errors)


def cmd_balance(args):
    """Команда balance: доходы, расходы и баланс за период."""
    ops, errors = load_all(args.files)
    ops = filter_ops(ops, date_from=args.date_from, date_to=args.date_to)
    income, expense, balance = totals(ops)
    print(f"Доходы:  {income:>12.2f}")
    print(f"Расходы: {expense:>12.2f}")
    print(f"Баланс:  {balance:>+12.2f}")
    print_errors(errors)


def cmd_report(args):
    """Команда report: отчёт по категориям или по месяцам."""
    ops, errors = load_all(args.files)

    if args.by == "category":
        categories = by_category(ops)
        income, expense, balance = totals(ops)
        if categories:
            max_amount = categories[0][1]
        else:
            max_amount = 0

        print(f"{'Категория':<18}{'Сумма':>12}{'Доля':>7}")
        for category, amount in categories:
            percent = amount / expense * 100
            bar = make_bar(amount, max_amount)
            print(f"{category:<18}{amount:>12.2f}{percent:>6.0f}%  {bar}")
        print("-" * 37)
        print(f"{'Итого расходов':<18}{expense:>12.2f}")

    elif args.by == "month":
        print(f"{'Месяц':<10}{'Доходы':>12}{'Расходы':>12}{'Баланс':>12}")
        for month, values in by_month(ops).items():
            income = values[0]
            expense = values[1]
            print(f"{month:<10}{income:>12.2f}{expense:>12.2f}{income - expense:>+12.2f}")

    print_errors(errors)


def main():
    """Описывает команды, разбирает аргументы и запускает нужную команду."""
    parser = argparse.ArgumentParser(prog="fintrack", description="Финансовый трекер")

    sub = parser.add_subparsers(dest="command", required=True)

    p_show = sub.add_parser("show", help="список операций")
    p_show.add_argument("files", nargs="+", help="файлы с операциями (.csv, .txt)")
    p_show.add_argument("--from", dest="date_from", type=parse_date, help="с даты ГГГГ-ММ-ДД")
    p_show.add_argument("--to", dest="date_to", type=parse_date, help="по дату ГГГГ-ММ-ДД")
    p_show.add_argument("--kind", choices=["income", "expense", "transfer"], help="только операции этого типа")
    p_show.add_argument("--category", help="только эта категория")
    p_show.set_defaults(func=cmd_show)

    p_balance = sub.add_parser("balance", help="доходы, расходы и баланс")
    p_balance.add_argument("files", nargs="+", help="файлы с операциями (.csv, .txt)")
    p_balance.add_argument("--from", dest="date_from", type=parse_date, help="с даты ГГГГ-ММ-ДД")
    p_balance.add_argument("--to", dest="date_to", type=parse_date, help="по дату ГГГГ-ММ-ДД")
    p_balance.set_defaults(func=cmd_balance)

    p_report = sub.add_parser("report", help="отчёт по категориям или по месяцам")
    p_report.add_argument("files", nargs="+", help="файлы с операциями (.csv, .txt)")
    p_report.add_argument("--by", choices=["category", "month"], default="category",
                          help="группировка: category — по категориям, month — по месяцам")
    p_report.set_defaults(func=cmd_report)

    args = parser.parse_args()

    args.func(args)


if __name__ == "__main__":
    main()
