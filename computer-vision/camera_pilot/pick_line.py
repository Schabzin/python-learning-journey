import sys
import cv2

WINDOW = "pick the door line"


def grab_frame(video, frame_no):
    cap = cv2.VideoCapture(str(video))
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_no)
    ok, frame = cap.read()
    cap.release()
    if not ok:
        return None
    return frame


def on_click(event, x, y, flags, frame):
    if event == cv2.EVENT_LBUTTONDOWN:
        print(f"clicked x={x}, y={y}")
        shown = frame.copy()
        cv2.line(shown, (x, 0), (x, shown.shape[0]), (255, 0, 0), 2)
        cv2.imshow(WINDOW, shown)


if __name__ == "__main__":
    frame = grab_frame(sys.argv[1], int(sys.argv[2]))
    if frame is None:
        print("could not read that frame")
        sys.exit(1)
    cv2.imshow(WINDOW, frame)
    cv2.setMouseCallback(WINDOW, on_click, frame)
    print("Click where every passenger must cross. Press any key to close.")
    cv2.waitKey(0)
    cv2.destroyAllWindows()