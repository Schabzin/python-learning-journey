import sys
from datetime import datetime, timedelta
from srt_index import build_index
from lens_a import build_index_a

BEFORE = timedelta(minutes=10)
AFTER = timedelta(minutes=5)

SHEET = [
    ("2026-12-08", "05:32", "06:02", 14),
    ("2026-12-08", "06:08", "06:28", 3),
    ("2026-12-08", "06:33", "07:03", 9),
    ("2026-12-08", "08:10", "09:00", 14),
    ("2026-12-10", "05:33", "06:01", 10),
    ("2026-12-10", "06:07", None, 3),
    ("2026-12-10", "06:36", None, 11),
    ("2026-12-10", "07:15", None, 1),
    ("2026-12-10", "07:42", None, 18),
    ("2026-12-10", "08:22", None, 15),
]

def parse_trip(day, clock):
    return datetime.strptime(f"{day} {clock}", "%Y-%m-%d %H:%M")


def clips_overlapping(rows, start, end):
    return [r for r in rows if r["start"] <= end and r["end"] >= start]


def match(rows, sheet):
    results = []
    for day, left, arrived, paying in sheet:
        start = parse_trip(day, left) - BEFORE
        if arrived is None:
            end = parse_trip(day, left) + AFTER
        else:
            end = parse_trip(day, arrived)    
        hits = clips_overlapping(rows, start, end)
        results.append((start, end, paying, hits))
    return results
       


if __name__ == "__main__":
    rows = []
    for folder in sys.argv[1:]:
        rows = rows + build_index(folder) + build_index_a(folder)
    for start, end, paying, hits in match(rows, SHEET):
        by_lens = {}
        first = {}
        for h in hits:
            lens = h["lens"]
            by_lens[lens] = by_lens.get(lens, 0) + 1
            if lens not in first:
                first[lens] = h["clip"]
        if by_lens:
            found = ", ".join(f"{lens} {n} clips from {first[lens]}" for lens, n in sorted(by_lens.items()))
        else:
            found = "NO FOOTAGE"
        print(start.strftime("%a %d %b %H:%M"), "->", end.strftime("%H:%M"),
              f"paying {paying}:", found)

        