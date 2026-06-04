from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python.core.base_options import BaseOptions
from mediapipe.tasks.python.vision import FaceLandmarker, FaceLandmarkerOptions, RunningMode

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class FaceLandmarks:
    points: np.ndarray


MODEL_PATH = Path(__file__).resolve().parents[2] / "models" / "face_landmarker.task"


class FaceMeshDetector:
    def __init__(self) -> None:
        self._backend: str
        self._mesh: Any | None = None
        self._landmarker: FaceLandmarker | None = None

        solutions = getattr(mp, "solutions", None)
        if solutions is not None:
            self._backend = "solutions"
            logger.info("initializing face detector backend=solutions")
            self._mesh = solutions.face_mesh.FaceMesh(
                static_image_mode=False,
                max_num_faces=1,
                refine_landmarks=False,
                min_detection_confidence=0.6,
                min_tracking_confidence=0.6,
            )
            return

        if not MODEL_PATH.exists():
            logger.error("face landmarker model missing path=%s", MODEL_PATH)
            raise FileNotFoundError(
                f"MediaPipe face landmarker model not found at {MODEL_PATH}. "
                "Download face_landmarker.task into apps/api/models."
            )

        self._backend = "tasks"
        logger.info("initializing face detector backend=tasks model=%s", MODEL_PATH)
        self._landmarker = FaceLandmarker.create_from_options(
            FaceLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=str(MODEL_PATH)),
                running_mode=RunningMode.IMAGE,
                num_faces=1,
                min_face_detection_confidence=0.6,
                min_face_presence_confidence=0.6,
                min_tracking_confidence=0.6,
            )
        )

    def detect(self, frame_bgr: np.ndarray) -> FaceLandmarks | None:
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        height, width = frame_bgr.shape[:2]

        if self._backend == "tasks":
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
            assert self._landmarker is not None
            result = self._landmarker.detect(image)
            if not result.face_landmarks:
                return None

            points = np.array(
                [(lm.x * width, lm.y * height) for lm in result.face_landmarks[0]],
                dtype=np.float32,
            )
            return FaceLandmarks(points=points)

        assert self._mesh is not None
        result = self._mesh.process(rgb)
        if not result.multi_face_landmarks:
            return None

        points = np.array(
            [(lm.x * width, lm.y * height) for lm in result.multi_face_landmarks[0].landmark],
            dtype=np.float32,
        )
        return FaceLandmarks(points=points)

    def close(self) -> None:
        if self._landmarker is not None:
            self._landmarker.close()
        if self._mesh is not None:
            self._mesh.close()
        logger.info("closed face detector backend=%s", self._backend)
