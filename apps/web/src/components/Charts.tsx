import {
  Area,
  AreaChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { RppgResult } from "../lib/types";

type ChartsProps = {
  result: RppgResult | null;
};

export function Charts({ result }: ChartsProps) {
  const waveform = (result?.waveform ?? []).map((value, index) => ({ index, value }));
  const spectrum = result?.spectrum ?? [];

  return (
    <section className="grid min-h-0 gap-4 xl:grid-cols-2">
      <div className="rounded-md border border-line bg-panel p-4">
        <h2 className="text-sm font-semibold uppercase tracking-[0.08em] text-ink/70">Waveform</h2>
        <div className="mt-4 h-56">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={waveform}>
              <CartesianGrid stroke="#d7ddd5" strokeDasharray="3 3" />
              <XAxis dataKey="index" hide />
              <YAxis hide domain={["dataMin", "dataMax"]} />
              <Tooltip />
              <Line type="monotone" dataKey="value" stroke="#c5334a" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="rounded-md border border-line bg-panel p-4">
        <h2 className="text-sm font-semibold uppercase tracking-[0.08em] text-ink/70">Spectrum</h2>
        <div className="mt-4 h-56">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={spectrum}>
              <CartesianGrid stroke="#d7ddd5" strokeDasharray="3 3" />
              <XAxis dataKey="hz" tickFormatter={(value) => `${Number(value).toFixed(1)} Hz`} />
              <YAxis hide />
              <Tooltip formatter={(value) => Number(value).toExponential(2)} />
              <Area dataKey="power" stroke="#2f7d57" fill="#2f7d57" fillOpacity={0.22} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
    </section>
  );
}
