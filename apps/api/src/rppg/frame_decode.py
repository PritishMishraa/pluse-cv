from __future__ import annotations

import cv2
import numpy as np


def decode_image(payload: bytes) -> np.ndarray | None:
    data = np.frombuffer(payload, dtype=np.uint8)
    frame = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if frame is None:
        return None
    return frame


def resize_for_processing(frame: np.ndarray, max_width: int = 480) -> np.ndarray:
    height, width = frame.shape[:2]
    if width <= max_width:
        return frame
    scale = max_width / width
    return cv2.resize(frame, (max_width, int(height * scale)), interpolation=cv2.INTER_AREA)
