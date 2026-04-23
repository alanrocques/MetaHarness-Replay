import type { RunData } from "@/lib/types";
import { AccuracyChart } from "@/app/_components/AccuracyChart";
import { CostChart } from "@/app/_components/CostChart";
import { TokensChart } from "@/app/_components/TokensChart";

export function MetricsStrip({
  runData,
  currentIteration,
}: {
  runData: RunData;
  currentIteration: number;
}) {
  let runningTotal = 0;

  const accuracyData = runData.iterations.map((iteration) => ({
    iteration: iteration.index,
    accuracy: iteration.score.accuracy,
    note:
      iteration.index === 1
        ? "over-correction"
        : iteration.index === 11
          ? "converged"
          : "",
  }));

  const costData = runData.iterations.map((iteration) => {
    runningTotal += iteration.cost.usd;
    return {
      iteration: iteration.index,
      proposer: iteration.cost.proposer?.usd ?? 0,
      target: iteration.cost.target?.usd ?? 0,
      runningTotal,
    };
  });

  const tokenData = runData.iterations.map((iteration) => ({
    iteration: iteration.index,
    inputTokens: iteration.cost.proposer?.input_tokens ?? 0,
    outputTokens: iteration.cost.proposer?.output_tokens ?? 0,
  }));

  return (
    <section className="space-y-4">
      <div className="flex flex-col gap-2">
        <p className="text-xs uppercase tracking-[0.16em] text-[var(--text-secondary)]">Run Metrics</p>
        <h2 className="text-2xl font-semibold text-[var(--text-primary)]">
          The search story in one strip
        </h2>
        <p className="max-w-3xl text-sm leading-6 text-[var(--text-secondary)]">
          The dip, the recovery, and the token-heavy memory reads all show up here without changing
          the surrounding context on every scrub.
        </p>
      </div>
      <div className="grid gap-6 xl:grid-cols-3">
        <AccuracyChart data={accuracyData} currentIteration={currentIteration} />
        <CostChart data={costData} />
        <TokensChart data={tokenData} />
      </div>
    </section>
  );
}
