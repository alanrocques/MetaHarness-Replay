import { ImageResponse } from "next/og";
import { runData } from "@/lib/run-data";

export const dynamic = "force-static";
export const size = {
  width: 1200,
  height: 630,
};

export const contentType = "image/png";

export default function OpenGraphImage() {
  const width = 780;
  const height = 220;
  const padding = 40;
  const points = runData.iterations.map((iteration, index, items) => {
    const x = padding + (index / (items.length - 1)) * (width - padding * 2);
    const y = height - padding - iteration.score.accuracy * (height - padding * 2);
    return `${x},${y}`;
  });

  return new ImageResponse(
    (
      <div
        style={{
          display: "flex",
          width: "100%",
          height: "100%",
          background: "#0a0a0b",
          color: "#fafafa",
          padding: 48,
          flexDirection: "column",
          justifyContent: "space-between",
          fontFamily: "sans-serif",
        }}
      >
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div style={{ color: "#22d3ee", fontSize: 24 }}>KimiHarness Replay</div>
          <div style={{ fontSize: 54, fontWeight: 700, lineHeight: 1.1 }}>
            0.69 -&gt; 1.00 in 12 iterations
          </div>
          <div style={{ fontSize: 28, color: "#a1a1aa" }}>
            Symptom2Disease · Meta-Harness search visualized
          </div>
        </div>

        <div
          style={{
            display: "flex",
            border: "1px solid #27272a",
            borderRadius: 24,
            background: "#131315",
            padding: 24,
          }}
        >
          <svg width={width} height={height}>
            <polyline
              fill="none"
              stroke="#22d3ee"
              strokeWidth="5"
              points={points.join(" ")}
              strokeLinejoin="round"
              strokeLinecap="round"
            />
            {runData.iterations.map((iteration, index, items) => {
              const x = padding + (index / (items.length - 1)) * (width - padding * 2);
              const y = height - padding - iteration.score.accuracy * (height - padding * 2);
              return <circle key={iteration.index} cx={x} cy={y} r="6" fill="#10b981" />;
            })}
          </svg>
        </div>
      </div>
    ),
    size,
  );
}
