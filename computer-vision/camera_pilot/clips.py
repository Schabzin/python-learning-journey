from datetime import datetime, timedelta
import sys
from pathlib import Path

FOOTAGE = Path(r"C:\Users\Sechaba\Desktop\camera-pilot\raw-24-25-nov\DCIMB")
OFFSET = timedelta(days=311, hours=20, minutes=7, seconds=6)

def camera_time(path):
    return datetime.fromtimestamp(path.stat().st_mtime)


def list_clips(folder, offset=OFFSET):
    clips = []
    for path in folder.glob("*.AVI"):
        camera = camera_time(path)
        clips.append({
            "name": path.name,
            "camera": camera,
            "real": camera + offset,
            "mb": path.stat().st_size / 1_000_000,
        })
    clips.sort(key=lambda clip: clip["real"])
    return clips

if __name__ == "__main__":
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else FOOTAGE)
    offset = timedelta(seconds=int(sys.argv[2])) if len(sys.argv) > 2 else OFFSET
    clips = list_clips(folder, offset)
    if not clips:
        print("No clips found in", FOOTAGE, "- check the FOOTAGE path.")
        raise SystemExit(1)
    
    print(len(clips), "clips")
    for clip in clips[:5]:
        print(clip["name"], clip["camera"].strftime("%d %b %H:%M"), "->",
              clip["real"].strftime("%a %d %b %H:%M"), f'{clip["mb"]:.1f} MB')
    print("first:", clips[0]["real"].strftime("%a %d %b %H:%M"))
    print("last: ", clips[-1]["real"].strftime("%a %d %b %H:%M"))
    broken = [clip["name"] for clip in clips if clip["mb"] < 1]
    print("broken (under 1 MB):", broken)