from __future__ import annotations

import logging

import numpy as np

from rppg.bpm import estimate_bpm
from rppg.filters import preprocess
from rppg.landmarks import FaceMeshDetector
from rppg.quality import MotionDiagnostics, assess_quality
from rppg.roi import face_center, mean_rgb
from rppg.signal_buffer import SignalBuffer

logger = logging.getLogger(__name__)

BPM_OUTLIER_THRESHOLD = 18.0
BPM_FAST_ALPHA = 0.22
BPM_SLOW_ALPHA = 0.08


def reportable_estimate(
    bpm: float | None, spectrum: list[dict[str, float]], quality: str
) -> tuple[float | None, list[dict[str, float]]]:
    if quality != "good":
        return None, []
    return bpm, spectrum


class BpmStabilizer:
    def __init__(self) -> None:
        self.value: float | None = None

    def update(self, bpm: float | None) -> float | None:
        if bpm is None:
            return self.value

        if self.value is None:
            self.value = bpm
            return self.value

        delta = bpm - self.value
        if abs(delta) > BPM_OUTLIER_THRESHOLD:
            return self.value

        alpha = BPM_FAST_ALPHA if abs(delta) <= 8 else BPM_SLOW_ALPHA
        self.value += delta * alpha
        return self.value

    def clear(self) -> None:
        self.value = None


class RppgPipeline:
    def __init__(self, window_seconds: float = 30.0) -> None:
        self.detector = FaceMeshDetector()
        self.buffer = SignalBuffer(window_seconds=window_seconds)
        self.bpm_stabilizer = BpmStabilizer()
        self.last_quality: str | None = None
        logger.info("pipeline initialized window_seconds=%.1f", window_seconds)

    def process_frame(self, frame_bgr: np.ndarray, timestamp: float | None = None) -> dict:
        landmarks = self.detector.detect(frame_bgr)
        if landmarks is None:
            assessment = assess_quality(self.buffer, face_visible=False, peak_strength=0.0)
            result = self._result(None, assessment.confidence, assessment.quality, [])
            logger.info(
                "frame processed face=false quality=%s bpm=%s confidence=%.3f "
                "samples=%s fps=%.1f %s",
                result["signalQuality"],
                result["bpm"],
                result["confidence"],
                result["samplesCollected"],
                result["fps"],
                self._motion_log_fields(assessment.motion),
            )
            self._log_quality_transition(result["signalQuality"], assessment.motion, 0.0)
            return result

        rgb = mean_rgb(frame_bgr, landmarks)
        if rgb is None:
            assessment = assess_quality(self.buffer, face_visible=False, peak_strength=0.0)
            result = self._result(None, assessment.confidence, assessment.quality, [])
            logger.info(
                "frame processed face=true roi=false quality=%s bpm=%s "
                "confidence=%.3f samples=%s fps=%.1f %s",
                result["signalQuality"],
                result["bpm"],
                result["confidence"],
                result["samplesCollected"],
                result["fps"],
                self._motion_log_fields(assessment.motion),
            )
            self._log_quality_transition(result["signalQuality"], assessment.motion, 0.0)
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
        assessment = assess_quality(
            self.buffer, face_visible=True, peak_strength=bpm.peak_strength
        )
        waveform = filtered[-180:].round(4).tolist() if filtered.size else []
        reported_bpm, reported_spectrum = reportable_estimate(
            bpm.bpm, bpm.spectrum, assessment.quality
        )
        stable_bpm = self.bpm_stabilizer.update(reported_bpm)
        result = self._result(
            stable_bpm if reported_bpm is not None else None,
            assessment.confidence,
            assessment.quality,
            waveform,
            reported_spectrum,
        )
        logger.info(
            "frame processed face=true roi=true quality=%s bpm=%s confidence=%.3f "
            "samples=%s fps=%.1f brightness=%.1f green=%.1f raw_bpm=%s "
            "peak_strength=%.4f stable_bpm=%s %s",
            result["signalQuality"],
            result["bpm"],
            result["confidence"],
            result["samplesCollected"],
            result["fps"],
            (red + green + blue) / 3,
            green,
            round(bpm.bpm, 1) if bpm.bpm is not None else None,
            bpm.peak_strength,
            round(stable_bpm, 1) if stable_bpm is not None else None,
            self._motion_log_fields(assessment.motion),
        )
        self._log_quality_transition(
            result["signalQuality"], assessment.motion, bpm.peak_strength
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

    def _log_quality_transition(
        self, quality: str, motion: MotionDiagnostics, peak_strength: float
    ) -> None:
        if quality == self.last_quality:
            return

        logger.info(
            "quality transition from=%s to=%s samples=%s fps=%.1f peak_strength=%.4f %s",
            self.last_quality,
            quality,
            len(self.buffer.samples),
            self.buffer.fps(),
            peak_strength,
            self._motion_log_fields(motion),
        )
        self.last_quality = quality

    @staticmethod
    def _round_optional(value: float | None, digits: int = 3) -> float | None:
        return round(value, digits) if value is not None else None

    @classmethod
    def _format_center(cls, center: tuple[float, float] | None) -> str | None:
        if center is None:
            return None
        return f"{round(center[0], 1)},{round(center[1], 1)}"

    @classmethod
    def _motion_log_fields(cls, motion: MotionDiagnostics) -> str:
        return (
            f"motion_score={cls._round_optional(motion.score)} "
            f"motion_x_std={cls._round_optional(motion.x_stddev)} "
            f"motion_y_std={cls._round_optional(motion.y_stddev)} "
            f"motion_recent_samples={motion.recent_samples} "
            f"motion_threshold={motion.threshold:.1f} "
            f"motion_window_seconds={motion.window_seconds:.1f} "
            f"face_center={cls._format_center(motion.current_center)}"
        )
