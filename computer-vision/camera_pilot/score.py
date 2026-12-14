import sys
from datetime import timedelta
from pathlib import Path
from ground_count import load_events
from srt_index import srt_start_end

TOLERANCE = timedelta(seconds=4)


def match_events(truth, counted, tolerance=TOLERANCE):
    used = set()
    caught = []
    missed = []
    for t in truth:
        best = None
        for i, c in enumerate(counted):
            if i in used or c["move"] != t["move"]:
                continue
            gap = abs(c["when"] - t["when"])
            if gap <= tolerance and (best is None or gap < best[1]):
                best = (i, gap)
        if best is None:
            missed.append(t)
        else:
            used.add(best[0])
            caught.append((t, counted[best[0]]))
    extra = [c for i, c in enumerate(counted) if i not in used]
    return caught, missed, extra


def in_window(events, start, end):
    return [e for e in events if start <= e["when"] <= end]


def report(caught, missed, extra):
    total = len(caught) + len(missed)
    if total == 0:
        lines = ["No real door moves in this clip."]
    else:
        lines = [f"Caught {len(caught)} of {total} door moves ({round(len(caught) * 100 / total)}%)."]
    for t in missed:
        lines.append(f"Missed: {t['move']} at {t['when']:%H:%M:%S}")
    for c in extra:
        lines.append(f"Extra: {c['move']} at {c['when']:%H:%M:%S} (counted, but nobody did that)")
    return lines


if __name__ == "__main__":
    truth_csv, counter_csv, video = sys.argv[1:4]
    start, end = srt_start_end(Path(video).with_suffix(".srt").read_text(errors="ignore"))
    truth = in_window(load_events(truth_csv), start, end)
    counted = load_events(counter_csv)
    for line in report(*match_events(truth, counted)):
        print(line)