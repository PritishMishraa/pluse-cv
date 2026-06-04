from __future__ import annotations

import numpy as np
from rppg.pipeline import RppgPipeline, reportable_estimate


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
