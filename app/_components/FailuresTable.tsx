"use client";

import { useMemo, useState } from "react";
import type { EvalExample } from "@/lib/types";

type SortKey = "example_id" | "gold_label" | "predicted_label";

export function FailuresTable({ failures }: { failures: EvalExample[] }) {
  const [sortKey, setSortKey] = useState<SortKey>("example_id");
  const [ascending, setAscending] = useState(true);

  const sorted = useMemo(() => {
    return [...failures].sort((left, right) => {
      const lhs = left[sortKey];
      const rhs = right[sortKey];
      return ascending ? lhs.localeCompare(rhs) : rhs.localeCompare(lhs);
    });
  }, [ascending, failures, sortKey]);

  function toggleSort(nextKey: SortKey) {
    if (sortKey === nextKey) {
      setAscending((value) => !value);
      return;
    }
    setSortKey(nextKey);
    setAscending(true);
  }

  if (failures.length === 0) {
    return (
      <div
        className="rounded-xl border border-dashed p-8 text-center"
        style={{
          borderColor: "rgba(16, 185, 129, 0.4)",
          backgroundColor: "rgba(16, 185, 129, 0.05)",
        }}
      >
        <p className="text-lg font-semibold text-[var(--text-primary)]">No failures. The search found it.</p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-xl border border-[var(--border)]">
      <table className="min-w-full divide-y divide-[var(--border)] text-sm">
        <thead className="bg-black/10">
          <tr>
            {[
              ["example_id", "Example"],
              ["gold_label", "Gold"],
              ["predicted_label", "Predicted"],
            ].map(([key, label]) => (
              <th key={key} className="px-4 py-3 text-left font-medium text-[var(--text-secondary)]">
                <button type="button" onClick={() => toggleSort(key as SortKey)} className="cursor-pointer">
                  {label}
                </button>
              </th>
            ))}
            <th className="px-4 py-3 text-left font-medium text-[var(--text-secondary)]">Input</th>
          </tr>
        </thead>
        <tbody>
          {sorted.map((failure) => (
            <tr key={failure.example_id} className="border-t border-[var(--border)]">
              <td className="px-4 py-3 font-medium text-[var(--text-primary)]">{failure.example_id}</td>
              <td className="px-4 py-3 text-[var(--text-secondary)]">{failure.gold_label}</td>
              <td className="px-4 py-3 text-[var(--text-secondary)]">{failure.predicted_label}</td>
              <td className="px-4 py-3 text-[var(--text-secondary)]" title={failure.input}>
                {failure.input.length > 80 ? `${failure.input.slice(0, 80)}…` : failure.input}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
