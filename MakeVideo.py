from datetime import datetime
from cv2 import cv2
from paths import VIDEOS_DIR


def makeVideo(frames, fps=24, output_size=(640, 480), name_prefix="output"):
    if not frames:
        return None

    now = datetime.now()
    sstring = f"{name_prefix}-" + now.strftime("%H_%M_%S")
    output_path = VIDEOS_DIR / f"{sstring}.avi"
    out = cv2.VideoWriter(str(output_path), cv2.VideoWriter_fourcc(*"DIVX"), fps, output_size)

    for frame in frames:
        resized = cv2.resize(frame, output_size)
        if len(resized.shape) == 2:
            resized = cv2.cvtColor(resized, cv2.COLOR_GRAY2BGR)
        out.write(resized)
    out.release()

    return output_path.name
