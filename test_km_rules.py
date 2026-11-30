from km_rules import km_problem, MAX_JUMP_KM

def test_normal_reading_passes():
    assert km_problem(98_700, "99,100") is None

def test_same_reading_passes():
    assert km_problem(98_700, "98700") is None

def test_backwards_refused():
    assert "backwards" in km_problem(98_700, "97000")

def test_live_bug_refused():
    assert "too high" in km_problem(98_700, "1590000")

def test_big_jump_refused():
    assert "more than the last reading" in km_problem(98_700, "110000")

def test_exact_limit_passes():
    assert km_problem(98_700, str(98_700 + MAX_JUMP_KM)) is None

def test_not_a_number_refused():
    for bad in ["", "abc", "-5", "98.5"]:
        assert "whole number" in km_problem(98_700, bad)