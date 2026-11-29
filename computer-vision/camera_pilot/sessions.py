from datetime import timedelta
from clips import list_clips, FOOTAGE

STOP_GAP = timedelta(minutes=5)

def group_sessions(clips):
    sessions = []
    current = [clips[0]]

    for previous, clip in zip(clips, clips[1:]):
        if clip["real"] - previous["real"] > STOP_GAP:
            sessions.append(current)
            current = [clip]
        else:
            current.append(clip)
    sessions.append(current)
    return sessions

if __name__ == "__main__":
    clips = [clip for clip in list_clips(FOOTAGE) if clip["mb"] >= 1]
    sessions = group_sessions(clips)
    print(len(sessions), "driving sessions")
    for number, session in enumerate(sessions, start=1):
        start = session[0]["real"] - timedelta(minutes=1)
        end = session[-1]["real"]
        print(f"{number:>2}. {start:%a %H:%M} - {end:%H:%M} ({len(session)} clips)")
    print()
    print("Clips around the 17:00 to 17:20:")
    for clip in clips:
        start = clip["real"] - timedelta(minutes=1)
        if start.hour == 17 and 0 <= start.minute <= 20:
            print(f"{clip['name']} starts {start:%H:%M}")