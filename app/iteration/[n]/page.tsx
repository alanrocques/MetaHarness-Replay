import { notFound } from "next/navigation";
import { ReplayPage } from "@/app/_components/ReplayPage";
import { runData } from "@/lib/run-data";

export function generateStaticParams() {
  return runData.iterations.map((iteration) => ({ n: String(iteration.index) }));
}

export default async function IterationPage({
  params,
}: {
  params: Promise<{ n: string }>;
}) {
  const { n } = await params;
  const parsed = Number(n);

  if (!Number.isInteger(parsed) || parsed < 0 || parsed >= runData.iterations.length) {
    notFound();
  }

  return <ReplayPage initialIteration={parsed} />;
}
