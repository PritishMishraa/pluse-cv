import { Activity, Play, Square } from "lucide-react";
import { Charts } from "./components/Charts";
import { Metric } from "./components/Metric";
import { useRppgWebcam } from "./hooks/useRppgWebcam";

const qualityLabels = {
  collecting: "Collecting",
  good: "Good",
  no_face: "No face",
  motion: "Motion",
  low_light: "Low light",
  decode_error: "Decode error",
};

function App() {
  const { videoRef, result, isRunning, connection, error, start, stop } = useRppgWebcam();
  const bpm = result?.bpm ? `${Math.round(result.bpm)}` : "--";
  const confidence = `${Math.round((result?.confidence ?? 0) * 100)}%`;
  const quality = result?.signalQuality ?? "collecting";
  const tone = quality === "good" ? "good" : quality === "collecting" ? "default" : "warn";

  return (
    <main className="min-h-screen px-4 py-5 sm:px-6 lg:px-8">
      <div className="mx-auto flex max-w-7xl flex-col gap-5">
        <header className="flex flex-col gap-3 border-b border-line pb-4 md:flex-row md:items-end md:justify-between">
          <div>
            <div className="flex items-center gap-2 text-sm font-semibold uppercase tracking-[0.08em] text-pulse">
              <Activity size={18} />
              Pulse CV
            </div>
            <h1 className="mt-2 text-3xl font-semibold text-ink">Remote heart-rate estimator</h1>
          </div>
          <p className="max-w-xl text-sm leading-6 text-ink/65">
            Experimental rPPG heart-rate estimate. Not for medical use.
          </p>
        </header>

        <section className="grid gap-5 lg:grid-cols-[minmax(0,1.45fr)_360px]">
          <div className="overflow-hidden rounded-md border border-line bg-black">
            <video ref={videoRef} className="aspect-video h-full w-full object-cover" muted playsInline />
          </div>

          <aside className="rounded-md border border-line bg-panel px-5">
            <Metric label="BPM" value={bpm} tone={tone} />
            <Metric label="Confidence" value={confidence} tone={tone} />
            <Metric label="Signal" value={qualityLabels[quality]} tone={tone} />
            <Metric label="FPS" value={(result?.fps ?? 0).toFixed(1)} />
            <Metric label="Samples" value={`${result?.samplesCollected ?? 0}`} />
          </aside>
        </section>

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
          <span className="text-sm text-ink/60">Connection: {connection}</span>
          {error ? <span className="text-sm font-medium text-pulse">{error}</span> : null}
        </div>

        <Charts result={result} />
      </div>
    </main>
  );
}

export default App;
