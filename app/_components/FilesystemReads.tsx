import type { FilesystemRead } from "@/lib/types";
import { formatRelativeTime } from "@/lib/utils";

export function FilesystemReads({
  reads,
  iterationFinishedAt,
}: {
  reads: FilesystemRead[];
  iterationFinishedAt: string;
}) {
  const groups = new Map<number, FilesystemRead[]>();

  reads.forEach((read) => {
    const bucket = groups.get(read.iteration_target) ?? [];
    bucket.push(read);
    groups.set(read.iteration_target, bucket);
  });

  return (
    <section className="panel flex h-full flex-col">
      <div className="mb-4">
        <p className="text-xs uppercase tracking-[0.16em] text-[var(--text-secondary)]">
          Filesystem Reads
        </p>
        <h2 className="mt-1 text-xl font-semibold">Evidence pulled into memory</h2>
        <p className="mt-2 max-w-xl text-sm leading-6 text-[var(--text-secondary)]">
          The proposer repeatedly revisits earlier traces and harness snapshots. That read pattern is
          the mechanism behind the later recovery.
        </p>
      </div>
      <div className="space-y-3 overflow-y-auto">
        {[...groups.entries()].map(([target, entries]) => (
          <details key={target} className="panel-muted p-4" open>
            <summary className="cursor-pointer list-none text-sm font-medium text-[var(--text-primary)]">
              Read from iter {String(target).padStart(3, "0")}
            </summary>
            <div className="mt-3 space-y-2">
              {entries.map((entry) => (
                <div
                  key={`${entry.path}-${entry.timestamp}`}
                  className="grid grid-cols-[1fr_auto_auto] gap-3 text-sm text-[var(--text-secondary)]"
                >
                  <span className="truncate font-medium text-[var(--text-primary)]">{entry.path}</span>
                  <span>{entry.bytes.toLocaleString()} B</span>
                  <span>{formatRelativeTime(entry.timestamp, iterationFinishedAt)}</span>
                </div>
              ))}
            </div>
          </details>
        ))}
      </div>
    </section>
  );
}
