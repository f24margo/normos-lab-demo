"""Воспроизводимая выборка норм для txt-001 (правило v0.2, см. experiments/txt-001/sample_rule.md).

  python3 scripts/draw_sample.py            # предпросмотр по suggested_type -> selected_norms_PREVIEW.csv
  python3 scripts/draw_sample.py --final    # только если все confirmed_type заполнены -> selected_norms.csv
"""
import csv, random, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from card_sources import load_cards, load_sources, source_ids, has_specific_locator

CLS = "experiments/txt-001/source_classification.csv"

def read_classification(path=CLS):
    return {r["source_id"]: r for r in csv.DictReader(open(path, encoding="utf-8"))}

def eligible_cards(cards, sources, cls, use_confirmed, max_n=51):
    """Карточки N01..N{max_n}: источники существуют, ВСЕ имеют тип 'act', у карточки указана конкретная статья/пункт."""
    out = []
    for cid in sorted(cards):
        if int(cid[1:]) > max_n: continue
        ids = source_ids(cards[cid])
        if not ids or any(i not in sources or i not in cls for i in ids): continue
        if not has_specific_locator(cards[cid]): continue
        col = "confirmed_type" if use_confirmed else "suggested_type"
        types = [(cls[i][col] or "").strip() for i in ids]
        if all(t == "act" for t in types): out.append(cid)
    return out

def draw(eligible, n=20, seed=2026):
    return sorted(random.Random(seed).sample(eligible, min(n, len(eligible))))

def main(final=False):
    cards, sources, cls = load_cards(), load_sources(), read_classification()
    if final:
        missing = [s for s, r in cls.items() if not (r["confirmed_type"] or "").strip()]
        if missing:
            sys.exit(f"Не подтверждён тип у {len(missing)} источников: {missing[:5]}…  Заполните confirmed_type.")
    el = eligible_cards(cards, sources, cls, use_confirmed=final)
    chosen = draw(el)
    out = "experiments/txt-001/selected_norms.csv" if final else "experiments/txt-001/selected_norms_PREVIEW.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["card_id", "source_id", "title", "source_text_url_date"])
        for cid in chosen:
            w.writerow([cid, ";".join(source_ids(cards[cid])), cards[cid]["title"], ""])
    total = sum(1 for c in cards if int(c[1:]) <= 51)
    print(f"Подходящих карточек (тип act): {len(el)} из {total}; выбрано {len(chosen)}; файл: {out}")
    if not final: print("ПРЕДПРОСМОТР: основан на suggested_type, для протокола не годится.")

if __name__ == "__main__":
    main(final="--final" in sys.argv)
