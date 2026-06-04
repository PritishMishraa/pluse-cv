from __future__ import annotations

import numpy as np
from scipy import signal


def preprocess(
    values: list[float], fps: float, low_hz: float = 0.7, high_hz: float = 4.0
) -> np.ndarray:
    data = np.asarray(values, dtype=np.float64)
    if data.size < 2:
        return data

    detrended = signal.detrend(data)
    std = detrended.std()
    normalized = (detrended - detrended.mean()) / std if std > 1e-9 else detrended * 0

    nyquist = fps / 2
    if fps <= 0 or high_hz >= nyquist:
        return normalized

    sos = signal.butter(3, [low_hz / nyquist, high_hz / nyquist], btype="bandpass", output="sos")
    min_samples = 3 * (2 * sos.shape[0] + 1) + 1
    if normalized.size < min_samples:
        return normalized

    return signal.sosfiltfilt(sos, normalized)
