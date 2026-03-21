from cv2 import cv2
import time


def record(capture_duration=10, camera_index=0):
    start_time = time.time()
    frames = []
    vid = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
    if not vid.isOpened():
        print("Unable to read camera feed")
        return frames

    while time.time() - start_time < capture_duration:
        ok, frame = vid.read()
        if not ok or frame is None:
            continue
        frames.append(frame)

    vid.release()
    cv2.destroyAllWindows()
    return frames

