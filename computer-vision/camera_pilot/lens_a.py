import sys
from datetime import datetime, timedelta
from pathlib import Path
import cv2


def clip_seconds(path):
    cap = cv2.VideoCapture(str(path))
    frames = cap.get(cv2.CAP_PROP_FRAME_COUNT)
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    if fps <= 0 or frames <= 0:
        return None
    return frames / fps


def build_index_a(folder):
    rows = []
    for avi in Path(folder).rglob("*.AVI"):
        if avi.parent.name != "DCIMA":
            continue
        secs = clip_seconds(avi)
        if secs is None:
            continue
        end = datetime.fromtimestamp(avi.stat().st_mtime)
        start = end - timedelta(seconds=secs)
        rows.append({"lens": "DCIMA", "clip": avi.stem, "start": start, "end": end})
    rows.sort(key=lambda r: r["start"])
    return rows


if __name__ == "__main__":
    rows = build_index_a(sys.argv[1])
    print("lens A clips:", len(rows))
    if rows:
        print("first:", rows[0]["clip"], rows[0]["start"], "->", rows[0]["end"])
        print("last: ", rows[-1]["clip"], rows[-1]["start"], "->", rows[-1]["end"])