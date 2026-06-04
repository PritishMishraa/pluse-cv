from __future__ import annotations

import statistics

from rppg.signal_buffer import Sample, SignalBuffer

MOTION_WINDOW_SECONDS = 5.0
MOTION_MIN_CENTERS = 9
MOTION_CENTER_STD_THRESHOLD = 18.0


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


def classify_quality(
    buffer: SignalBuffer, face_visible: bool, peak_strength: float
) -> tuple[str, float]:
    samples = list(buffer.samples)
    if not face_visible:
        return "no_face", 0.0
    if len(samples) < 120:
        return "collecting", min(0.35, len(samples) / 120 * 0.35)

    brightness_values = [sample.brightness for sample in samples if sample.brightness is not None]
    if brightness_values and statistics.fmean(brightness_values) < 45:
        return "low_light", 0.25

    centers = [sample.face_center for sample in recent_motion_samples(samples)]
    if len(centers) >= MOTION_MIN_CENTERS:
        xs = [point[0] for point in centers]
        ys = [point[1] for point in centers]
        if statistics.pstdev(xs) + statistics.pstdev(ys) > MOTION_CENTER_STD_THRESHOLD:
            return "motion", 0.3

    confidence = max(0.0, min(1.0, 0.35 + peak_strength * 2.2))
    return ("good" if confidence >= 0.55 else "collecting"), confidence
