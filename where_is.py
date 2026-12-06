from datetime import datetime

STALE_AFTER_MIN = 60
PING_FORMAT = "%Y-%m-%d %H:%M:%S"


def minutes_since(last_ping_at, now):
    """Whole minutes between the last ping and now, or None if there's no usable ping."""
    if not last_ping_at:
        return None
    try:
        seen = datetime.strptime(last_ping_at, PING_FORMAT)
    except (ValueError, TypeError):
        return None
    return int((now - seen).total_seconds() // 60)


def plural(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


def last_seen_words(last_ping_at, now):
    mins = minutes_since(last_ping_at, now)
    if mins is None:
        return "No signal yet"
    if mins < 0:
        return "Ping time is ahead of the clock - check the tracker"
    if mins < 1:
        return "Seen just now"
    if mins < STALE_AFTER_MIN:
        return f"Seen {mins} min ago"
    hours = mins // 60
    if hours < 24:
        return "No signal for " + plural(hours, "hour")
    return "No signal for " + plural(hours // 24, "day")


def signal_is_stale(last_ping_at, now):
    mins = minutes_since(last_ping_at, now)
    return mins is None or mins < 0 or mins >= STALE_AFTER_MIN