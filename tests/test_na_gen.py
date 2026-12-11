import sys, pathlib, pytest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from na_gen import na_gen, na_hh

def test_example_from_chapter_21():
    spec = ["a", "b", "c", "d", "e", "f"]
    assert na_gen(spec, ["a", "b", "c", "d"], ["x"]) == pytest.approx(4 / 7)

def test_perfect_and_empty():
    assert na_gen(["a"], ["a"], []) == 1.0
    assert na_gen(["a"], [], []) == 0.0

def test_confirmed_outside_spec_rejected():
    with pytest.raises(ValueError):
        na_gen(["a"], ["z"], [])

def test_na_hh():
    A = {"confirmed": ["a", "b"], "extra": []}; B = {"confirmed": ["a"], "extra": ["x"]}
    assert na_hh(A, B) == pytest.approx(1 / 3)
