import sys, pathlib, csv
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from na_txt import report

def write(p, rows):
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["norm_id", "annotator", "field", "value"]); w.writerows(rows)

def test_basic(tmp_path):
    f = tmp_path / "a.csv"
    write(f, [
      ["N1","A","Agent","Голова громади"],["N1","A","Action","підписати"],["N1","A","Modality","OBL"],
      ["N1","B","Agent","голова громади."],["N1","B","Action","підписує"],["N1","B","Modality","obl"],["N1","B","OOV","мета"],
      ["N1","SYSTEM","Action","підписати"],["N1","SYSTEM","Modality","OBL"]])
    r = report([str(f)])
    assert abs(r["NA"]["hh"][0] - 2/4) < 1e-9          # Agent и Modality совпали, Action разный: ∩=2, ∪=4
    assert r["byfield"]["hh"]["Modality"][0] == 1.0
    assert r["byfield"]["hs"]["Action"][0] == 0.5      # A vs SYSTEM = 1; B vs SYSTEM = 0 → среднее 0.5
    assert abs(r["OOV"] - 1/9) < 1e-9

def test_synonyms(tmp_path):
    f = tmp_path / "a.csv"; s = tmp_path / "s.csv"
    write(f, [["N1","A","Action","підписати"],["N1","B","Action","підписує"]])
    s.write_text("variant,canonical\nпідписує,підписати\n", encoding="utf-8")
    assert report([str(f)], str(s))["NA"]["hh"][0] == 1.0

def test_unknown_field_and_modality(tmp_path):
    f = tmp_path / "a.csv"
    write(f, [["N1","A","Foo","x"],["N1","A","Modality","MUST"]])
    assert len(report([str(f)])["problems"]) == 2

def test_dash_means_empty_and_bom(tmp_path):
    f = tmp_path / "a.csv"
    f.write_bytes("\ufeffnorm_id,annotator,field,value\nN1,A,Exception,—\nN1,B,Exception,—\nN1,A,Agent,рада\nN1,B,Agent,рада\n".encode("utf-8"))
    r = report([str(f)])
    assert r["NA"]["hh"][0] == 1.0 and "Exception" not in r["byfield"]["hh"]
