from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from time import monotonic


@dataclass
class Sample:
    timestamp: float
    green: float
    face_center: tuple[float, float] | None
    brightness: float | None


@dataclass
class SignalBuffer:
    window_seconds: float = 30.0
    samples: deque[Sample] = field(default_factory=deque)

    def add(
        self,
        green: float,
        face_center: tuple[float, float] | None = None,
        brightness: float | None = None,
        timestamp: float | None = None,
    ) -> None:
        ts = monotonic() if timestamp is None else timestamp
        self.samples.append(Sample(ts, green, face_center, brightness))
        self._trim(ts)

    def _trim(self, now: float) -> None:
        while self.samples and now - self.samples[0].timestamp > self.window_seconds:
            self.samples.popleft()

    def values(self) -> list[float]:
        return [sample.green for sample in self.samples]

    def timestamps(self) -> list[float]:
        return [sample.timestamp for sample in self.samples]

    def fps(self) -> float:
        if len(self.samples) < 2:
            return 0.0
        duration = self.samples[-1].timestamp - self.samples[0].timestamp
        return (len(self.samples) - 1) / duration if duration > 0 else 0.0
