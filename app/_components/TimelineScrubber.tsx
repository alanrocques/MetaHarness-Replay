"use client";

import { motion } from "framer-motion";
import type { IterationDetail } from "@/lib/types";
import { currency, getIterationNarrative, percent } from "@/lib/utils";
import { PlaybackControls } from "@/app/_components/PlaybackControls";

function accuracyColor(accuracy: number) {
  if (accuracy >= 0.8) return "var(--success)";
  if (accuracy >= 0.5) return "var(--warning)";
  return "var(--error)";
}

export function TimelineScrubber({
  iterations,
  currentIteration,
  onSelect,
  isPlaying,
  onTogglePlay,
  speed,
  onSpeedChange,
}: {
  iterations: IterationDetail[];
  currentIteration: number;
  onSelect: (index: number) => void;
  isPlaying: boolean;
  onTogglePlay: () => void;
  speed: 1 | 2 | 4;
  onSpeedChange: (speed: 1 | 2 | 4) => void;
}) {
  return (
    <section className="panel space-y-5">
      <div className="flex flex-col gap-4 xl:flex-row xl:items-start xl:justify-between">
        <div className="space-y-1">
          <p className="text-xs uppercase tracking-[0.16em] text-[var(--text-secondary)]">
            Replay Timeline
          </p>
          <h2 className="text-2xl font-semibold text-[var(--text-primary)]">
            See the collapse, the correction, and the eventual convergence
          </h2>
          <p className="max-w-3xl text-sm leading-6 text-[var(--text-secondary)]">
            Iteration 1 is the hook: the first rewrite makes the harness worse. The rest of the run is
            the system climbing back by reading failures and tightening rules.
          </p>
        </div>
        <PlaybackControls
          isPlaying={isPlaying}
          onTogglePlay={onTogglePlay}
          speed={speed}
          onSpeedChange={onSpeedChange}
        />
      </div>

      <div className="grid gap-3 md:grid-cols-3">
        <div className="rounded-2xl border border-[var(--border)] bg-black/10 p-4">
          <p className="text-[11px] uppercase tracking-[0.16em] text-[var(--text-secondary)]">Baseline</p>
          <p className="mt-2 text-xl font-semibold text-[var(--text-primary)]">
            {percent(iterations[0]?.score.accuracy ?? 0)}
          </p>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            A decent starting point before the search destabilizes.
          </p>
        </div>
        <div
          className="rounded-2xl border p-4"
          style={{ borderColor: "rgba(245, 158, 11, 0.35)", backgroundColor: "rgba(245, 158, 11, 0.05)" }}
        >
          <p className="text-[11px] uppercase tracking-[0.16em] text-[var(--text-secondary)]">Iteration 1 Dip</p>
          <p className="mt-2 text-xl font-semibold text-[var(--warning)]">
            {percent(iterations[1]?.score.accuracy ?? 0)}
          </p>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            The first rewrite makes the harness worse, not better.
          </p>
        </div>
        <div
          className="rounded-2xl border p-4"
          style={{ borderColor: "rgba(16, 185, 129, 0.35)", backgroundColor: "rgba(16, 185, 129, 0.05)" }}
        >
          <p className="text-[11px] uppercase tracking-[0.16em] text-[var(--text-secondary)]">Convergence</p>
          <p className="mt-2 text-xl font-semibold text-[var(--success)]">
            {percent(iterations[11]?.score.accuracy ?? iterations.at(-1)?.score.accuracy ?? 0)}
          </p>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            By the end, the search lands on a clean diagonal.
          </p>
        </div>
      </div>

      <div className="grid gap-3" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(min(100%, 104px), 1fr))" }}>
        {iterations.map((iteration) => {
          const isActive = iteration.index === currentIteration;
          const failures = iteration.evalTrace.filter((item) => !item.correct).length;
          const isDip = iteration.index === 1;
          const isConverged = iteration.index >= 11;
          const narrative = getIterationNarrative(iteration.index);

          return (
            <motion.button
              key={iteration.index}
              type="button"
              layout
              whileHover={{ y: -3 }}
              onClick={() => onSelect(iteration.index)}
              aria-label={`Iteration ${iteration.index}, accuracy ${Math.round(
                iteration.score.accuracy * 100,
              )}%`}
              title={`Accuracy ${percent(iteration.score.accuracy)} · Cost ${currency(
                iteration.cost.usd,
              )} · ${iteration.filesystemReads.length} reads · ${failures} failures`}
              className={`panel-muted relative flex min-h-48 flex-col justify-between overflow-hidden p-4 text-left transition ${
                isActive
                  ? "ring-1 ring-[var(--accent)]"
                  : "hover:border-[var(--text-secondary)]"
              }`}
              style={{
                transform: isActive ? "scale(1.06)" : undefined,
                boxShadow: isActive ? "0 0 0 1px rgba(34,211,238,0.2)" : "none",
                borderColor: isDip
                  ? "rgba(245, 158, 11, 0.28)"
                  : isConverged
                    ? "rgba(16, 185, 129, 0.24)"
                    : undefined,
                backgroundColor: isDip
                  ? "rgba(245, 158, 11, 0.04)"
                  : isConverged
                    ? "rgba(16, 185, 129, 0.035)"
                    : undefined,
              }}
            >
              <div
                className="absolute inset-x-0 top-0 h-1"
                style={{
                  background: isDip
                    ? "var(--warning)"
                    : isConverged
                      ? "var(--success)"
                      : isActive
                        ? "var(--accent)"
                        : "transparent",
                }}
              />
              <div className="flex items-start justify-between">
                <div>
                  <span className="text-xs uppercase tracking-[0.14em] text-[var(--text-secondary)]">
                    Iter {iteration.index}
                  </span>
                  <p className="mt-1 text-[11px] uppercase tracking-[0.14em] text-[var(--text-secondary)]">
                    {narrative}
                  </p>
                </div>
                <span className="text-xs text-[var(--text-secondary)]">
                  {currency(iteration.cost.usd)}
                </span>
              </div>

              <div className="flex items-end gap-3">
                <div className="flex h-20 w-6 items-end rounded-full bg-black/20 p-1">
                  <div
                    className="w-full rounded-full"
                    style={{
                      height: `${Math.max(10, iteration.score.accuracy * 100)}%`,
                      background: accuracyColor(iteration.score.accuracy),
                    }}
                  />
                </div>
                <div className="space-y-1">
                  <p className="text-lg font-semibold text-[var(--text-primary)]">
                    {percent(iteration.score.accuracy)}
                  </p>
                  <p className="text-xs text-[var(--text-secondary)]">{failures} failures</p>
                </div>
              </div>

              <div className="space-y-2 text-xs text-[var(--text-secondary)]">
                <div className="flex items-center justify-between">
                  <span>{iteration.filesystemReads.length} reads</span>
                  <span
                    className="inline-block h-2.5 w-2.5 rounded-full"
                    style={{
                      background: iteration.cost.usd > 0.06 ? "var(--warning)" : "var(--accent)",
                    }}
                  />
                </div>
                {(isDip || isConverged) && (
                  <p className={isDip ? "text-[var(--warning)]" : "text-[var(--success)]"}>
                    {isDip ? "Over-correction" : "Search found it"}
                  </p>
                )}
              </div>
            </motion.button>
          );
        })}
      </div>
    </section>
  );
}
