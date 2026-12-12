"""Подтверждение типов источников (experiments/txt-001/source_classification.csv).
  python3 scripts/confirm_types.py status                  # сколько подтверждено, что осталось
  python3 scripts/confirm_types.py set ID ТИП [ID ТИП …]   # подтвердить вручную (решение человека)
  python3 scripts/confirm_types.py accept-suggested        # заполнить ПУСТЫЕ confirmed_type по suggested_type
Допустимые типы: act, act_container, act_history, explanation, legal_position, rate_table, guidance.
"""
import csv, sys
PATH = "experiments/txt-001/source_classification.csv"
TYPES = {"act", "act_container", "act_history", "explanation", "legal_position", "rate_table", "guidance"}

def read():
    with open(PATH, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f); return r.fieldnames, list(r)

def write(fields, rows):
    with open(PATH, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)

def main(a):
    fields, rows = read()
    if not a or a[0] == "status":
        todo = [r["source_id"] for r in rows if not r["confirmed_type"].strip()]
        print(f"Подтверждено {len(rows) - len(todo)} из {len(rows)}. Осталось: {todo or 'ничего'}")
    elif a[0] == "set":
        pairs = a[1:]
        if len(pairs) % 2: sys.exit("Нужны пары: ID ТИП")
        by = {r["source_id"]: r for r in rows}
        for sid, typ in zip(pairs[::2], pairs[1::2]):
            if sid not in by: sys.exit(f"Нет источника {sid}")
            if typ not in TYPES: sys.exit(f"Недопустимый тип {typ}; допустимо: {sorted(TYPES)}")
            by[sid]["confirmed_type"] = typ
        write(fields, rows); print("Записано:", len(pairs) // 2)
    elif a[0] == "accept-suggested":
        n = 0
        for r in rows:
            if not r["confirmed_type"].strip(): r["confirmed_type"] = r["suggested_type"]; n += 1
        write(fields, rows); print("Принято предложенных типов:", n)
    else: sys.exit(__doc__)

if __name__ == "__main__":
    main(sys.argv[1:])
