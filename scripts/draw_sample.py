"""Воспроизводимая выборка норм для txt-001 (правило v0.2, см. experiments/txt-001/sample_rule.md).

  python3 scripts/draw_sample.py            # предпросмотр по suggested_type -> selected_norms_PREVIEW.csv
  python3 scripts/draw_sample.py --final    # только если все confirmed_type заполнены -> selected_norms.csv
"""
import csv, random, sys, os
from urllib.parse import urlparse
sys.path.insert(0, os.path.dirname(__file__))
from card_sources import load_cards, load_sources, source_ids, has_specific_locator, locators

CLS = "experiments/txt-001/source_classification.csv"

# Адреса, заменяющие неофициальные URL в файлах источников (ПРОВЕРИТЬ вручную перед фиксацией протокола).
OFFICIAL_OVERRIDES = {
    "CONSTITUTION_MSU": "https://zakon.rada.gov.ua/laws/show/254%D0%BA/96-%D0%B2%D1%80",
    "BUDGET_CODE_UA": "https://zakon.rada.gov.ua/laws/show/2456-17",
    "TAX_CODE_ART265": "https://zakon.rada.gov.ua/laws/show/2755-17",
}

def is_official(url):
    """Официальный текст: сайт Верховной Рады (zakon.rada.gov.ua / rada.gov.ua)."""
    host = urlparse(url or "").netloc.lower()
    return host == "rada.gov.ua" or host.endswith(".rada.gov.ua")

def text_url(sid, sources):
    return OFFICIAL_OVERRIDES.get(sid) or (sources.get(sid, {}).get("url") or "")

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
        w = csv.writer(f)
        w.writerow(["card_id", "source_id", "locator", "title", "text_url", "url_official", "retrieved_on", "edition"])
        for cid in chosen:
            sid = source_ids(cards[cid])[0]; url = text_url(sid, sources)
            w.writerow([cid, ";".join(source_ids(cards[cid])), "; ".join(locators(cards[cid])), cards[cid]["title"],
                        url, "yes" if is_official(url) else "NO", "", ""])
    total = sum(1 for c in cards if int(c[1:]) <= 51)
    print(f"Подходящих карточек (тип act): {len(el)} из {total}; выбрано {len(chosen)}; файл: {out}")
    if not final: print("ПРЕДПРОСМОТР: основан на suggested_type, для протокола не годится.")

if __name__ == "__main__":
    main(final="--final" in sys.argv)
