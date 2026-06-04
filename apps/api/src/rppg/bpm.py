from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class BpmEstimate:
    bpm: float | None
    peak_strength: float
    spectrum: list[dict[str, float]]


def estimate_bpm(
    signal_values: np.ndarray, fps: float, low_hz: float = 0.7, high_hz: float = 4.0
) -> BpmEstimate:
    if fps <= 0 or signal_values.size < max(64, int(fps * 8)):
        return BpmEstimate(bpm=None, peak_strength=0.0, spectrum=[])

    windowed = signal_values * np.hanning(signal_values.size)
    freqs = np.fft.rfftfreq(signal_values.size, d=1 / fps)
    power = np.abs(np.fft.rfft(windowed)) ** 2
    band = (freqs >= low_hz) & (freqs <= high_hz)

    if not np.any(band):
        return BpmEstimate(bpm=None, peak_strength=0.0, spectrum=[])

    band_freqs = freqs[band]
    band_power = power[band]
    peak_index = int(np.argmax(band_power))
    total_power = float(band_power.sum())
    peak_power = float(band_power[peak_index])
    bpm = float(band_freqs[peak_index] * 60)
    strength = peak_power / total_power if total_power > 1e-9 else 0.0

    spectrum = [
        {"hz": float(hz), "power": float(value)}
        for hz, value in zip(band_freqs[::2], band_power[::2], strict=False)
    ]
    return BpmEstimate(bpm=bpm, peak_strength=strength, spectrum=spectrum)
