"use client";

import {
  CartesianGrid,
  LabelList,
  Line,
  LineChart,
  ReferenceDot,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export function AccuracyChart({
  data,
  currentIteration,
}: {
  data: { iteration: number; accuracy: number }[];
  currentIteration: number;
}) {
  const current = data[currentIteration];

  return (
    <div className="panel h-[300px]">
      <p className="text-xs uppercase tracking-[0.16em] text-[var(--text-secondary)]">Accuracy</p>
      <h2 className="mt-1 text-lg font-semibold">Accuracy over time</h2>
      <div className="mt-6 h-[220px]">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} accessibilityLayer>
            <CartesianGrid stroke="rgba(255,255,255,0.08)" vertical={false} />
            <XAxis dataKey="iteration" stroke="var(--text-secondary)" tickLine={false} axisLine={false} />
            <YAxis
              domain={[0, 1]}
              stroke="var(--text-secondary)"
              tickFormatter={(value) => `${Math.round(value * 100)}%`}
              tickLine={false}
              axisLine={false}
            />
            <Tooltip formatter={(value: number) => `${Math.round(value * 100)}%`} />
            <Line
              type="monotone"
              dataKey="accuracy"
              stroke="var(--accent)"
              strokeWidth={2}
              dot={{ fill: "var(--accent)", r: 4 }}
              activeDot={{ r: 6 }}
            >
              <LabelList
                dataKey="note"
                position="top"
                formatter={(value: string) => value}
                fill="var(--text-secondary)"
              />
            </Line>
            {current ? (
              <ReferenceDot
                x={current.iteration}
                y={current.accuracy}
                r={7}
                fill="var(--success)"
                stroke="transparent"
              />
            ) : null}
            <ReferenceDot x={1} y={data[1]?.accuracy ?? 0} r={8} fill="var(--warning)" stroke="transparent" />
            <ReferenceDot x={11} y={data[11]?.accuracy ?? 0} r={8} fill="var(--success)" stroke="transparent" />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
