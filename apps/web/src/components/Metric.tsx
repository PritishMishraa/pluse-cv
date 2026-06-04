type MetricProps = {
  label: string;
  value: string;
  detail?: string;
  tone?: "default" | "good" | "warn";
};

export function Metric({ label, value, detail, tone = "default" }: MetricProps) {
  const toneClass =
    tone === "good" ? "text-leaf" : tone === "warn" ? "text-amber" : "text-ink";
  const borderClass =
    tone === "good" ? "border-leaf/35" : tone === "warn" ? "border-amber/35" : "border-line";

  return (
    <div className={`min-h-28 rounded-md border ${borderClass} bg-panel p-4`}>
      <div className="text-xs font-medium uppercase tracking-[0.08em] text-ink/55">{label}</div>
      <div className={`mt-2 text-4xl font-semibold leading-none ${toneClass}`}>{value}</div>
      {detail ? <div className="mt-3 text-sm leading-5 text-ink/60">{detail}</div> : null}
    </div>
  );
}
