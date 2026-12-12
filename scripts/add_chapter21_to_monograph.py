"""Добавляет Часть V / Главу 21 в текст монографии (оглавление + тело) из docs/theory/chapter-21-images.md.
Идемпотентно: повторный запуск ничего не меняет. Манифест (Frozen v0.1) и Главы −1…20 НЕ затрагиваются.
Запуск из корня репозитория:  python3 scripts/add_chapter21_to_monograph.py
Затем проверить:  git diff --stat   и   git diff | head -80
"""
import glob, re, sys

MARK = "Часть V. Расширения теории"
TOC_AFTER = "Глава 20. Перспективы развития нормативно-формализованной лингвистики"
TOC_ADD = ["Часть V. Расширения теории (черновик, вне Frozen v0.1)",
           "Глава 21. Нормативное описание образов: переходы сцены и проверка на генерации изображений"]
END = "Конец монографии"

def md_to_txt(md):
    out, in_table = [], False
    for line in md.splitlines():
        s = line.rstrip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r"-+", c) for c in cells): continue
            out.append(" — ".join(c for c in cells if c)); continue
        s = re.sub(r"^#{1,6}\s*", "", s)
        s = re.sub(r"^>\s?", "", s)
        s = s.replace("**", "").replace("`", "")
        out.append(s)
    txt = "\n".join(out)
    return re.sub(r"\n{3,}", "\n\n", txt).strip()

def main():
    path = (glob.glob("docs/theory/Нормативно*.txt") or [None])[0]
    if not path: sys.exit("Не найден docs/theory/Нормативно*.txt (запускайте из корня репозитория)")
    md = open("docs/theory/chapter-21-images.md", encoding="utf-8").read()
    text = open(path, encoding="utf-8").read()
    if MARK in text.split(END)[0].split("Оглавление")[0] or text.count(MARK) > 1:
        print("Уже добавлено, ничего не меняю."); return
    # 1) оглавление
    lines = text.split("\n"); i = lines.index(TOC_AFTER)
    lines[i + 1:i + 1] = TOC_ADD
    text = "\n".join(lines)
    # 2) тело: перед «Конец монографии»
    head, sep, tail = text.rpartition(END)
    if not sep: sys.exit("Не найден маркер конца монографии")
    body = md_to_txt(md.replace("# Часть V. Расширения теории\n", "Часть V. Расширения теории\n", 1))
    text = head.rstrip("\n") + "\n\n" + body + "\n\n" + sep + tail
    open(path, "w", encoding="utf-8").write(text)
    print("Готово:", path)

if __name__ == "__main__":
    main()
