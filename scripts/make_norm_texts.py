import csv, pathlib, re
R = pathlib.Path('experiments/txt-001')
F = {'con':'254k_96-vr@20200101','bud':'2456-17@20260101','tax':'2755-17@20261128','land':'2768-14@20261016','urb':'3038-17@20261022',
     'blag':'2807-15@20250830','civ':'5403-17@20260908','logu':'280_97-vr@20261027','reg':'1160-15@20251031','tr':'2344-14@20260419'}
A, P1, W = r'а\) ', r'1\) ', 'До відання'
# карточка: акт, статья, начала абзацев по порядку (вводные + выбранный подпункт)
S = {'N06':('con','140',['Сільські, селищні, міські ради можуть']),
 'N12':('bud','64',[r'1\. До доходів',P1]), 'N16':('tax','266',[r'266\.4\.2\.']),
 'N19':('tax','293',[r'293\.2\.',P1,r'2\) ']), 'N20':('land','124',[r'1\. Передача']),
 'N22':('urb','16',[r'2\. Містобудівна']), 'N27':('blag','34',['Орган місцевого самоврядування забезпечує']),
 'N31':('civ','19',[r'2\. До повноважень органів',P1]), 'N46':('civ','19',[r'2\. До повноважень органів',r'2\) ']),
 'N32':('logu','38',[W,A,P1]), 'N35':('logu','32',[W,A,P1]), 'N43':('logu','31',[W,A,P1]),
 'N44':('logu','34',[W,A,P1]), 'N45':('logu','34',[W,A,r'2\) ']), 'N49':('logu','27',[W,A,P1]), 'N51':('logu','28',[W,A,P1]),
 'N33':('reg','7',['Регуляторні органи затверджують']), 'N37':('tr','6',['Органи місцевого самоврядування формують']),
 'N40':('land','12',['До повноважень сільських',A])}

def extract(card):
    act, num, starts = S[card]
    t = (R/'source_texts'/f'{F[act]}.txt').read_text(encoding='utf-8')
    t = re.sub(r'\{[^{}]*\}', '', t)
    m = re.search(rf'(?m)^[ \t]*Стаття {num}\.(?!\d)', t)
    e = re.compile(r'(?m)^[ \t]*Стаття \d').search(t, m.end())
    lines = [l.strip() for l in t[m.start(): e.start() if e else len(t)].split('\n') if l.strip()]
    out, i = [lines[0]], 0
    for s in starts:
        while not re.match(r'(?:\d+\. )?' + s if s == W else s, lines[i]):
            i += 1
        out.append(lines[i]); i += 1
    return num, '\n\n'.join(out)

rows = list(csv.DictReader((R/'selected_norms.csv').open(encoding='utf-8-sig', newline='')))
rows = [r for r in rows if r['card_id'] != 'N39']
md = []
for r in rows:
    num, text = extract(r['card_id'])
    md.append(f"## {r['card_id']}\n\nРедакція {r['edition']}, отримано {r['retrieved_on']}. {r['text_url']}\n\n{text}\n")
(R/'norm_texts.md').write_text('\n'.join(md), encoding='utf-8')
with (R/'selected_norms.csv').open('w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
p = R/'sample_rule.md'; t = p.read_text(encoding='utf-8')
if 'Отклонения' not in t:
    p.write_text(t.rstrip() + '\n\n## Отклонения (записано до разметки и до тега)\n\n'
      '- N39 исключена: статья 189 Земельного кодекса исключена законом № 1423-IX от 28.04.2021. Замены нет, в выборке 19 норм.\n'
      '- N16: в статье 265 нет органа-субъекта, взята следующая статья карточки, п. 266.4.2.\n'
      '- N12: в статье 64 нет органа-субъекта, взяты вводная фраза части 1 и её первый пункт.\n'
      '- Тексты норм: `norm_texts.md`. Примечания о редакциях в фигурных скобках удалены.\n'
      '- `draw_sample.py --final` после этого не запускать: он вернёт N39 и очистит даты редакций.\n', encoding='utf-8')
print('Норм:', len(rows))
