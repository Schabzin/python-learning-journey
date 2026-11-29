from datetime import datetime
from clips import OFFSET

CAMERA_FORMAT = "%Y/%m/%d %H:%M:%S"
SHEET_TOTAL = 15
SHEET_LEFT = "17:30"

EVENTS = [
    ("2026/01/17 20:58:52", +3, "front seat + 2 boarding (VID06473)"),
    ("2026/01/17 21:00:00", +1, "one boards, seconds not noted (VID06474)"),
    ("2026/01/17 21:03:42", +2, "two board with a child, child free (VID06476)"),
    ("2026/01/17 21:03:42", -1, "lady gets off (VID06476)"),
    ("2026/01/17 21:03:42", +1, "one boards (VID06476)"),
    ("2026/01/17 21:04:49", +3, "three board (VID06477)"),
    ("2026/01/17 21:06:06", +2, "one new + lady back (VID06478)"),
    ("2026/01/17 21:07:18", +1, "one boards (VID06479)"),
    ("2026/01/17 21:07:47", +1, "one boards (VID06479)"),
    ("2026/01/17 21:07:54", +1, "one boards (VID06479)"),
]
DOOR_CLOSED = "2026/01/17 21:08:03"


def real_time(camera_text):
    camera = datetime.strptime(camera_text, CAMERA_FORMAT)
    return camera + OFFSET


def running_count(events):
    on_board = 0
    timeline = []
    for camera_text, change, note in events:
        on_board += change
        if on_board < 0:
            raise ValueError(f"Count below 0 at {camera_text}: {note}")
        timeline.append((real_time(camera_text), on_board, note))
    return timeline


if __name__ == "__main__":
    timeline = running_count(EVENTS)
    for when, on_board, note in timeline:
        print(f"{when:%H:%M:%S}  {on_board:>2} on board  {note}")

    left = real_time(DOOR_CLOSED)
    hour, minute = SHEET_LEFT.split(":")
    sheet_left = left.replace(hour=int(hour), minute=int(minute), second=0)
    seen = timeline[-1][1]

    print()
    print(f"Door closed {left:%H:%M:%S}, sheet says {SHEET_LEFT}, gap {sheet_left - left}")
    print(f"Seen {seen}, sheet {SHEET_TOTAL}, missing {SHEET_TOTAL - seen}")