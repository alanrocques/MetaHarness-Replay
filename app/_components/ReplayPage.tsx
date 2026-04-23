import { ReplayClient } from "@/app/_components/ReplayClient";
import { runData } from "@/lib/run-data";

export function ReplayPage({ initialIteration }: { initialIteration: number }) {
  return <ReplayClient runData={runData} initialIteration={initialIteration} />;
}
