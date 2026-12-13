"""Генерирует автономную страницу разметки txt-001 (один HTML-файл, работает без сервера и интернета).
Читает experiments/txt-001/norm_texts.md и annotation_form.md; НЕ содержит ответов системы и модели (слепая разметка).
Запуск из корня репозитория:  python3 scripts/make_annotation_page.py
Результат: experiments/txt-001/annotation_page.html  (открыть двойным щелчком; ответы автосохраняются в браузере;
кнопка «Завантажити CSV» даёт файл annotations_<A|B>.csv в формате для scripts/na_txt.py).
"""
import html, json, pathlib, re

R = pathlib.Path("experiments/txt-001")

def read_norms(path=R / "norm_texts.md"):
    out = []
    for block in path.read_text(encoding="utf-8").split("## ")[1:]:
        parts = block.strip().split("\n\n")
        out.append((parts[0].strip(), "\n\n".join(parts[2:]).strip()))
    return out

def read_form(path=R / "annotation_form.md"):
    form = path.read_text(encoding="utf-8")
    rules = form[form.index("Заповнюйте"):form.index("Поля:")].strip()
    fields = re.findall(r"(?m)^- (\w+) \((.*)\)$", form)
    return rules, fields

JS = r"""
const FIELDS = __FIELDS__, NORMS = __NORMS__;
function esc(v){ return '"' + String(v).replace(/"/g, '""') + '"'; }
function buildCsv(annot, get){
  const rows = [['norm_id','annotator','field','value']];
  for (const n of NORMS) for (const f of FIELDS) {
    const v = String(get(n, f) || '').trim();
    if (v && !['—','–','-','−'].includes(v)) rows.push([n, annot, f, v]);
  }
  return rows.map(r => r.map(esc).join(',')).join('\n') + '\n';
}
if (typeof document !== 'undefined') {
  const key = (n, f) => 'txt001:' + n + ':' + f;
  const area = (n, f) => document.getElementById(n + '__' + f);
  const get = (n, f) => area(n, f).value;
  function progress(){
    const done = NORMS.filter(n => FIELDS.some(f => get(n, f).trim())).length;
    document.getElementById('prog').textContent = 'Опрацьовано норм: ' + done + ' з ' + NORMS.length;
  }
  for (const n of NORMS) for (const f of FIELDS) {
    const a = area(n, f);
    try { const s = localStorage.getItem(key(n, f)); if (s !== null) a.value = s; } catch (e) {}
    a.addEventListener('input', () => { try { localStorage.setItem(key(n, f), a.value); } catch (e) {} progress(); });
  }
  const who = document.getElementById('who');
  try { const s = localStorage.getItem('txt001:annotator'); if (s) who.value = s; } catch (e) {}
  who.addEventListener('input', () => { try { localStorage.setItem('txt001:annotator', who.value); } catch (e) {} });
  document.querySelectorAll('.dl').forEach(b => b.addEventListener('click', () => {
    const annot = who.value.trim();
    if (!annot) { alert('Спочатку впишіть ваш код розмітника (A або B).'); who.focus(); return; }
    const blob = new Blob([buildCsv(annot, get)], {type: 'text/csv;charset=utf-8'});
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
    a.download = 'annotations_' + annot + '.csv'; document.body.appendChild(a); a.click(); a.remove();
  }));
  progress();
}
"""

def build_page():
    norms, (rules, fields) = read_norms(), read_form()
    e = html.escape
    sections = []
    for cid, text in norms:
        rows = "".join(f'<h3>{e(n)} <span>({e(d)})</span></h3><textarea id="{cid}__{n}"></textarea>' for n, d in fields)
        sections.append(f'<section><h2>Норма {e(cid)}</h2><div class="n">{e(text)}</div>{rows}</section>')
    js = JS.replace("__FIELDS__", json.dumps([n for n, _ in fields])).replace("__NORMS__", json.dumps([c for c, _ in norms]))
    return f"""<!doctype html><html lang="uk"><meta charset="utf-8"><title>Розмітка txt-001</title>
<style>body{{font:22px/1.5 -apple-system,sans-serif;max-width:900px;margin:30px auto;padding:0 20px;background:#fff;color:#000}}
.n,.r{{white-space:pre-wrap;border:3px solid #000;padding:16px}}h3 span{{font-weight:400}}section{{margin:50px 0;border-top:6px solid #000}}
textarea{{width:100%;height:76px;font-size:22px;border:2px solid #000}}input{{font-size:24px;width:6em;border:2px solid #000}}
button{{font-size:24px;padding:12px 22px;margin:14px 0}}#prog{{font-weight:700}}</style>
<h1>Розмітка норм (txt-001)</h1>
<p>Код розмітника (A або B): <input id="who" maxlength="12"> &nbsp; <span id="prog"></span></p>
<h2>Інструкція</h2><div class="r">{e(rules)}</div>
<p>Відповіді зберігаються автоматично в цьому браузері. Не показуйте свої відповіді іншому розмітнику до завершення обох розміток.</p>
<button class="dl">Завантажити CSV</button>
{''.join(sections)}
<button class="dl">Завантажити CSV</button>
<script>{js}</script></html>"""

def main():
    out = R / "annotation_page.html"
    out.write_text(build_page(), encoding="utf-8")
    print("Готово:", out, f"({len(read_norms())} норм)")

if __name__ == "__main__":
    main()
