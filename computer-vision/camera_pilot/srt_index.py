import sys
from pathlib import Path
from datetime import datetime

SRT_FORMAT = "%d/%m/%Y %H:%M:%S"


def srt_start_end(text):
    """Return (first, last) camera time in one .srt text, or None if it has no times."""
    times = []
    for line in text.splitlines():
        try:
            times.append(datetime.strptime(line.strip(), SRT_FORMAT))
        except ValueError:
            continue
    if not times:
        return None
    return times[0], times[-1]


def build_index(folder):
    """One row per clip: lens folder, clip name, start, end. Sorted by start."""
    rows = []
    for srt in Path(folder).rglob("*.srt"):
        result = srt_start_end(srt.read_text(errors="ignore"))
        if result is None:
            continue
        start, end = result
        rows.append({"lens": srt.parent.name, "clip": srt.stem, "start": start, "end": end})
    rows.sort(key=lambda r: r["start"])
    return rows


def clips_covering(rows, when):
    """All clips (any lens) whose time window includes 'when'."""
    return [r for r in rows if r["start"] <= when <= r["end"]]


if __name__ == "__main__":
    rows = build_index(sys.argv[1])
    print("clips:", len(rows))
    for lens in sorted({r["lens"] for r in rows}):
        mine = [r for r in rows if r["lens"] == lens]
        print(lens, len(mine), mine[0]["start"], "->", mine[-1]["end"])
    probe = datetime(2026, 12, 6, 6, 30, 0)
    for r in clips_covering(rows, probe):
        print("covers 06:30:", r["lens"], r["clip"], r["start"].time(), "->", r["end"].time())