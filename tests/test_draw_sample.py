import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from draw_sample import eligible_cards, draw
from card_sources import source_ids

def test_source_ids_three_schemas():
    assert source_ids({"source": {"act_id": "A"}}) == ["A"]
    assert source_ids({"source": "B", "article": "1"}) == ["B"]
    assert source_ids({"sources": [{"source_id": "C"}, {"source_id": "D"}]}) == ["C", "D"]

def test_only_act_and_existing_sources():
    cards = {"N01": {"source": "S1", "article": "5"}, "N02": {"source": "S2", "article": "5"}, "N03": {"source": "MISSING", "article": "5"}, "N60": {"source": "S1", "article": "5"}}
    sources = {"S1": {}, "S2": {}}
    cls = {"S1": {"confirmed_type": "act", "suggested_type": "act"}, "S2": {"confirmed_type": "guidance", "suggested_type": "act"}}
    assert eligible_cards(cards, sources, cls, use_confirmed=True) == ["N01"]
    assert eligible_cards(cards, sources, cls, use_confirmed=False) == ["N01", "N02"]

def test_draw_is_reproducible_and_sorted():
    el = [f"N{i:02d}" for i in range(1, 40)]
    assert draw(el) == draw(el) == sorted(draw(el)) and len(draw(el)) == 20


def test_locator_required():
    from card_sources import has_specific_locator
    assert has_specific_locator({"source": "A", "article": "60"})
    assert not has_specific_locator({"source": "A", "article": "General"})
    assert not has_specific_locator({"source": "A"})
    assert has_specific_locator({"sources": [{"source_id": "A", "locator": "ст. 46"}]})
    cards = {"N01": {"source": "S1", "article": "General"}}
    assert eligible_cards(cards, {"S1": {}}, {"S1": {"confirmed_type": "act", "suggested_type": "act"}}, use_confirmed=True) == []


def test_is_official_url():
    from draw_sample import is_official, text_url, OFFICIAL_OVERRIDES
    assert is_official("https://zakon.rada.gov.ua/laws/show/2456-17")
    assert not is_official("https://ips.ligazakon.net/document/T012542")
    assert not is_official("https://i.factor.ua/ukr/law-24/")
    assert not is_official("")
    assert all(is_official(u) for u in OFFICIAL_OVERRIDES.values())
    assert text_url("BUDGET_CODE_UA", {"BUDGET_CODE_UA": {"url": "https://x"}}) == OFFICIAL_OVERRIDES["BUDGET_CODE_UA"]
