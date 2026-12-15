from golinks import report


def test_normal_rate():
    assert report({"FB1": 4}, {"FB1": 1}) == ["FB1: 4 clicks, 1 buyer, 25% of clicks bought"]

def test_bookings_without_clicks():
    assert report({}, {"WA1": 2}) == ["WA1: 2 buyers at the till"]

def test_more_bookings_than_clicks():
    assert report({"TT1": 1}, {"TT1": 3}) == [
        "TT1: 1 click, 3 buyers, more buyers than clicks - some came without the link"]

def test_every_code_sorted():
    assert report({"WA1": 1, "FB1": 2}, {}) == [
        "FB1: 2 clicks, 0 buyers, 0% of clicks bought",
        "WA1: 1 click, 0 buyers, 0% of clicks bought"]
    