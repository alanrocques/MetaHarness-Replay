import { access, mkdir, readFile, readdir, writeFile } from "node:fs/promises";
import { constants } from "node:fs";
import { join } from "node:path";
import { createTwoFilesPatch } from "diff";
import { createHighlighter } from "shiki";
import type {
  CostBreakdown,
  EvalExample,
  FilesystemRead,
  IterationDetail,
  RunData,
} from "../lib/types";

const RUN_DIR = process.env.RUN_DIR ?? "data/runs/2026-04-23_17-21-21";
const OUT = "data/run.json";
const SCHEMA_VERSION = "0.1.0";

async function exists(path: string) {
  try {
    await access(path, constants.F_OK);
    return true;
  } catch {
    return false;
  }
}

async function loadJson<T>(path: string) {
  return JSON.parse(await readFile(path, "utf8")) as T;
}

async function loadJsonLines<T>(path: string) {
  const raw = await readFile(path, "utf8");
  return raw
    .split("\n")
    .filter(Boolean)
    .map((line) => JSON.parse(line) as T);
}

async function generateRunFromSource(runDir: string): Promise<RunData> {
  const config = await loadJson<RunData["config"]>(join(runDir, "config.json"));
  if (config.schema_version !== SCHEMA_VERSION) {
    throw new Error(`Unsupported schema_version ${config.schema_version}`);
  }

  const [cost, summary] = await Promise.all([
    loadJson<RunData["cost"]>(join(runDir, "cost.json")),
    loadJson<RunData["summary"]>(join(runDir, "summary.json")),
  ]);

  const highlighter = await createHighlighter({
    themes: ["github-dark-default"],
    langs: ["python", "diff"],
  });

  const iterationDir = join(runDir, "iterations");
  const iterationNames = (await readdir(iterationDir)).sort();
  const iterations: IterationDetail[] = [];
  const labels = new Set<string>();
  let previousHarness = "";

  for (const name of iterationNames) {
    const dir = join(iterationDir, name);
    const [harnessCode, reasoning, score, filesystemReads, evalTrace] = await Promise.all([
      readFile(join(dir, "harness.py"), "utf8"),
      readFile(join(dir, "reasoning.md"), "utf8"),
      loadJson<IterationDetail["score"]>(join(dir, "score.json")),
      loadJsonLines<FilesystemRead>(join(dir, "filesystem_reads.jsonl")),
      loadJsonLines<EvalExample>(join(dir, "eval_trace.jsonl")),
    ]);

    evalTrace.forEach((entry) => {
      labels.add(entry.gold_label);
      labels.add(entry.predicted_label);
    });

    const harnessCodeHtml = highlighter.codeToHtml(harnessCode, {
      lang: "python",
      theme: "github-dark-default",
    });

    const diffFromPrevHtml = previousHarness
      ? highlighter.codeToHtml(
          createTwoFilesPatch("prev.py", "curr.py", previousHarness, harnessCode),
          {
            lang: "diff",
            theme: "github-dark-default",
          },
        )
      : null;

    const iterationCost = extractIterationCost(cost, Number(name));
    const startedAt = filesystemReads[0]?.timestamp ?? summary.started_at;
    const finishedAt = filesystemReads.at(-1)?.timestamp ?? summary.finished_at;

    iterations.push({
      index: Number(name),
      harnessCode,
      harnessCodeHtml,
      reasoning,
      filesystemReads,
      evalTrace,
      score,
      cost: iterationCost,
      diffFromPrevHtml,
      startedAt,
      finishedAt,
    });

    previousHarness = harnessCode;
  }

  return {
    config,
    cost,
    summary,
    iterations,
    classLabels: [...labels].sort(),
  };
}

function extractIterationCost(cost: CostBreakdown & { iterations?: Record<string, CostBreakdown> }, index: number) {
  const keyed = cost.iterations?.[String(index).padStart(3, "0")] ?? cost.iterations?.[String(index)];
  return (
    keyed ?? {
      usd: 0,
      proposer: { usd: 0, input_tokens: 0, output_tokens: 0 },
      target: { usd: 0, input_tokens: 0, output_tokens: 0 },
    }
  );
}

async function main() {
  await mkdir("data", { recursive: true });

  if (!(await exists(RUN_DIR))) {
    if (await exists(OUT)) {
      console.warn(`Run directory ${RUN_DIR} not found; keeping existing ${OUT}`);
      return;
    }

    throw new Error(`Run directory ${RUN_DIR} not found and ${OUT} does not exist`);
  }

  const runData = await generateRunFromSource(RUN_DIR);
  await writeFile(OUT, JSON.stringify(runData, null, 2));
  console.log(`Wrote ${OUT} (${runData.iterations.length} iterations)`);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
