"""Метрики согласия для txt-001 (протокол experiments/txt-001/protocol.md, раздел 5).

Формат: CSV «длинный», одна строка = одно значение поля нормы:  norm_id,annotator,field,value
  annotator: A, B (люди), SYSTEM (конвейер Host), BASELINE (обычная языковая модель)
  field: Agent, Action, Object, State1, State2, Context, Condition, Exception, Modality, Time, Consequence, OOV
  Для OOV в value записывается описание элемента, который нельзя выразить через поля.

Запуск:  python3 scripts/na_txt.py experiments/txt-001/annotations/*.csv [--synonyms experiments/txt-001/synonyms.csv]
Сопоставление значений: после нормализации (регистр, пробелы, пунктуация по краям) + таблица синонимов variant→canonical.
Для свободных полей точное совпадение жёсткое; спорные пары разрешает третий участник через synonyms.csv.
"""
import csv, sys, itertools, collections, re
from statistics import mean

FIELDS = ["Agent", "Action", "Object", "State1", "State2", "Context", "Condition", "Exception", "Modality", "Time", "Consequence"]
MODALITIES = {"OBL", "PERM", "PROH", "POW", "IMM", "RIGHT"}
HUMANS = {"A", "B"}
EMPTY = {"—", "–", "-", "−"}   # «нет в тексте нормы» (форма разметки: пишіть «—»)

def norm(v):
    return re.sub(r"\s+", " ", v.strip().strip(".,;:").lower())

def load(paths, synonyms=None):
    syn = {}
    if synonyms:
        for r in csv.DictReader(open(synonyms, encoding="utf-8")):
            syn[norm(r["variant"])] = norm(r["canonical"])
    sets, oov = collections.defaultdict(set), collections.Counter()
    nrows = collections.Counter(); problems = []
    for p in paths:
        for r in csv.DictReader(open(p, encoding="utf-8-sig")):
            n, a, f, v = r["norm_id"].strip(), r["annotator"].strip(), r["field"].strip(), r["value"]
            if not n or not a or not v.strip() or v.strip() in EMPTY: continue
            nrows[(n, a)] += 1
            if f == "OOV": oov[(n, a)] += 1; continue
            if f not in FIELDS: problems.append(f"неизвестное поле {f!r} ({n},{a})"); continue
            x = norm(v); x = syn.get(x, x)
            if f == "Modality":
                x = x.upper()
                if x not in MODALITIES: problems.append(f"неизвестная модальность {v!r} ({n},{a})")
            sets[(n, a)].add((f, x))
    return sets, oov, nrows, problems

def jaccard(a, b):
    u = a | b
    return len(a & b) / len(u) if u else None

def pairs(sets):
    """все пары (норма, аннотатор1, аннотатор2, тип пары)"""
    by = collections.defaultdict(list)
    for (n, a) in sets: by[n].append(a)
    for n, anns in sorted(by.items()):
        for x, y in itertools.combinations(sorted(anns), 2):
            kind = "hh" if x in HUMANS and y in HUMANS else ("hs" if {x, y} & {"SYSTEM"} and ({x, y} & HUMANS) else ("hb" if {x, y} & {"BASELINE"} and ({x, y} & HUMANS) else "other"))
            yield n, x, y, kind

def report(paths, synonyms=None):
    sets, oov, nrows, problems = load(paths, synonyms)
    res = collections.defaultdict(list); byfield = collections.defaultdict(lambda: collections.defaultdict(list))
    for n, x, y, kind in pairs(sets):
        j = jaccard(sets[(n, x)], sets[(n, y)])
        if j is not None: res[kind].append(j)
        for f in FIELDS:
            sx = {t for t in sets[(n, x)] if t[0] == f}; sy = {t for t in sets[(n, y)] if t[0] == f}
            jf = jaccard(sx, sy)
            if jf is not None: byfield[kind][f].append(jf)
    out = {"problems": problems, "NA": {k: (mean(v), len(v)) for k, v in res.items()},
           "byfield": {k: {f: (mean(v), len(v)) for f, v in d.items()} for k, d in byfield.items()}}
    tot = sum(nrows.values()); out["OOV"] = (sum(oov.values()) / tot) if tot else 0.0
    return out

def main(argv):
    syn = None
    if "--synonyms" in argv:
        i = argv.index("--synonyms"); syn = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    if not argv: sys.exit(__doc__)
    r = report(argv, syn)
    names = {"hh": "человек–человек (потолок)", "hs": "человек–система", "hb": "человек–базовая линия"}
    for k in ("hh", "hs", "hb"):
        if k in r["NA"]: print(f"NA {names[k]}: {r['NA'][k][0]:.3f}  (пар норм: {r['NA'][k][1]})")
    print("\nПо полям (среднее Жаккара; n = число норм, где поле заполнено хоть у одного):")
    for k in ("hh", "hs", "hb"):
        if k in r["byfield"]:
            print(f"  [{k}]", ", ".join(f"{f} {m:.2f}(n={n})" for f, (m, n) in sorted(r["byfield"][k].items())))
    hh = r["byfield"].get("hh", {})
    weak = [f for f, (m, n) in hh.items() if m < 0.7]
    if weak: print("\nВНИМАНИЕ: NA человек–человек < 0,7 по полям:", weak, "→ по протоколу поле считается недостаточно определённым; схему уточнить новой версией.")
    print(f"\nOOV rate: {r['OOV']:.2%}  (порог протокола: 5%)")
    for p in r["problems"]: print("ПРОБЛЕМА:", p)

if __name__ == "__main__":
    main(sys.argv[1:])
