import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from draw_sample import eligible_cards, draw
from card_sources import source_ids

def test_source_ids_three_schemas():
    assert source_ids({"source": {"act_id": "A"}}) == ["A"]
    assert source_ids({"source": "B", "article": "1"}) == ["B"]
    assert source_ids({"sources": [{"source_id": "C"}, {"source_id": "D"}]}) == ["C", "D"]

def test_only_act_and_existing_sources():
    cards = {"N01": {"source": "S1"}, "N02": {"source": "S2"}, "N03": {"source": "MISSING"}, "N60": {"source": "S1"}}
    sources = {"S1": {}, "S2": {}}
    cls = {"S1": {"confirmed_type": "act", "suggested_type": "act"}, "S2": {"confirmed_type": "guidance", "suggested_type": "act"}}
    assert eligible_cards(cards, sources, cls, use_confirmed=True) == ["N01"]
    assert eligible_cards(cards, sources, cls, use_confirmed=False) == ["N01", "N02"]

def test_draw_is_reproducible_and_sorted():
    el = [f"N{i:02d}" for i in range(1, 40)]
    assert draw(el) == draw(el) == sorted(draw(el)) and len(draw(el)) == 20
