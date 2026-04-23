"use client";

import { cn } from "@/lib/utils";

type Speed = 1 | 2 | 4;

export function PlaybackControls({
  isPlaying,
  onTogglePlay,
  speed,
  onSpeedChange,
}: {
  isPlaying: boolean;
  onTogglePlay: () => void;
  speed: Speed;
  onSpeedChange: (speed: Speed) => void;
}) {
  return (
    <div className="flex items-center gap-2">
      <button
        type="button"
        onClick={onTogglePlay}
        className="rounded-full border border-[var(--border)] bg-[var(--surface-strong)] px-4 py-2 text-sm font-medium text-[var(--text-primary)] transition hover:border-[var(--accent)]"
      >
        {isPlaying ? "Pause" : "Play"}
      </button>
      {[1, 2, 4].map((value) => (
        <button
          key={value}
          type="button"
          onClick={() => onSpeedChange(value as Speed)}
          className={cn(
            "rounded-full border px-3 py-2 text-sm transition",
            speed === value
              ? "border-[var(--accent)] text-[var(--text-primary)]"
              : "border-[var(--border)] bg-[var(--surface-strong)] text-[var(--text-secondary)] hover:text-[var(--text-primary)]",
          )}
          style={speed === value ? { backgroundColor: "rgba(34, 211, 238, 0.1)" } : undefined}
        >
          {value}x
        </button>
      ))}
    </div>
  );
}
