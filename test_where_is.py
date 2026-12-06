from datetime import datetime
from where_is import last_seen_words, signal_is_stale

NOW = datetime(2026, 12, 6, 11, 0, 0)

def test_never_pinged():
    assert last_seen_words(None, NOW) == "No signal yet"

def test_fresh():
    assert last_seen_words("2026-12-06 10:15:00", NOW) == "Seen 45 min ago"

def test_exactly_one_hour_is_stale():
    assert last_seen_words("2026-12-06 10:00:00", NOW) == "No signal for 1 hour"

def test_hours_plural():
    assert last_seen_words("2026-12-06 07:50:00", NOW) == "No signal for 3 hours"

def test_demo_001_real_value():
    assert last_seen_words("2026-11-24 10:25:10", NOW) == "No signal for 12 days"

def test_garbage_does_not_crash():
    assert last_seen_words("yesterday", NOW) == "No signal yet"

def test_future_ping_is_flagged():
    assert last_seen_words("2026-12-06 12:00:00", NOW) == "Ping time is ahead of the clock - check the tracker"

def test_stale_flag_fresh_ping():
    assert signal_is_stale("2026-12-06 10:15:00", NOW) is False

def test_stale_flag_exactly_one_hour():
    assert signal_is_stale("2026-12-06 10:00:00", NOW) is True

def test_stale_flag_never_pinged():
    assert signal_is_stale(None, NOW) is True

