"""NA_gen и NA_hh для эксперимента img-001 (Глава 21, протокол experiments/img-001).

Формат аннотации (по одному объекту на изображение и аннотатора), см. experiments/img-001/annotation_form.md:
  {"image_id": "T1-001_S_s1", "scenario": "T1-001", "condition": "S", "seed": 1,
   "annotator": "A", "confirmed": ["obj:cup", ...], "extra": ["obj:saucer"], "oov": ["steam shape"]}

NA_gen = |confirmed| / (|spec| + |extra|)   (= |S∩I| / |S∪I|)
NA_hh  = Жаккар между (confirmed ∪ extra) двух аннотаторов одного изображения.
Использование:  python scripts/na_gen.py experiments/img-001/scenarios.json annotations.json
"""
import json, sys
from collections import defaultdict
from statistics import mean

def na_gen(spec, confirmed, extra):
    spec, confirmed, extra = set(spec), set(confirmed), set(extra)
    unknown = confirmed - spec
    if unknown:
        raise ValueError(f"confirmed содержит элементы вне спецификации: {sorted(unknown)}")
    if extra & spec:
        raise ValueError(f"extra пересекается со спецификацией: {sorted(extra & spec)}")
    union = len(spec) + len(extra)
    return len(confirmed) / union if union else 0.0

def na_hh(a, b):
    a = set(a["confirmed"]) | set(a["extra"]); b = set(b["confirmed"]) | set(b["extra"])
    u = a | b
    return len(a & b) / len(u) if u else 1.0

def main(scen_path, ann_path):
    spec = {s["id"]: s for s in json.load(open(scen_path, encoding="utf-8"))["scenarios"]}
    anns = json.load(open(ann_path, encoding="utf-8"))
    rows, by_img, oov, total_elems = [], defaultdict(list), 0, 0
    for a in anns:
        s = spec[a["scenario"]]
        v = na_gen(s["elements"], a["confirmed"], a["extra"])
        rows.append((s["level"], a["condition"], v)); by_img[a["image_id"]].append(a)
        oov += len(a.get("oov", [])); total_elems += len(a["confirmed"]) + len(a["extra"]) + len(a.get("oov", []))
    print("NA_gen по (уровень, условие):")
    agg = defaultdict(list)
    for lvl, cond, v in rows: agg[(lvl, cond)].append(v)
    for k in sorted(agg): print(f"  {k[0]} {k[1]:>3}: {mean(agg[k]):.3f}  (n={len(agg[k])})")
    hh = [na_hh(*v[:2]) for v in by_img.values() if len(v) >= 2]
    if hh: print(f"NA_hh (потолок): {mean(hh):.3f}  (изображений с двумя аннотаторами: {len(hh)})")
    if total_elems: print(f"OOV rate: {oov/total_elems:.3%}  (порог протокола: 5%)")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
