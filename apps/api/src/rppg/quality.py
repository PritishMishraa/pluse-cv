from __future__ import annotations

import statistics
from dataclasses import dataclass

from rppg.signal_buffer import Sample, SignalBuffer

MOTION_WINDOW_SECONDS = 5.0
MOTION_MIN_CENTERS = 9
MOTION_CENTER_STD_THRESHOLD = 18.0


@dataclass(frozen=True)
class MotionDiagnostics:
    recent_samples: int
    score: float | None
    x_stddev: float | None
    y_stddev: float | None
    threshold: float
    window_seconds: float
    current_center: tuple[float, float] | None


@dataclass(frozen=True)
class QualityAssessment:
    quality: str
    confidence: float
    motion: MotionDiagnostics


def recent_motion_samples(samples: list[Sample]) -> list[Sample]:
    if not samples:
        return []

    latest_timestamp = samples[-1].timestamp
    return [
        sample
        for sample in samples
        if sample.face_center is not None
        and latest_timestamp - sample.timestamp <= MOTION_WINDOW_SECONDS
    ]


def motion_diagnostics(samples: list[Sample]) -> MotionDiagnostics:
    recent_samples = recent_motion_samples(samples)
    centers = [sample.face_center for sample in recent_samples]
    current_center = samples[-1].face_center if samples and samples[-1].face_center else None

    if len(centers) < MOTION_MIN_CENTERS:
        return MotionDiagnostics(
            recent_samples=len(centers),
            score=None,
            x_stddev=None,
            y_stddev=None,
            threshold=MOTION_CENTER_STD_THRESHOLD,
            window_seconds=MOTION_WINDOW_SECONDS,
            current_center=current_center,
        )

    xs = [point[0] for point in centers]
    ys = [point[1] for point in centers]
    x_stddev = statistics.pstdev(xs)
    y_stddev = statistics.pstdev(ys)
    return MotionDiagnostics(
        recent_samples=len(centers),
        score=x_stddev + y_stddev,
        x_stddev=x_stddev,
        y_stddev=y_stddev,
        threshold=MOTION_CENTER_STD_THRESHOLD,
        window_seconds=MOTION_WINDOW_SECONDS,
        current_center=current_center,
    )


def assess_quality(
    buffer: SignalBuffer, face_visible: bool, peak_strength: float
) -> QualityAssessment:
    samples = list(buffer.samples)
    motion = motion_diagnostics(samples)
    if not face_visible:
        return QualityAssessment("no_face", 0.0, motion)
    if len(samples) < 120:
        return QualityAssessment("collecting", min(0.35, len(samples) / 120 * 0.35), motion)

    brightness_values = [sample.brightness for sample in samples if sample.brightness is not None]
    if brightness_values and statistics.fmean(brightness_values) < 45:
        return QualityAssessment("low_light", 0.25, motion)

    if motion.score is not None and motion.score > MOTION_CENTER_STD_THRESHOLD:
        return QualityAssessment("motion", 0.3, motion)

    confidence = max(0.0, min(1.0, 0.35 + peak_strength * 2.2))
    return QualityAssessment("good" if confidence >= 0.55 else "collecting", confidence, motion)


def classify_quality(
    buffer: SignalBuffer, face_visible: bool, peak_strength: float
) -> tuple[str, float]:
    assessment = assess_quality(buffer, face_visible, peak_strength)
    return assessment.quality, assessment.confidence
