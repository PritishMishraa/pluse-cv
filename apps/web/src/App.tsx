import { Activity, Camera, Circle, Gauge, Play, Square, Waves } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Charts } from "./components/Charts";
import { Metric } from "./components/Metric";
import { useRppgWebcam } from "./hooks/useRppgWebcam";
import type { RppgResult, SignalQuality } from "./lib/types";

const qualityLabels = {
  collecting: "Collecting",
  good: "Good",
  no_face: "No face",
  motion: "Motion",
  low_light: "Low light",
  decode_error: "Decode error",
};

const qualityDetails = {
  collecting: "Building a stable signal",
  good: "Stable enough to report",
  no_face: "Waiting for face lock",
  motion: "Recent movement detected",
  low_light: "Needs more light",
  decode_error: "Frame decode failed",
};

function qualityTone(quality: SignalQuality) {
  return quality === "good" ? "good" : quality === "collecting" ? "default" : "warn";
}

function useStableBpm(result: RppgResult | null, isRunning: boolean) {
  const [stableBpm, setStableBpm] = useState<number | null>(null);
  const [samples, setSamples] = useState<number[]>([]);

  const isReliable = result?.signalQuality === "good" && result.bpm != null && result.confidence >= 0.5;

  useEffect(() => {
    if (isRunning) {
      return;
    }

    setStableBpm(null);
    setSamples([]);
  }, [isRunning]);

  useEffect(() => {
    if (!isReliable || result?.bpm == null) {
      return;
    }

    setSamples((current) => [...current.slice(-9), result.bpm as number]);
  }, [isReliable, result?.bpm]);

  useEffect(() => {
    if (samples.length === 0) {
      return;
    }

    const sorted = [...samples].sort((left, right) => left - right);
    const median = sorted[Math.floor(sorted.length / 2)];
    setStableBpm((current) => {
      if (current == null) {
        return median;
      }
      if (Math.abs(median - current) > 12) {
        return current;
      }
      return current + (median - current) * 0.3;
    });
  }, [samples]);

  return useMemo(() => {
    return {
      value: stableBpm == null ? "--" : `${Math.round(stableBpm)}`,
      isHolding: !isReliable && stableBpm != null,
    };
  }, [isReliable, stableBpm]);
}

function App() {
  const { videoRef, result, isRunning, connection, error, start, stop } = useRppgWebcam();
  const stableBpm = useStableBpm(result, isRunning);
  const confidence = `${Math.round((result?.confidence ?? 0) * 100)}%`;
  const quality = result?.signalQuality ?? "collecting";
  const tone = qualityTone(quality);
  const isOpen = connection === "open";

  return (
    <main className="min-h-screen bg-mist px-4 py-4 sm:px-6 lg:px-8">
      <div className="mx-auto flex max-w-7xl flex-col gap-4">
        <header className="flex flex-col gap-3 border-b border-line pb-4 md:flex-row md:items-center md:justify-between">
          <div>
            <div className="flex items-center gap-2 text-sm font-semibold uppercase tracking-[0.08em] text-pulse">
              <Activity size={18} />
              Pulse CV
            </div>
            <h1 className="mt-2 text-2xl font-semibold text-ink sm:text-3xl">
              Remote heart-rate estimator
            </h1>
          </div>
          <div className="flex flex-wrap items-center gap-2 text-sm">
            <span className="inline-flex h-9 items-center gap-2 rounded-md border border-line bg-panel px-3 text-ink/70">
              <Circle
                size={10}
                className={isOpen ? "fill-leaf text-leaf" : "fill-amber text-amber"}
              />
              {connection}
            </span>
            <span className="inline-flex h-9 items-center rounded-md border border-line bg-panel px-3 text-ink/65">
              Experimental, not for medical use
            </span>
          </div>
        </header>

        <section className="grid gap-4 lg:grid-cols-[minmax(0,1.45fr)_minmax(320px,0.8fr)]">
          <div className="relative overflow-hidden rounded-md border border-line bg-black">
            <video
              ref={videoRef}
              className="aspect-[4/3] h-full w-full object-cover sm:aspect-video"
              muted
              playsInline
            />
            <div className="absolute left-3 top-3 inline-flex items-center gap-2 rounded-md bg-black/65 px-3 py-2 text-sm font-medium text-white">
              <Camera size={16} />
              {isRunning ? "Live" : "Camera idle"}
            </div>
          </div>

          <aside className="grid gap-3 sm:grid-cols-2 lg:grid-cols-1">
            <Metric
              label="BPM"
              value={stableBpm.value}
              detail={stableBpm.isHolding ? "Holding last stable estimate" : "Smoothed estimate"}
              tone={tone}
            />
            <Metric label="Confidence" value={confidence} detail={qualityDetails[quality]} tone={tone} />
            <Metric label="Signal" value={qualityLabels[quality]} detail="Current quality gate" tone={tone} />
            <Metric
              label="Frame Rate"
              value={(result?.fps ?? 0).toFixed(1)}
              detail={`${result?.samplesCollected ?? 0} samples collected`}
            />
          </aside>
        </section>

        <div className="flex flex-col gap-3 rounded-md border border-line bg-panel p-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2 text-sm font-medium text-ink/70">
            <Gauge size={18} />
            <span>{qualityDetails[quality]}</span>
            <Waves size={18} className="ml-2 hidden text-leaf sm:block" />
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <button
              className="inline-flex h-11 items-center gap-2 rounded-md bg-ink px-4 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50"
              onClick={start}
              disabled={isRunning || connection === "connecting"}
              type="button"
              title="Start camera"
            >
              <Play size={18} />
              Start
            </button>
            <button
              className="inline-flex h-11 items-center gap-2 rounded-md border border-line bg-panel px-4 text-sm font-semibold text-ink disabled:cursor-not-allowed disabled:opacity-50"
              onClick={stop}
              disabled={!isRunning}
              type="button"
              title="Stop camera"
            >
              <Square size={18} />
              Stop
            </button>
            {error ? <span className="text-sm font-medium text-pulse">{error}</span> : null}
          </div>
        </div>

        <Charts result={result} />
      </div>
    </main>
  );
}

export default App;
