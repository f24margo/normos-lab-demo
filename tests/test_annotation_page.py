import json, pathlib, re, shutil, subprocess, sys
import pytest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import make_annotation_page as m
from na_txt import report

def test_page_has_all_norms_and_no_system_output():
    page = m.build_page()
    ids = [c for c, _ in m.read_norms()]
    assert len(ids) >= 1 and all(f'<h2>Норма {c}</h2>' in page for c in ids)
    for banned in ("SYSTEM", "BASELINE", "Gemini", "Модель:", "analyze_document_pipeline"):
        assert banned not in page      # слепая разметка: никаких ответов системы/модели

def test_every_field_has_textarea():
    page = m.build_page(); norms = m.read_norms(); _, fields = m.read_form()
    assert page.count("<textarea") == len(norms) * len(fields)

@pytest.mark.skipif(shutil.which("node") is None, reason="нужен node")
def test_csv_export_roundtrip_with_scorer(tmp_path):
    js = re.search(r"<script>(.*)</script>", m.build_page(), re.S).group(1)
    ids = [c for c, _ in m.read_norms()][:2]
    prog = js + """
const data = {'%s': {Agent: 'Голова громади', Action: 'підписати', Modality: 'OBL', Time: '—', Object: 'рішення, "в строк"'},
              '%s': {Agent: 'Рада', Modality: 'POW'}};
process.stdout.write(buildCsv('A', (n, f) => (data[n] || {})[f] || ''));
""" % (ids[0], ids[1])
    out = subprocess.run(["node", "-e", prog], capture_output=True, text=True, check=True).stdout
    f = tmp_path / "annotations_A.csv"; f.write_text(out, encoding="utf-8")
    assert "Time" not in out                                      # «—» не попадает в данные
    assert 'рішення, ""в строк""' in out                          # кавычки и запятые экранируются
    g = tmp_path / "annotations_B.csv"; g.write_text(out.replace(",\"A\",", ",\"B\","), encoding="utf-8")
    assert report([str(f), str(g)])["NA"]["hh"][0] == 1.0         # CSV читается подсчётом метрик
