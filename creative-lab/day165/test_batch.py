from batch import print_check

def test_unknown_code_is_flagged(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    problems = print_check(["P5", "XX9"], {"P5": "x"})
    assert problems == ["XX9: not in the allowed list - every scan would fail"]

def test_all_good_means_empty_list(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert print_check(["P5", "R1"], {"P5": "x", "R1": "y"}) == []