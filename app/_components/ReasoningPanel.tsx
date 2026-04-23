import type { IterationDetail } from "@/lib/types";
import { currency, getIterationNarrative, percent } from "@/lib/utils";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export function ReasoningPanel({ iteration }: { iteration: IterationDetail }) {
  const failures = iteration.evalTrace.filter((entry) => !entry.correct).length;
  const narrative = getIterationNarrative(iteration.index);

  return (
    <section className="panel flex h-full flex-col">
      <div className="mb-5 flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-[var(--text-secondary)]">Iteration Brief</p>
          <h2 className="mt-1 text-2xl font-semibold">What changed and why it mattered</h2>
        </div>
        <div className="rounded-full border border-[var(--border)] px-3 py-1 text-xs uppercase tracking-[0.14em] text-[var(--accent)]">
          {narrative}
        </div>
      </div>
      <div className="mb-5 grid gap-3 sm:grid-cols-3">
        {[
          ["Accuracy", percent(iteration.score.accuracy)],
          ["Failures", String(failures)],
          ["Iteration Cost", currency(iteration.cost.usd)],
        ].map(([label, value]) => (
          <div key={label} className="rounded-2xl border border-[var(--border)] bg-black/10 p-4">
            <p className="text-[11px] uppercase tracking-[0.16em] text-[var(--text-secondary)]">{label}</p>
            <p className="mt-2 text-2xl font-semibold text-[var(--text-primary)]">{value}</p>
          </div>
        ))}
      </div>
      <div className="prose-reasoning max-h-[400px] overflow-y-auto pr-2">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{iteration.reasoning}</ReactMarkdown>
      </div>
    </section>
  );
}
