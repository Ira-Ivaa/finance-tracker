import argparse              
from readers import load     

KIND_SIGNS = {"income": "+", "expense": "-", "transfer": "↔"}


def load_all(paths):
    all_ops, all_errors = [], []

    for path in paths:
        ops, errors = load(path)

        all_ops.extend(ops)
        all_errors.extend(errors)

    all_ops.sort(key=lambda o: o["date"])
    return all_ops, all_errors


def cmd_show(args):
    ops, errors = load_all(args.files)

    print(f"{'Дата':<12}{'Тип':<5}{'Категория':<18}{'Сумма':>10}  Описание")

    for o in ops:
        print(f"{str(o['date']):<12}{KIND_SIGNS[o['kind']]:<5}"
              f"{o['category']:<18}{o['amount']:>10.2f}  {o['description']}")

    print(f"\nВсего операций: {len(ops)}")

    if errors:
        print(f"\nПредупреждения ({len(errors)}):")
        for e in errors:
            print("  " + e)


def main():
    parser = argparse.ArgumentParser(prog="fintrack", description="Финансовый трекер")

    sub = parser.add_subparsers(dest="command", required=True)

    p_show = sub.add_parser("show", help="список операций")
    p_show.add_argument("files", nargs="+", help="файлы с операциями (.csv, .txt)")
    p_show.set_defaults(func=cmd_show)

    args = parser.parse_args()

    args.func(args)


if __name__ == "__main__":
    main()
