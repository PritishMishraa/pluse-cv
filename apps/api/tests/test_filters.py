from __future__ import annotations

import numpy as np
from rppg.filters import preprocess


def test_preprocess_returns_normalized_signal_before_filter_has_enough_samples() -> None:
    values = [100.0, 101.0, 100.5, 102.0, 101.5, 100.0, 99.5, 100.0]

    filtered = preprocess(values, fps=10.0)

    assert filtered.shape == (8,)
    assert np.isfinite(filtered).all()


def test_preprocess_applies_bandpass_when_enough_samples_are_available() -> None:
    values = [100 + np.sin(index / 3) for index in range(30)]

    filtered = preprocess(values, fps=10.0)

    assert filtered.shape == (30,)
    assert np.isfinite(filtered).all()
