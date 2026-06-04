from __future__ import annotations

import cv2
import numpy as np

from rppg.landmarks import FaceLandmarks

LEFT_CHEEK = [50, 101, 118, 117, 123, 147, 187, 205, 36]
RIGHT_CHEEK = [280, 330, 347, 346, 352, 376, 411, 425, 266]


def cheek_mask(frame_shape: tuple[int, ...], landmarks: FaceLandmarks) -> np.ndarray:
    mask = np.zeros(frame_shape[:2], dtype=np.uint8)
    for indices in (LEFT_CHEEK, RIGHT_CHEEK):
        polygon = landmarks.points[indices].astype(np.int32)
        cv2.fillConvexPoly(mask, polygon, 255)
    return mask


def mean_rgb(frame_bgr: np.ndarray, landmarks: FaceLandmarks) -> tuple[float, float, float] | None:
    mask = cheek_mask(frame_bgr.shape, landmarks)
    pixels = frame_bgr[mask > 0]
    if len(pixels) < 64:
        return None

    bgr = pixels.mean(axis=0)
    return float(bgr[2]), float(bgr[1]), float(bgr[0])


def face_center(landmarks: FaceLandmarks) -> tuple[float, float]:
    center = landmarks.points.mean(axis=0)
    return float(center[0]), float(center[1])
