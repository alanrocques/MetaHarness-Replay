"use client";

import { useEffect } from "react";
import dynamic from "next/dynamic";
import { usePathname, useRouter } from "next/navigation";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import type { RunData } from "@/lib/types";
import { useRunState } from "@/lib/hooks";
import { Hero } from "@/app/_components/Hero";
import { TimelineScrubber } from "@/app/_components/TimelineScrubber";
import { ReasoningPanel } from "@/app/_components/ReasoningPanel";
import { FilesystemReads } from "@/app/_components/FilesystemReads";
import { CodeTabs } from "@/app/_components/CodeTabs";
import { MetricsStrip } from "@/app/_components/MetricsStrip";

const ConfusionMatrixPair = dynamic(
  () => import("@/app/_components/ConfusionMatrixPair").then((module) => module.ConfusionMatrixPair),
  { ssr: false },
);

export function ReplayClient({
  runData,
  initialIteration,
}: {
  runData: RunData;
  initialIteration: number;
}) {
  const { currentIteration, setCurrentIteration, isPlaying, setIsPlaying, speed, setSpeed } =
    useRunState(runData.iterations.length, initialIteration);
  const router = useRouter();
  const pathname = usePathname();
  const reduceMotion = useReducedMotion();
  const iteration = runData.iterations[currentIteration];

  useEffect(() => {
    function onKeyDown(event: KeyboardEvent) {
      if (
        event.target instanceof HTMLElement &&
        ["INPUT", "TEXTAREA", "SELECT"].includes(event.target.tagName)
      ) {
        return;
      }

      if (event.key === "ArrowLeft") {
        setCurrentIteration((value) => Math.max(0, value - 1));
      } else if (event.key === "ArrowRight") {
        setCurrentIteration((value) => Math.min(runData.iterations.length - 1, value + 1));
      } else if (event.key === " ") {
        event.preventDefault();
        if (!reduceMotion) setIsPlaying((value) => !value);
      } else if (/^\d$/.test(event.key)) {
        setCurrentIteration(Math.min(Number(event.key), runData.iterations.length - 1));
      }
    }

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [reduceMotion, runData.iterations.length, setCurrentIteration, setIsPlaying]);

  useEffect(() => {
    if (reduceMotion && isPlaying) {
      setIsPlaying(false);
    }
  }, [isPlaying, reduceMotion, setIsPlaying]);

  useEffect(() => {
    const nextPath = currentIteration === 0 ? "/" : `/iteration/${currentIteration}`;
    if (pathname !== nextPath) {
      if (isPlaying) {
        router.replace(nextPath, { scroll: false });
      } else {
        router.push(nextPath, { scroll: false });
      }
    }
  }, [currentIteration, isPlaying, pathname, router]);

  return (
    <main className="mx-auto flex min-h-screen max-w-[1500px] flex-col gap-6 px-4 py-6 md:px-6 xl:px-8">
      <Hero runData={runData} currentIteration={iteration} />
      <TimelineScrubber
        iterations={runData.iterations}
        currentIteration={currentIteration}
        onSelect={setCurrentIteration}
        isPlaying={isPlaying}
        onTogglePlay={() => setIsPlaying((value) => !value)}
        speed={speed}
        onSpeedChange={setSpeed}
      />

      <AnimatePresence mode="wait">
        <motion.div
          key={iteration.index}
          initial={reduceMotion ? false : { opacity: 0.75 }}
          animate={{ opacity: 1 }}
          exit={reduceMotion ? {} : { opacity: 0.85 }}
          transition={{ duration: 0.4 }}
          className="grid gap-6 xl:grid-cols-[minmax(0,0.95fr)_minmax(0,1.45fr)]"
        >
          <div className="grid gap-6">
            <ReasoningPanel iteration={iteration} />
            <FilesystemReads
              reads={iteration.filesystemReads}
              iterationFinishedAt={iteration.finishedAt}
            />
          </div>
          <CodeTabs iteration={iteration} />
        </motion.div>
      </AnimatePresence>

      <MetricsStrip runData={runData} currentIteration={currentIteration} />
      <ConfusionMatrixPair
        baseline={runData.iterations[0]}
        current={iteration}
        classLabels={runData.classLabels}
      />
    </main>
  );
}
