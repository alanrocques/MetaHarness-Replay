export function DiffView({ html }: { html: string | null }) {
  if (!html) {
    return (
      <div className="rounded-xl border border-dashed border-[var(--border)] p-8 text-sm text-[var(--text-secondary)]">
        Starting point — no diff.
      </div>
    );
  }

  return (
    <div className="max-h-[420px] overflow-auto rounded-xl border border-[var(--border)] bg-black/20 p-4">
      <div dangerouslySetInnerHTML={{ __html: html }} />
    </div>
  );
}
