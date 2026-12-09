from golinks import report


def test_normal_rate():
    assert report({"FB1": 4}, {"FB1": 1}) == ["FB1: 4 clicks, 1 booking, 25% of clicks booked"]

def test_bookings_without_clicks():
    assert report({}, {"WA1": 2}) == ["WA1: 0 clicks, 2 bookings, no clicks recorded"]

def test_more_bookings_than_clicks():
    assert report({"TT1": 1}, {"TT1": 3}) == [
        "TT1: 1 click, 3 bookings, more bookings than clicks - some came without the link"]

def test_every_code_sorted():
    assert report({"WA1": 1, "FB1": 2}, {}) == [
        "FB1: 2 clicks, 0 bookings, 0% of clicks booked",
        "WA1: 1 click, 0 bookings, 0% of clicks booked"]
    