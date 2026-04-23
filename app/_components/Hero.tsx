import Link from "next/link";
import type { IterationDetail, RunData } from "@/lib/types";
import { currency, percent } from "@/lib/utils";

function HeroStat({
  label,
  value,
  tone = "neutral",
}: {
  label: string;
  value: string;
  tone?: "neutral" | "warning" | "success";
}) {
  const toneStyles =
    tone === "warning"
      ? {
          borderColor: "rgba(245, 158, 11, 0.35)",
          color: "var(--warning)",
          backgroundColor: "rgba(245, 158, 11, 0.06)",
        }
      : tone === "success"
        ? {
            borderColor: "rgba(16, 185, 129, 0.35)",
            color: "var(--success)",
            backgroundColor: "rgba(16, 185, 129, 0.06)",
          }
        : {
            borderColor: "var(--border)",
            color: "var(--text-primary)",
            backgroundColor: "var(--surface)",
          };

  return (
    <div className="rounded-2xl border p-4" style={toneStyles}>
      <p className="text-[11px] uppercase tracking-[0.16em] text-[var(--text-secondary)]">{label}</p>
      <p className="mt-2 text-2xl font-semibold">{value}</p>
    </div>
  );
}

export function Hero({
  runData,
  currentIteration,
}: {
  runData: RunData;
  currentIteration: IterationDetail;
}) {
  const collapse = runData.iterations[1];
  const converged = runData.iterations[11] ?? runData.iterations.at(-1) ?? currentIteration;

  return (
    <header className="panel space-y-6">
      <div className="grid gap-6 xl:grid-cols-[minmax(0,1.6fr)_minmax(320px,0.9fr)] xl:items-end">
        <div className="space-y-4">
          <p className="text-xs uppercase tracking-[0.22em] text-[var(--text-secondary)]">
            KimiHarness Replay
          </p>
          <div className="space-y-3">
            <h1 className="max-w-5xl text-4xl font-semibold tracking-tight text-[var(--text-primary)] xl:text-5xl">
              Accuracy crashed to {percent(collapse.score.accuracy)} after the first rewrite, then
              recovered to {percent(runData.summary.final_accuracy)} by iteration {converged.index}.
            </h1>
            <p className="max-w-4xl text-base leading-7 text-[var(--text-secondary)] xl:text-lg">
              A Meta-Harness search run on {runData.config.task_name}: 12 iterations,{" "}
              {currency(runData.cost.usd)} total cost, and a readable rule set that stabilizes after an
              early over-correction.
            </p>
          </div>
        </div>

        <div className="rounded-2xl border border-[var(--border)] bg-black/10 p-5">
          <p className="text-[11px] uppercase tracking-[0.18em] text-[var(--text-secondary)]">
            Current Focus
          </p>
          <div className="mt-3 flex items-end justify-between gap-4">
            <div>
              <p className="text-3xl font-semibold text-[var(--text-primary)]">
                Iteration {currentIteration.index}
              </p>
              <p className="mt-1 text-sm text-[var(--text-secondary)]">
                {percent(currentIteration.score.accuracy)} accuracy · {currency(currentIteration.cost.usd)} spent
              </p>
            </div>
            <div className="rounded-full border border-[var(--border)] px-3 py-1 text-xs uppercase tracking-[0.14em] text-[var(--accent)]">
              {runData.config.proposer_model}
            </div>
          </div>
          <p className="mt-4 text-sm leading-6 text-[var(--text-secondary)]">
            Run ID <span className="font-medium text-[var(--text-primary)]">{runData.config.run_id}</span>
          </p>
        </div>
      </div>

      <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
        <HeroStat label="Baseline" value={percent(runData.summary.baseline_accuracy)} />
        <HeroStat label="Iteration 1 Dip" value={percent(collapse.score.accuracy)} tone="warning" />
        <HeroStat
          label="Converged"
          value={`Iter ${converged.index} · ${percent(converged.score.accuracy)}`}
          tone="success"
        />
        <HeroStat label="Total Cost" value={currency(runData.cost.usd)} />
      </div>

      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-sm text-[var(--text-secondary)]">
        <span>12 iterations</span>
        <span>{runData.config.task_name}</span>
        <span>{runData.config.proposer_model} proposer</span>
        <Link
          className="text-[var(--text-primary)] underline decoration-[var(--border)] underline-offset-4"
          href="https://github.com/alanrocques/KimiHarness"
          target="_blank"
          rel="noreferrer"
        >
          Source repo
        </Link>
        <Link
          className="text-[var(--text-primary)] underline decoration-[var(--border)] underline-offset-4"
          href="https://arxiv.org/abs/2603.28052"
          target="_blank"
          rel="noreferrer"
        >
          Paper
        </Link>
      </div>
    </header>
  );
}
