"""Тексты статей для txt-001 с портала открытых данных ВРУ (data.rada.gov.ua)."""
import csv, datetime, json, pathlib, re, time, urllib.request

BASE = 'https://data.rada.gov.ua/laws'
ACTS = {'CONSTITUTION': '254%D0%BA/96-%D0%B2%D1%80', 'BUDGET': '2456-17', 'TAX': '2755-17', 'LAND': '2768-14',
        'ZKU': '2768-14', 'URBAN': '3038-17', 'BLAGOUSTROY': '2807-15', 'CIVIL': '5403-17',
        'LOGU': '280/97-%D0%B2%D1%80', 'REGULATORY': '1160-15', 'TRANSPORT': '2344-14'}
ROOT = pathlib.Path('experiments/txt-001')
OUT = ROOT / 'source_texts'

def get(url):
    time.sleep(6)  # портал требует паузы между запросами
    req = urllib.request.Request(url, headers={'User-Agent': 'OpenData'})
    with urllib.request.urlopen(req, timeout=120) as r:
        raw, ctype = r.read(), r.headers.get('Content-Type', '')
    text = raw.decode('cp1251' if '1251' in ctype else 'utf-8-sig')
    if '<html' in text[:500].lower():
        raise RuntimeError('портал вернул страницу вместо текста: ' + url)
    return text.replace('\r', '')

def fetch(nreg):
    ed = str(json.loads(get(f'{BASE}/card/{nreg}.json'))['poddat'])
    name = nreg.replace('%D0%BA', 'k').replace('%D0%B2%D1%80', 'vr').replace('/', '_')
    f = OUT / f'{name}@{ed}.txt'
    if not f.exists():
        f.write_text(get(f'{BASE}/show/{nreg}/ed{ed}.txt'), encoding='utf-8')
    return f.read_text(encoding='utf-8'), ed

def article(text, num):
    m = re.search(rf'(?m)^[ \t]*Стаття {re.escape(num)}\.(?!\d).*$', text)
    if not m:
        return None
    end = re.compile(r'(?m)^[ \t]*(Стаття \d|Глава \d|Розділ [IVXЄ\d])').search(text, m.end())
    return text[m.start(): end.start() if end else len(text)].strip()

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader((ROOT / 'selected_norms.csv').open(encoding='utf-8-sig', newline='')))
    today, acts, seen, md = datetime.date.today().isoformat(), {}, {}, []
    for r in rows:
        key = r['source_id'].split('_')[0]
        nreg = ACTS[key]
        if nreg not in acts:
            print('Загружаю', key, flush=True)
            acts[nreg] = fetch(nreg)
        text, ed = acts[nreg]
        num = re.split(r'[,;.]', r['locator'])[0].strip()
        body = article(text, num)
        r['retrieved_on'], r['edition'] = today, f'{ed[6:8]}.{ed[4:6]}.{ed[:4]}'
        seen[(nreg, num)] = seen.get((nreg, num), 0) + 1
        md.append(f"## {r['card_id']} — стаття {r['locator']} (брати {seen[(nreg, num)]}-й підпункт)\n\n"
                  f"{r['title']}\n\nРедакція {r['edition']}\n\n{body or 'СТАТТЮ НЕ ЗНАЙДЕНО'}\n")
        print(r['card_id'], 'ст.', num, 'OK' if body else 'НЕ НАЙДЕНА')
    with (ROOT / 'selected_norms.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    (ROOT / 'candidates.md').write_text('\n'.join(md), encoding='utf-8')
    print('Готово: experiments/txt-001/candidates.md')

if __name__ == '__main__':
    main()
