"use client";

import { useEffect, useMemo, useState } from "react";

type Speed = 1 | 2 | 4;

export function useRunState(totalIterations: number, initialIteration: number) {
  const safeInitial = Math.max(0, Math.min(initialIteration, totalIterations - 1));
  const [currentIteration, setCurrentIteration] = useState(safeInitial);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speed, setSpeed] = useState<Speed>(1);

  useEffect(() => {
    setCurrentIteration(safeInitial);
  }, [safeInitial]);

  useEffect(() => {
    if (!isPlaying) return;

    const intervalMs = 3000 / speed;
    const timer = window.setInterval(() => {
      setCurrentIteration((prev) => {
        if (prev >= totalIterations - 1) {
          setIsPlaying(false);
          return prev;
        }
        return prev + 1;
      });
    }, intervalMs);

    return () => window.clearInterval(timer);
  }, [isPlaying, speed, totalIterations]);

  const api = useMemo(
    () => ({
      currentIteration,
      setCurrentIteration,
      isPlaying,
      setIsPlaying,
      speed,
      setSpeed,
    }),
    [currentIteration, isPlaying, speed],
  );

  return api;
}
