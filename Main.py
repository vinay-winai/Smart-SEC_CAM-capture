import serial
import time
from queue import Full, Queue
from threading import Thread
from cv2 import cv2
import RecordVideo
import Compress
import MakeVideo
import SendVideo
import pcacompress


SERIAL_PORT = "COM4"
BAUD_RATE = 115200
READ_TIMEOUT = 1
TRIGGER_COOLDOWN_SECONDS = 12
EVENT_QUEUE_SIZE = 3
COMPARE_MODE = True

event_queue = Queue(maxsize=EVENT_QUEUE_SIZE)


def process_motion_events():
    while True:
        _ = event_queue.get()
        try:
            frames = RecordVideo.record(capture_duration=10)
            if COMPARE_MODE:
                # Pipeline A: grayscale + frame-difference filtering
                gray_frames = [cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) for frame in frames]
                filtered_frames = Compress.compression1(gray_frames)
                video_a = MakeVideo.makeVideo(filtered_frames, name_prefix="output-compress")
                SendVideo.sendVideo(video_a, alert_label="compress")

                # Pipeline B: resize + PCA compression
                pca_frames = pcacompress.compression_from_frames(frames, resize_to=(600, 600))
                video_b = MakeVideo.makeVideo(pca_frames, name_prefix="output-pca")
                SendVideo.sendVideo(video_b, alert_label="pcacompress")
            else:
                filtered_frames = Compress.compression1(frames)
                video_name = MakeVideo.makeVideo(filtered_frames, name_prefix="output-compress")
                SendVideo.sendVideo(video_name, alert_label="compress")
        except Exception as exc:
            print(f"Processing error: {exc}")
        finally:
            event_queue.task_done()


def serial_listener():
    serialport = serial.Serial(SERIAL_PORT, baudrate=BAUD_RATE, timeout=READ_TIMEOUT)
    print(f"Listening on {SERIAL_PORT} @ {BAUD_RATE} baud")

    previous_motion = False
    last_trigger_time = 0.0

    while True:
        raw = serialport.readline()
        if not raw:
            continue

        data = raw.strip()
        is_motion = data == b"1"
        now = time.monotonic()

        if is_motion and not previous_motion and now - last_trigger_time >= TRIGGER_COOLDOWN_SECONDS:
            try:
                event_queue.put_nowait(now)
                last_trigger_time = now
                print("Motion event queued")
            except Full:
                print("Motion queue full; dropping event")

        previous_motion = is_motion


if __name__ == "__main__":
    worker = Thread(target=process_motion_events, daemon=True)
    worker.start()
    serial_listener()
