from __future__ import annotations

import logging

import numpy as np

from rppg.bpm import estimate_bpm
from rppg.filters import preprocess
from rppg.landmarks import FaceMeshDetector
from rppg.quality import classify_quality
from rppg.roi import face_center, mean_rgb
from rppg.signal_buffer import SignalBuffer

logger = logging.getLogger(__name__)


def reportable_estimate(
    bpm: float | None, spectrum: list[dict[str, float]], quality: str
) -> tuple[float | None, list[dict[str, float]]]:
    if quality != "good":
        return None, []
    return bpm, spectrum


class RppgPipeline:
    def __init__(self, window_seconds: float = 30.0) -> None:
        self.detector = FaceMeshDetector()
        self.buffer = SignalBuffer(window_seconds=window_seconds)
        logger.info("pipeline initialized window_seconds=%.1f", window_seconds)

    def process_frame(self, frame_bgr: np.ndarray, timestamp: float | None = None) -> dict:
        landmarks = self.detector.detect(frame_bgr)
        if landmarks is None:
            quality, confidence = classify_quality(
                self.buffer, face_visible=False, peak_strength=0.0
            )
            result = self._result(None, confidence, quality, [])
            logger.info(
                "frame processed face=false quality=%s bpm=%s confidence=%.3f samples=%s fps=%.1f",
                result["signalQuality"],
                result["bpm"],
                result["confidence"],
                result["samplesCollected"],
                result["fps"],
            )
            return result

        rgb = mean_rgb(frame_bgr, landmarks)
        if rgb is None:
            result = self._result(None, 0.0, "no_face", [])
            logger.info(
                "frame processed face=true roi=false quality=%s bpm=%s "
                "confidence=%.3f samples=%s fps=%.1f",
                result["signalQuality"],
                result["bpm"],
                result["confidence"],
                result["samplesCollected"],
                result["fps"],
            )
            return result

        red, green, blue = rgb
        self.buffer.add(
            green=green,
            face_center=face_center(landmarks),
            brightness=(red + green + blue) / 3,
            timestamp=timestamp,
        )

        fps = self.buffer.fps()
        filtered = preprocess(self.buffer.values(), fps)
        bpm = estimate_bpm(filtered, fps)
        quality, confidence = classify_quality(
            self.buffer, face_visible=True, peak_strength=bpm.peak_strength
        )
        waveform = filtered[-180:].round(4).tolist() if filtered.size else []
        reported_bpm, reported_spectrum = reportable_estimate(bpm.bpm, bpm.spectrum, quality)
        result = self._result(reported_bpm, confidence, quality, waveform, reported_spectrum)
        logger.info(
            "frame processed face=true roi=true quality=%s bpm=%s confidence=%.3f "
            "samples=%s fps=%.1f brightness=%.1f green=%.1f raw_bpm=%s peak_strength=%.4f",
            result["signalQuality"],
            result["bpm"],
            result["confidence"],
            result["samplesCollected"],
            result["fps"],
            (red + green + blue) / 3,
            green,
            round(bpm.bpm, 1) if bpm.bpm is not None else None,
            bpm.peak_strength,
        )
        return result

    def _result(
        self,
        bpm: float | None,
        confidence: float,
        quality: str,
        waveform: list[float],
        spectrum: list[dict[str, float]] | None = None,
    ) -> dict:
        return {
            "bpm": round(bpm, 1) if bpm is not None else None,
            "confidence": round(confidence, 3),
            "signalQuality": quality,
            "samplesCollected": len(self.buffer.samples),
            "fps": round(self.buffer.fps(), 1),
            "waveform": waveform,
            "spectrum": spectrum or [],
        }

    def close(self) -> None:
        self.detector.close()
        logger.info(
            "pipeline closed samples=%s fps=%.1f",
            len(self.buffer.samples),
            self.buffer.fps(),
        )
