"""Пробна розмітка на нормі поза вибіркою (ст. 30 Закону про МСВ)."""
import html, json, pathlib, re, sys, urllib.request
sys.path.insert(0, 'scripts')
import run_baseline as b

t = (b.R/'source_texts'/'280_97-vr@20261027.txt').read_text(encoding='utf-8')
t = re.sub(r'\{[^{}]*\}', '', t)
ls = [l.strip() for l in t[re.search(r'(?m)^\s*Стаття 30\.', t).start():].split('\n') if l.strip()]
pick, i = [ls[0]], 1
for s in ('До відання', r'а\) ', r'1\) '):
    while not re.match(r'(?:\d+\. )?' + s, ls[i]):
        i += 1
    pick.append(ls[i]); i += 1
norm = '\n'.join(pick)

env = pathlib.Path.home()/'normos-host'/'.env'
key = next(l.split('=', 1)[1].strip().strip('"\'') for l in env.read_text().splitlines() if l.startswith('GEMINI_API_KEY='))
body = {'contents': [{'parts': [{'text': b.prompt(norm)}]}], 'generationConfig': {'responseMimeType': 'application/json'}}
req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{b.MODEL}:generateContent',
    data=json.dumps(body).encode(), headers={'x-goog-api-key': key, 'Content-Type': 'application/json'})
d = json.load(urllib.request.urlopen(req, timeout=300))
ans = json.loads(''.join(p.get('text', '') for p in d['candidates'][0]['content']['parts']))
if isinstance(ans, list):
    ans = ans[0]

e = html.escape
form = (b.R/'annotation_form.md').read_text(encoding='utf-8')
rules = form[form.index('Заповнюйте'):form.index('Поля:')]
rows = ''.join(f'<h3>{n} <span>({e(d_)})</span></h3><textarea></textarea><p class="m">Модель: {e(str(ans.get(n, "—")))}</p>'
               for n, d_ in re.findall(r'(?m)^- (\w+) \((.*)\)$', form))
page = f"""<!doctype html><meta charset="utf-8"><title>Проба txt-001</title>
<style>body{{font:24px/1.5 -apple-system,sans-serif;max-width:900px;margin:30px auto;padding:0 20px;background:#fff;color:#000}}
.n,.r{{white-space:pre-wrap;border:3px solid #000;padding:16px}}h3 span{{font-weight:400}}
textarea{{width:100%;height:80px;font-size:24px;border:2px solid #000}}
.m{{display:none;background:#ffef9e;padding:10px}}button{{font-size:26px;padding:14px 24px;margin:20px 0}}</style>
<h1>Проба: норма поза вибіркою</h1><div class="n">{e(norm)}</div><h2>Інструкція</h2><div class="r">{e(rules)}</div>{rows}
<button onclick="document.querySelectorAll('.m').forEach(x=>x.style.display='block')">Показати відповіді моделі</button>"""
out = pathlib.Path.home()/'Desktop'/'txt001_proba.html'
out.write_text(page, encoding='utf-8')
print('Готово:', out)
