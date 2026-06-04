from __future__ import annotations

import numpy as np
from rppg.pipeline import BpmStabilizer, RppgPipeline, reportable_estimate


def test_pipeline_returns_no_face_result_for_blank_frame() -> None:
    pipeline = RppgPipeline()
    try:
        result = pipeline.process_frame(np.zeros((240, 320, 3), dtype=np.uint8))
    finally:
        pipeline.close()

    assert result["bpm"] is None
    assert result["confidence"] == 0.0
    assert result["signalQuality"] == "no_face"
    assert result["samplesCollected"] == 0


def test_reportable_estimate_suppresses_bpm_for_low_quality_signal() -> None:
    spectrum = [{"hz": 2.75, "power": 1.0}]

    bpm, reported_spectrum = reportable_estimate(165.0, spectrum, "motion")

    assert bpm is None
    assert reported_spectrum == []


def test_reportable_estimate_keeps_bpm_for_good_signal() -> None:
    spectrum = [{"hz": 1.25, "power": 1.0}]

    bpm, reported_spectrum = reportable_estimate(75.0, spectrum, "good")

    assert bpm == 75.0
    assert reported_spectrum == spectrum


def test_bpm_stabilizer_rejects_large_peak_jumps() -> None:
    stabilizer = BpmStabilizer()

    assert stabilizer.update(56.0) == 56.0
    assert stabilizer.update(96.0) == 56.0


def test_bpm_stabilizer_eases_plausible_changes() -> None:
    stabilizer = BpmStabilizer()

    assert stabilizer.update(70.0) == 70.0
    updated = stabilizer.update(74.0)

    assert updated is not None
    assert 70.0 < updated < 74.0
