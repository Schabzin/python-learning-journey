import csv
import sys
from datetime import timedelta
from pathlib import Path
import cv2

PARENT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PARENT))
from ultralytics import YOLO
from day103 import Sort
from day108b import BidirectionalCounterV3
from srt_index import srt_start_end

MIN_CONFIDENCE = 0.5
PERSON_CLASS_ID = 0


def point_for_counter(cx, feet_y, axis):
    if axis == "x":
        return (feet_y, cx)
    return (cx, feet_y)


def crossing_row(start, frame_no, fps, direction, object_id):
    when = start + timedelta(seconds=frame_no / fps)
    return (when.strftime("%Y-%m-%d %H:%M:%S"), direction.lower(), f"id {object_id}")


def measured_fps(frames, start, end):
    seconds = (end - start).total_seconds() + 1
    return frames / seconds


def run_clip(video, out_csv, axis="y", line_pos=460):
    srt = Path(video).with_suffix(".srt")
    start, end = srt_start_end(srt.read_text(errors="ignore"))
    model = YOLO(str(PARENT / "yolov8n.pt"))
    cap = cv2.VideoCapture(str(video))
    tracker = Sort(max_age=15, min_hits=3, iou_threshold=0.2)
    counter = BidirectionalCounterV3(line_y=line_pos, buffer_zone=15)
    crossings = []
    frame_no = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        result = model(frame, verbose=False)[0]
        detections = []
        for box in result.boxes:
            if int(box.cls[0]) != PERSON_CLASS_ID or float(box.conf[0]) < MIN_CONFIDENCE:
                continue
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            detections.append((x1, y1, x2, y2))
        tracked_objects = {}
        for object_id, box in tracker.update(detections):
            x1, y1, x2, y2 = box
            tracked_objects[object_id] = point_for_counter(int((x1 + x2) / 2), int(y2), axis)
        counter.update(tracked_objects)
        if counter.last_crossing_direction:
            crossings.append((frame_no, counter.last_crossing_direction,counter.last_crossing_id))
        frame_no = frame_no + 1
        if frame_no % 300 == 0:
            print(f"  ...{frame_no} frames done")
    cap.release()
    fps = measured_fps(frame_no, start, end)
    rows = [crossing_row(start, frame, fps, move, who) for frame, move, who in crossings]
    with open(out_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["camera_time", "move", "note"])
        writer.writerows(rows)
    return frame_no, fps, counter.in_count, counter.out_count, len(rows)

if __name__ == "__main__":
    axis = sys.argv[3] if len(sys.argv) > 3 else "y"
    line_pos = int(sys.argv[4]) if len(sys.argv) > 4 else 460
    frames, fps, ins, outs, events = run_clip(sys.argv[1], sys.argv[2], axis, line_pos)
    print(f"frames: {frames}, real fps: {fps:.2f}, IN: {ins}, OUT: {outs}, events written: {events}")