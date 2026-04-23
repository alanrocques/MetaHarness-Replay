import runDataJson from "@/data/run.json";
import type {
  CostBreakdown,
  EvalExample,
  FilesystemRead,
  IterationDetail,
  IterationScore,
  RunData,
} from "@/lib/types";

type RawRecord = Record<string, unknown>;

function asRecord(value: unknown): RawRecord {
  return value && typeof value === "object" ? (value as RawRecord) : {};
}

function asNumber(value: unknown, fallback = 0) {
  return typeof value === "number" ? value : fallback;
}

function asString(value: unknown, fallback = "") {
  return typeof value === "string" ? value : fallback;
}

function datasetLabel(dataset: string) {
  if (dataset === "symptom2disease") return "Symptom2Disease";
  if (!dataset) return "Unknown Task";
  return dataset
    .split(/[_-]/g)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function normalizeCost(rawCost: unknown): CostBreakdown {
  const cost = asRecord(rawCost);
  const proposerInput = asNumber(cost.proposer_input_tokens);
  const proposerOutput = asNumber(cost.proposer_output_tokens);
  const targetInput = asNumber(cost.target_input_tokens);
  const targetOutput = asNumber(cost.target_output_tokens);
  const usd = asNumber(cost.usd, asNumber(cost.estimated_usd));

  return {
    usd,
    proposer: {
      usd: asNumber(asRecord(cost.proposer).usd),
      input_tokens: proposerInput || asNumber(asRecord(cost.proposer).input_tokens),
      output_tokens: proposerOutput || asNumber(asRecord(cost.proposer).output_tokens),
    },
    target: {
      usd: asNumber(asRecord(cost.target).usd),
      input_tokens: targetInput || asNumber(asRecord(cost.target).input_tokens),
      output_tokens: targetOutput || asNumber(asRecord(cost.target).output_tokens),
    },
  };
}

function normalizeFilesystemReads(rawReads: unknown): FilesystemRead[] {
  if (!Array.isArray(rawReads)) return [];

  return rawReads.map((item) => {
    const read = asRecord(item);
    const path = asString(read.path);
    const match = path.match(/iterations\/(\d{3})/);

    return {
      path,
      bytes: asNumber(read.bytes, asNumber(read.bytes_read)),
      timestamp: asString(read.timestamp, asString(read.at)).replace(" ", "T"),
      iteration_target: match ? Number(match[1]) : 0,
    };
  });
}

function normalizeEvalTrace(rawTrace: unknown): EvalExample[] {
  if (!Array.isArray(rawTrace)) return [];

  return rawTrace.map((item) => {
    const entry = asRecord(item);
    return {
      example_id: String(entry.example_id ?? ""),
      input: asString(entry.input),
      gold_label: asString(entry.gold_label),
      predicted_label: asString(entry.predicted_label),
      correct: Boolean(entry.correct),
    };
  });
}

function buildConfusionMatrix(evalTrace: EvalExample[]) {
  const matrix: Record<string, Record<string, number>> = {};

  for (const entry of evalTrace) {
    matrix[entry.gold_label] ??= {};
    matrix[entry.gold_label][entry.predicted_label] =
      (matrix[entry.gold_label][entry.predicted_label] ?? 0) + 1;
  }

  return matrix;
}

function normalizeScore(rawScore: unknown, evalTrace: EvalExample[]): IterationScore {
  const score = asRecord(rawScore);
  const total = asNumber(score.total, asNumber(score.n_examples, evalTrace.length));
  const correct = asNumber(score.correct, asNumber(score.n_correct, evalTrace.filter((item) => item.correct).length));

  return {
    accuracy: asNumber(score.accuracy, total > 0 ? correct / total : 0),
    correct,
    total,
    input_tokens: asNumber(score.input_tokens, asNumber(score.total_input_tokens)),
    output_tokens: asNumber(score.output_tokens, asNumber(score.total_output_tokens)),
    confusion_matrix:
      (score.confusion_matrix as Record<string, Record<string, number>> | undefined) ??
      buildConfusionMatrix(evalTrace),
  };
}

function normalizeIterations(rawIterations: unknown): IterationDetail[] {
  if (!Array.isArray(rawIterations)) return [];

  return rawIterations.map((item) => {
    const iteration = asRecord(item);
    const evalTrace = normalizeEvalTrace(iteration.evalTrace ?? iteration.eval_trace);
    const score = normalizeScore(iteration.score, evalTrace);

    return {
      index: asNumber(iteration.index),
      harnessCode: asString(iteration.harnessCode, asString(iteration.harness_code)),
      harnessCodeHtml: asString(iteration.harnessCodeHtml),
      reasoning: asString(iteration.reasoning),
      filesystemReads: normalizeFilesystemReads(iteration.filesystemReads ?? iteration.filesystem_reads),
      evalTrace,
      score,
      cost: normalizeCost(iteration.cost),
      diffFromPrevHtml:
        typeof iteration.diffFromPrevHtml === "string" ? iteration.diffFromPrevHtml : null,
      startedAt: asString(iteration.startedAt, asString(iteration.started_at)),
      finishedAt: asString(iteration.finishedAt, asString(iteration.finished_at)),
    };
  });
}

function distributeTotals(weights: number[], total: number) {
  const safeWeights = weights.map((value) => Math.max(0, value));
  const weightSum = safeWeights.reduce((sum, value) => sum + value, 0);

  if (total <= 0) {
    return safeWeights.map(() => 0);
  }

  if (weightSum === 0) {
    const even = total / Math.max(1, safeWeights.length);
    return safeWeights.map(() => even);
  }

  return safeWeights.map((value) => (value / weightSum) * total);
}

function deriveIterationCosts(iterations: IterationDetail[], totalCost: CostBreakdown) {
  const exactTargetInput = iterations.map((iteration) => iteration.score.input_tokens ?? 0);
  const exactTargetOutput = iterations.map((iteration) => iteration.score.output_tokens ?? 0);

  const proposerInputWeights = iterations.map((iteration, index) => {
    if (index === 0) return 0;
    const bytesRead = iteration.filesystemReads.reduce((sum, read) => sum + read.bytes, 0);
    return bytesRead + iteration.reasoning.length * 2 + iteration.harnessCode.length;
  });

  const proposerOutputWeights = iterations.map((iteration, index) => {
    if (index === 0) return 0;
    return iteration.reasoning.length + iteration.harnessCode.length;
  });

  const proposerInput = distributeTotals(
    proposerInputWeights,
    totalCost.proposer?.input_tokens ?? 0,
  );
  const proposerOutput = distributeTotals(
    proposerOutputWeights,
    totalCost.proposer?.output_tokens ?? 0,
  );

  const targetInput = distributeTotals(exactTargetInput, totalCost.target?.input_tokens ?? 0);
  const targetOutput = distributeTotals(exactTargetOutput, totalCost.target?.output_tokens ?? 0);

  const usdWeights = iterations.map((_, index) =>
    proposerInput[index] + proposerOutput[index] + targetInput[index] + targetOutput[index],
  );
  const usdByIteration = distributeTotals(usdWeights, totalCost.usd);

  return iterations.map((iteration, index) => {
    const proposerTokens = proposerInput[index] + proposerOutput[index];
    const targetTokens = targetInput[index] + targetOutput[index];
    const totalTokens = proposerTokens + targetTokens;
    const proposerUsd = totalTokens > 0 ? (usdByIteration[index] * proposerTokens) / totalTokens : 0;
    const targetUsd = totalTokens > 0 ? (usdByIteration[index] * targetTokens) / totalTokens : 0;

    return {
      ...iteration,
      cost: {
        usd: usdByIteration[index],
        proposer: {
          usd: proposerUsd,
          input_tokens: proposerInput[index],
          output_tokens: proposerOutput[index],
        },
        target: {
          usd: targetUsd,
          input_tokens: targetInput[index],
          output_tokens: targetOutput[index],
        },
      },
    };
  });
}

function normalizeRunData(raw: unknown): RunData {
  const root = asRecord(raw);
  const iterations = normalizeIterations(root.iterations);
  const config = asRecord(root.config);
  const summary = asRecord(root.summary);
  const totalCost = normalizeCost(root.cost);
  const withDerivedCosts =
    iterations.every((iteration) => iteration.cost.usd === 0) && totalCost.usd > 0
      ? deriveIterationCosts(iterations, totalCost)
      : iterations;
  const bestIteration = iterations.reduce(
    (best, iteration) => (iteration.score.accuracy > best.score.accuracy ? iteration : best),
    iterations[0],
  );

  return {
    config: {
      schema_version: "0.1.0",
      proposer_model: asString(config.proposer_model),
      task_name: asString(config.task_name, datasetLabel(asString(config.dataset))),
      run_id: asString(config.run_id),
    },
    cost: {
      ...totalCost,
      usd: totalCost.usd || asNumber(asRecord(root.cost).estimated_usd),
    },
    summary: {
      total_iterations:
        asNumber(summary.total_iterations) ||
        Math.max(0, asNumber(config.iterations, iterations.length - 1)),
      best_iteration: asNumber(summary.best_iteration, bestIteration?.index ?? 0),
      baseline_accuracy: asNumber(summary.baseline_accuracy, withDerivedCosts[0]?.score.accuracy ?? 0),
      final_accuracy: asNumber(summary.final_accuracy, withDerivedCosts.at(-1)?.score.accuracy ?? 0),
      started_at: asString(summary.started_at, asString(config.started_at)),
      finished_at: asString(summary.finished_at, withDerivedCosts.at(-1)?.finishedAt ?? ""),
    },
    iterations: withDerivedCosts,
    classLabels: Array.isArray(root.classLabels)
      ? root.classLabels.map((item) => String(item))
      : Array.from(
          new Set(
            withDerivedCosts.flatMap((iteration) =>
              iteration.evalTrace.flatMap((entry) => [entry.gold_label, entry.predicted_label]),
            ),
          ),
        ).sort(),
  };
}

export const runData = normalizeRunData(runDataJson as unknown);

export function getIteration(index: number) {
  return runData.iterations[Math.max(0, Math.min(index, runData.iterations.length - 1))];
}
