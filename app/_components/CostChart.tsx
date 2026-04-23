"use client";

import {
  Bar,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export function CostChart({
  data,
}: {
  data: { iteration: number; proposer: number; target: number; runningTotal: number }[];
}) {
  return (
    <div className="panel h-[300px]">
      <p className="text-xs uppercase tracking-[0.16em] text-[var(--text-secondary)]">Cost</p>
      <h2 className="mt-1 text-lg font-semibold">Cost per iteration</h2>
      <div className="mt-6 h-[220px]">
        <ResponsiveContainer width="100%" height="100%">
          <ComposedChart data={data} accessibilityLayer>
            <CartesianGrid stroke="rgba(255,255,255,0.08)" vertical={false} />
            <XAxis dataKey="iteration" stroke="var(--text-secondary)" tickLine={false} axisLine={false} />
            <YAxis stroke="var(--text-secondary)" tickLine={false} axisLine={false} />
            <Tooltip formatter={(value: number) => `$${value.toFixed(3)}`} />
            <Bar dataKey="proposer" stackId="cost" fill="var(--accent)" radius={[4, 4, 0, 0]} />
            <Bar dataKey="target" stackId="cost" fill="var(--warning)" radius={[4, 4, 0, 0]} />
            <Line type="monotone" dataKey="runningTotal" stroke="var(--success)" strokeWidth={2} dot={false} />
          </ComposedChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
