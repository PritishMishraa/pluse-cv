from __future__ import annotations

import statistics

from rppg.signal_buffer import SignalBuffer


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

    centers = [sample.face_center for sample in samples if sample.face_center is not None]
    if len(centers) > 8:
        xs = [point[0] for point in centers]
        ys = [point[1] for point in centers]
        if statistics.pstdev(xs) + statistics.pstdev(ys) > 18:
            return "motion", 0.3

    confidence = max(0.0, min(1.0, 0.35 + peak_strength * 2.2))
    return ("good" if confidence >= 0.55 else "collecting"), confidence
