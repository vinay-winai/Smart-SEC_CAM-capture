import os
from pathlib import Path


_DEFAULT_BASE = Path(__file__).resolve().parent / "data"
BASE_DIR = Path(os.getenv("SEC_CAM_DATA_DIR", _DEFAULT_BASE)).resolve()
FRAMES_DIR = BASE_DIR / "frames"
FINAL_OP_DIR = BASE_DIR / "final_op"
VIDEOS_DIR = BASE_DIR


def ensure_dirs() -> None:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    FINAL_OP_DIR.mkdir(parents=True, exist_ok=True)
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)


ensure_dirs()
