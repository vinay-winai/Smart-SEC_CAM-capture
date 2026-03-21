from cv2 import cv2
import numpy as np


def _to_gray(frame):
    if frame is None:
        return None
    if len(frame.shape) == 2:
        return frame
    return cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)


def compression1(frames, mse_threshold=600):
    if not frames:
        return []

    selected = [frames[0]]
    anchor_gray = _to_gray(frames[0])

    for frame in frames[1:]:
        gray = _to_gray(frame)
        if mse(anchor_gray, gray) >= mse_threshold:
            selected.append(frame)
            anchor_gray = gray

    return selected

def mse(imageA, imageB):
    err = np.sum((imageA.astype("float") - imageB.astype("float")) ** 2)
    err /= float(imageA.shape[0] * imageA.shape[1])
    return err


def deleteFrames():
    return None

