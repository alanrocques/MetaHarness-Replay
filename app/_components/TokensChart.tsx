"use client";

import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export function TokensChart({
  data,
}: {
  data: { iteration: number; inputTokens: number; outputTokens: number }[];
}) {
  return (
    <div className="panel h-[300px]">
      <p className="text-xs uppercase tracking-[0.16em] text-[var(--text-secondary)]">Tokens</p>
      <h2 className="mt-1 text-lg font-semibold">Proposer tokens in and out</h2>
      <div className="mt-6 h-[220px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} accessibilityLayer>
            <CartesianGrid stroke="rgba(255,255,255,0.08)" vertical={false} />
            <XAxis dataKey="iteration" stroke="var(--text-secondary)" tickLine={false} axisLine={false} />
            <YAxis stroke="var(--text-secondary)" tickLine={false} axisLine={false} />
            <Tooltip />
            <Bar dataKey="inputTokens" fill="var(--accent)" radius={[4, 4, 0, 0]} />
            <Bar dataKey="outputTokens" fill="var(--success)" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
