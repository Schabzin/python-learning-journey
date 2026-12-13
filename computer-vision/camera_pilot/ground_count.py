import csv
import sys
from datetime import datetime


def load_events(path):
    events = []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            when = datetime.strptime(row["camera_time"], "%Y-%m-%d %H:%M:%S")
            events.append({"when": when, "move": row["move"].strip().lower(),
                           "note": row["note"].strip()})
    events.sort(key=lambda e: e["when"])
    return events


def summarise(events, start_on):
    on = start_on
    peak = on
    ins = 0
    outs = 0
    problems = []
    for e in events:
        if e["move"] == "in":
            ins = ins + 1
            on = on + 1
        elif e["move"] == "out":
            outs = outs + 1
            on = on - 1
        else:
            problems.append(f"{e['when']:%H:%M:%S} unknown move '{e['move']}'")
            continue
        if on < 0:
            problems.append(f"{e['when']:%H:%M:%S} more out than in - check the count")
        if on > peak:
            peak = on
    return {"in": ins, "out": outs, "peak": peak, "left_on": on, "problems": problems}


if __name__ == "__main__":
    path, start_on, paying = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    s = summarise(load_events(path), start_on)
    print(f"got in: {s['in']}, got out: {s['out']}, most on board: {s['peak']}, on board at end: {s['left_on']}")
    print(f"sheet says paying: {paying}")
    for p in s["problems"]:
        print("CHECK:", p)