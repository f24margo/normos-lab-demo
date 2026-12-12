"""Базовая линия txt-001: Gemini. Запускать только после тега предрегистрации."""
import datetime, json, pathlib, re, subprocess, time, urllib.request

MODEL = 'gemini-3.8-flash'
R = pathlib.Path('experiments/txt-001')
FIELDS = ['Agent', 'Action', 'Object', 'State1', 'State2', 'Context', 'Condition', 'Exception', 'Modality', 'Time', 'Consequence', 'OOV']

def prompt(norm):
    form = (R/'annotation_form.md').read_text(encoding='utf-8')
    rules = form[form.index('Заповнюйте'):form.index('| Поле |')].strip()
    return ('Розкладіть норму по полях. ' + rules + '\nДайте відповідь одним об’єктом JSON з ключами: ' + ', '.join(FIELDS)
            + '. Усі значення — рядки.\n\nНорма:\n' + norm)

def norms():
    for b in (R/'norm_texts.md').read_text(encoding='utf-8').split('## ')[1:]:
        parts = b.strip().split('\n\n')
        yield parts[0].strip(), '\n'.join(parts[2:])

def main():
    if not subprocess.run(['git', 'tag', '-l', 'prereg-txt-001*'], capture_output=True, text=True).stdout.strip():
        raise SystemExit('Нет тега предрегистрации: базовую линию запускать рано.')
    env = pathlib.Path.home()/'normos-host'/'.env'
    key = next(l.split('=', 1)[1].strip().strip('"\'') for l in env.read_text().splitlines() if l.startswith('GEMINI_API_KEY='))
    out = R/'results'/'baseline.jsonl'
    out.parent.mkdir(exist_ok=True)
    if out.exists():
        raise SystemExit('results/baseline.jsonl уже есть: прогон один.')
    rows = []
    for cid, norm in norms():
        body = {'contents': [{'parts': [{'text': prompt(norm)}]}], 'generationConfig': {'responseMimeType': 'application/json'}}
        req = urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent',
            data=json.dumps(body).encode(), headers={'x-goog-api-key': key, 'Content-Type': 'application/json'})
        d = json.load(urllib.request.urlopen(req, timeout=300))
        text = ''.join(p.get('text', '') for p in d['candidates'][0]['content']['parts'])
        rows.append({'card_id': cid, 'model': MODEL, 'model_version': d.get('modelVersion'),
                     'date': datetime.datetime.now().isoformat(timespec='seconds'), 'prompt': prompt(norm), 'response': text})
        print(cid, 'OK', flush=True)
        time.sleep(5)
    out.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')

if __name__ == '__main__':
    main()
