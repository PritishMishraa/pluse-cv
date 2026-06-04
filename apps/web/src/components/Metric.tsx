type MetricProps = {
  label: string;
  value: string;
  tone?: "default" | "good" | "warn";
};

export function Metric({ label, value, tone = "default" }: MetricProps) {
  const toneClass =
    tone === "good" ? "text-leaf" : tone === "warn" ? "text-amber" : "text-ink";

  return (
    <div className="border-b border-line py-4 last:border-b-0">
      <div className="text-xs font-medium uppercase tracking-[0.08em] text-ink/55">{label}</div>
      <div className={`mt-1 text-3xl font-semibold ${toneClass}`}>{value}</div>
    </div>
  );
}
