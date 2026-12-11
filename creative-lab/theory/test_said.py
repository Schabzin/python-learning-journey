from datetime import date
from said import clean_id, id_problem, swaps_caught

TODAY = date(2026, 12, 11)


def test_clean_keeps_digits_only():
    assert clean_id("800101 5004 088") == "8001015004088"

def test_valid_fictional_id_passes():
    assert id_problem("8001015004088", TODAY) is None

def test_one_typo_is_caught():
    assert id_problem("8001015004087", TODAY) == "check digits is wrong - probably a typing mistake"

def test_gates_run_in_order():
    assert id_problem("8013015004088", TODAY) == "first 6 digits are not a real date of birth"
    assert id_problem("80010150040", TODAY) == "must be 13 digits, got 11"

def test_luhn_cannot_see_a_0_9_swaps():
    caught, total = swaps_caught("9002095001084")
    assert caught < total