"use client";

import { useState } from "react";
import type { IterationDetail } from "@/lib/types";
import { cn } from "@/lib/utils";
import { CodeView } from "@/app/_components/CodeView";
import { DiffView } from "@/app/_components/DiffView";
import { FailuresTable } from "@/app/_components/FailuresTable";

type Tab = "diff" | "code" | "failures";

export function CodeTabs({ iteration }: { iteration: IterationDetail }) {
  const [tab, setTab] = useState<Tab>("diff");
  const failures = iteration.evalTrace.filter((entry) => !entry.correct);

  return (
    <section className="panel h-full">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.16em] text-[var(--text-secondary)]">Harness Delta</p>
          <h2 className="mt-1 text-2xl font-semibold">The actual code mutation</h2>
          <p className="mt-2 max-w-xl text-sm leading-6 text-[var(--text-secondary)]">
            Compare the harness rewrite directly, then inspect the failures that still remain for this step.
          </p>
        </div>
        <div className="flex items-center gap-2 rounded-full border border-[var(--border)] p-1">
          {[
            ["diff", "Diff from prev"],
            ["code", "Code"],
            ["failures", "Failures"],
          ].map(([value, label]) => (
            <button
              key={value}
              type="button"
              onClick={() => setTab(value as Tab)}
              className={cn(
                "rounded-full px-3 py-1.5 text-sm transition",
                tab === value
                  ? "text-[var(--text-primary)]"
                  : "text-[var(--text-secondary)]",
              )}
              style={tab === value ? { backgroundColor: "rgba(34, 211, 238, 0.1)" } : undefined}
            >
              {label}
            </button>
          ))}
        </div>
      </div>
      {tab === "code" ? (
        <CodeView html={iteration.harnessCodeHtml} raw={iteration.harnessCode} />
      ) : null}
      {tab === "diff" ? <DiffView html={iteration.diffFromPrevHtml} /> : null}
      {tab === "failures" ? <FailuresTable failures={failures} /> : null}
    </section>
  );
}
