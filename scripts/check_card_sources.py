"""Проверка пакета msu_ua: схемы карточек и висячие ссылки на источники.
Запуск из корня репозитория:  python3 scripts/check_card_sources.py
Код возврата 1, если есть висячие ссылки."""
import sys, collections
from card_sources import load_cards, load_sources, source_ids, schema_of

def check(pkg="packages/msu_ua"):
    cards, sources = load_cards(pkg), load_sources(pkg)
    schemas = collections.Counter(schema_of(c) for c in cards.values())
    dangling = sorted((cid, sid) for cid, c in cards.items() for sid in source_ids(c) if sid not in sources)
    unused = sorted(set(sources) - {sid for c in cards.values() for sid in source_ids(c)})
    return schemas, dangling, unused

if __name__ == "__main__":
    schemas, dangling, unused = check()
    print("Схемы карточек:", dict(schemas))
    print("Висячие ссылки (карточка → несуществующий источник):", dangling or "нет")
    print("Источники без карточек:", unused or "нет")
    sys.exit(1 if dangling else 0)
