from __future__ import annotations

from rppg.quality import classify_quality
from rppg.signal_buffer import SignalBuffer


def add_sample(
    buffer: SignalBuffer,
    index: int,
    face_center: tuple[float, float],
) -> None:
    buffer.add(
        green=100.0,
        face_center=face_center,
        brightness=120.0,
        timestamp=index / 10,
    )


def test_classify_quality_recovers_when_recent_motion_settles() -> None:
    buffer = SignalBuffer()

    for index in range(121):
        old_motion = (100.0, 100.0) if index % 2 == 0 else (170.0, 100.0)
        settled_center = (120.0, 100.0)
        add_sample(buffer, index, old_motion if index < 60 else settled_center)

    quality, confidence = classify_quality(buffer, face_visible=True, peak_strength=0.2)

    assert quality == "good"
    assert confidence > 0.55


def test_classify_quality_keeps_motion_when_recent_samples_move() -> None:
    buffer = SignalBuffer()

    for index in range(121):
        stable_center = (120.0, 100.0)
        recent_motion = (100.0, 100.0) if index % 2 == 0 else (170.0, 100.0)
        add_sample(buffer, index, stable_center if index < 60 else recent_motion)

    quality, confidence = classify_quality(buffer, face_visible=True, peak_strength=0.2)

    assert quality == "motion"
    assert confidence == 0.3
