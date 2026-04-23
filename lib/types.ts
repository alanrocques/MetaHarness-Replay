export type RunConfig = {
  schema_version: "0.1.0";
  proposer_model: string;
  task_name: string;
  run_id: string;
};

export type TokenBreakdown = {
  input_tokens: number;
  output_tokens: number;
};

export type CostBreakdown = {
  usd: number;
  proposer?: TokenBreakdown & { usd: number };
  target?: TokenBreakdown & { usd: number };
};

export type RunSummary = {
  total_iterations: number;
  best_iteration: number;
  baseline_accuracy: number;
  final_accuracy: number;
  started_at: string;
  finished_at: string;
};

export type FilesystemRead = {
  path: string;
  bytes: number;
  timestamp: string;
  iteration_target: number;
};

export type EvalExample = {
  example_id: string;
  input: string;
  gold_label: string;
  predicted_label: string;
  correct: boolean;
};

export type IterationScore = {
  accuracy: number;
  correct: number;
  total: number;
  input_tokens?: number;
  output_tokens?: number;
  confusion_matrix?: Record<string, Record<string, number>>;
};

export type IterationDetail = {
  index: number;
  harnessCode: string;
  harnessCodeHtml: string;
  reasoning: string;
  filesystemReads: FilesystemRead[];
  evalTrace: EvalExample[];
  score: IterationScore;
  cost: CostBreakdown;
  diffFromPrevHtml: string | null;
  startedAt: string;
  finishedAt: string;
};

export type RunData = {
  config: RunConfig;
  cost: CostBreakdown;
  summary: RunSummary;
  iterations: IterationDetail[];
  classLabels: string[];
};
