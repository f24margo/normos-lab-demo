"""Общие функции: достать id источника из карточки (поддерживает три схемы, см. check_card_sources.py)."""
import json, glob, os

def load_cards(pkg="packages/msu_ua"):
    out = {}
    for f in sorted(glob.glob(os.path.join(pkg, "cards", "*.json"))):
        c = json.load(open(f, encoding="utf-8")); out[c["id"]] = c
    return out

def load_sources(pkg="packages/msu_ua"):
    out = {}
    for f in sorted(glob.glob(os.path.join(pkg, "sources", "*.json"))):
        d = json.load(open(f, encoding="utf-8")); out[d["id"]] = d
    return out

def source_ids(card):
    """Схема A (NKS-013): source={'act_id':..}; схема B: source='LAW_MSU'; схема C: sources=[{'source_id':..}]."""
    s = card.get("source")
    if isinstance(s, dict): return [s["act_id"]]
    if isinstance(s, str): return [s]
    return [x["source_id"] for x in card.get("sources", [])]

def schema_of(card):
    s = card.get("source")
    if isinstance(s, dict): return "A:source{}"
    if isinstance(s, str): return "B:source+article"
    if "sources" in card: return "C:sources[]"
    return "?:none"

GENERIC_LOCATORS = {"", "general", "none"}

def locators(card):
    """Статья/пункт, на который ссылается карточка (список строк; пусто = нет)."""
    s = card.get("source")
    if isinstance(s, dict): v = [s.get("article")]
    elif isinstance(s, str): v = [card.get("article")]
    else: v = [x.get("locator") for x in card.get("sources", [])]
    return [str(x) for x in v if x is not None]

def has_specific_locator(card):
    """True, если у карточки указана конкретная статья/пункт (не «General» и не пусто)."""
    loc = locators(card)
    return bool(loc) and all(x.strip().lower() not in GENERIC_LOCATORS for x in loc)
