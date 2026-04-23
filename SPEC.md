# MetaHarness Replay — Build Specification

**You are building an interactive web replay of a Meta-Harness search run.** The data comes from [alanrocques/KimiHarness](https://github.com/alanrocques/KimiHarness), a budget reproduction of the Meta-Harness paper ([arXiv:2603.28052](https://arxiv.org/abs/2603.28052)). The target run (`2026-04-23_17-21-21`) drove Symptom2Disease classification accuracy from **0.69 → 1.00 over 12 iterations for $0.73**, with a dramatic over-correction dip at iteration 1 (0.69 → 0.28 → recovery). That arc is the narrative the UI must render compellingly.

Read this entire document before writing code. Priority: **narrative clarity → data fidelity → visual polish → extra interactivity**.

---

## 0. Why this project exists

Portfolio-first. The KimiHarness repo has the data and a Jupyter notebook. This project is the **public, interactive, linkable artifact** — a URL on a resume that shows the Meta-Harness paradigm in motion. It must be load-in-15-seconds compelling to a recruiter who will not read the README.

## 1. Stack and deployment

- **Next.js 15** with App Router, React 19, TypeScript strict mode.
- **Tailwind CSS v4** for styling.
- **D3 v7** for the timeline and confusion matrix; **Recharts** for simpler line/bar charts. (D3 for the stuff that needs fine control; Recharts where a default chart is fine.)
- **shiki** for server-side syntax highlighting of harness source code (fast, no runtime JS needed for a diff view).
- **diff** (npm: `diff`) for generating line-level diffs between consecutive harnesses.
- **Framer Motion** for scrub animations and timeline transitions.
- **next-themes** only if we add a light-mode toggle later; start dark-only.
- Deploy target: **Vercel**. The site is fully static once built (`output: 'export'` in `next.config.ts`) — API routes are not needed because data is bundled at build time.

No database. No runtime data fetching. The run data is a set of JSON/text files checked into the repo.

## 2. Data source and loading strategy

The KimiHarness repo stores the run under `runs/2026-04-23_17-21-21/` with this structure:

```
runs/2026-04-23_17-21-21/
├── config.json
├── cost.json
├── summary.json
└── iterations/
    ├── 000/
    │   ├── harness.py
    │   ├── reasoning.md
    │   ├── filesystem_reads.jsonl
    │   ├── eval_trace.jsonl
    │   └── score.json
    ├── 001/...
    └── 012/
```

**Build-time pipeline:**

1. User clones KimiHarness as a git submodule under `public/runs-source/` — OR — copies the single `runs/2026-04-23_17-21-21/` directory to `data/runs/` in this project. Document both options; prefer submodule for reproducibility.
2. A Node build script at `scripts/build-run-data.ts` walks the run directory and produces a single `data/run.json` that the app imports. Bundling one compact JSON file keeps the static export small and avoids dozens of `fetch` calls at runtime.
3. The script also generates per-iteration diff HTML via `shiki` + the `diff` package, so the diff view is pure HTML with no client-side highlighting cost.

**Build script output schema** (`data/run.json`):

```typescript
type RunData = {
  config: RunConfig;
  cost: CostBreakdown;
  summary: RunSummary;
  iterations: IterationDetail[];
  classLabels: string[];  // derived from eval_trace
};

type IterationDetail = {
  index: number;
  harnessCode: string;           // raw python
  harnessCodeHtml: string;       // shiki-highlighted HTML
  reasoning: string;             // raw markdown
  filesystemReads: FilesystemRead[];
  evalTrace: EvalExample[];
  score: IterationScore;
  cost: CostBreakdown;           // just this iteration
  diffFromPrevHtml: string | null;  // shiki-rendered unified diff, null for iteration 0
  startedAt: string;
  finishedAt: string;
};
```

The source-of-truth types are defined in the KimiHarness repo's `src/mini_meta_harness/types.py`. Mirror them in `lib/types.ts`. If the build script encounters a schema_version it doesn't recognize, fail loudly.

## 3. Page and route structure

Single-page app. App Router, but with one main route.

```
app/
├── layout.tsx              # Root layout, dark bg, font, metadata
├── page.tsx                # The whole experience
├── iteration/[n]/page.tsx  # Deep-link to a specific iteration (same UI, different initial state)
├── globals.css
└── opengraph-image.tsx     # Generated OG image for social sharing
```

The `/iteration/[n]` route renders the same component tree as `/` but with `initialIteration = n`. This makes iteration 11 shareable as a URL: `metaharness-replay.vercel.app/iteration/11`.

## 4. Layout (desktop-first, ≥1280px)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  Header: title, run id, total cost, "about" link                            │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  [1] Timeline scrubber — full width, ~100px tall                             │
│      horizontal strip of iteration cards, current one highlighted,           │
│      accuracy bar chart overlaid, Play/Pause/speed buttons on left           │
│                                                                              │
├──────────────────────────┬──────────────────────────────────────────────────┤
│                          │                                                   │
│  [2] Left column         │  [3] Right column                                 │
│      - Reasoning (md)    │      - Code/Diff tabs                             │
│      - Filesystem reads  │      - Eval failures (for this iter)              │
│                          │                                                   │
│      ~40% width          │      ~60% width                                   │
│                          │                                                   │
├──────────────────────────┴──────────────────────────────────────────────────┤
│  [4] Metrics strip: accuracy-over-time + cost-per-iteration + tokens         │
│      3 Recharts panels side-by-side                                          │
├─────────────────────────────────────────────────────────────────────────────┤
│  [5] Confusion matrix comparison: baseline vs current iteration              │
│      Two D3 matrices side by side, diff highlighting                         │
└─────────────────────────────────────────────────────────────────────────────┘
```

Mobile (<768px): sections stack vertically. Timeline scrubber becomes vertical. Confusion matrices stack. Diff view becomes single-column (current only, no side-by-side).

## 5. The five views in detail

### 5.1 Timeline scrubber (section [1])

This is the primary control. It must feel good to use.

- 13 cards in a horizontal strip (iter 0 through 12), each ~80px wide.
- Each card shows: iteration number, accuracy as a colored vertical bar (height = accuracy, color = green/yellow/red), and a small dot indicating cost.
- Current iteration has an accent ring, larger scale (1.1x), and a subtle glow.
- Hover on a card: tooltip with accuracy, cost, # files read, # failures.
- Click a card: navigates to `/iteration/N` with a smooth scroll-free transition (Next.js `router.push`, then update internal state).
- Play button on the left: auto-advances iterations every 3 seconds. Speed toggle: 1x, 2x, 4x. Pause button replaces play while playing.
- Keyboard: `←` and `→` step iterations, `space` toggles play, `0..9` jump to that iteration.

**Visual reference for the story:** iteration 0 should look moderate (green-ish, 0.69), iteration 1 should look alarming (red, 0.28) — that drop is the hook. The UI should make the user go "wait, it got worse?" so they're motivated to read the reasoning.

### 5.2 Reasoning + filesystem reads (section [2])

- **Reasoning panel** (top): renders `reasoning.md` with `react-markdown` + `remark-gfm`. Typography: generous line-height, monospace for code inline, markdown `##` headings styled as small-caps dividers. Max ~400px tall, scroll inside.
- **Filesystem reads panel** (bottom): a compact list, one row per `FilesystemRead`:
  ```
  iter 005/eval_trace.jsonl          8,421 B   2s ago
  iter 005/harness.py                  986 B   1s ago
  iter 008/reasoning.md              2,104 B   just now
  ```
  Group by `iteration_target` — reads from iter 5 grouped under a collapsible "Read from iter 005" header. This makes the "proposer read failures from the best prior iteration" story visible at a glance.

### 5.3 Code and diff (section [3])

Tabs: `Code` | `Diff from prev` | `Failures` (default: Diff).

- **Code tab**: full `harness.py` source, shiki-highlighted at build time. Python. Line numbers. Copy button in the top right.
- **Diff tab**: unified diff against the previous iteration's harness, rendered as shiki-highlighted HTML with additions green and removals red. For iteration 0 (no previous), show a note: "Starting point — no diff."
- **Failures tab**: a table of the `evalTrace` entries where `correct === false`. Columns: example id, input (truncated to 80 chars + hover tooltip for full), gold label, predicted label. Sortable by column. Small — there are between 0 and 31 failures depending on iteration.

For iteration 11 specifically, the failures tab should be empty (accuracy = 1.00) — show a celebratory empty state: "🎯 No failures. The search found it."

### 5.4 Metrics strip (section [4])

Three charts in a row, each ~300px tall. All using Recharts.

1. **Accuracy over time**: line chart, x = iteration, y = accuracy. Dot for current iteration enlarged. Annotate the two notable points: iteration 1 dip ("over-correction") and iteration 11 peak ("converged").
2. **Cost per iteration**: stacked bar, proposer vs target tokens, x = iteration, y = USD. Running total shown as a secondary line. Total at end: $0.73.
3. **Tokens in/out**: grouped bar, input vs output tokens per iteration, for the proposer only. This makes the "raw traces as memory" insight visible — long tokens-in bars when the proposer is reading failure traces.

### 5.5 Confusion matrices (section [5])

Two D3 confusion matrices side by side:

- **Left: baseline (iteration 0)** — always fixed.
- **Right: current iteration** — updates as user scrubs.

Layout: square, ~24 disease class labels on x and y. Each cell's opacity = log(count+1). On hover: tooltip with count and label pair. Cells that changed from baseline are outlined: green outline if correct predictions increased, red if regressed.

For iteration 11, the right matrix should be a clean diagonal — that's the visual "mic drop."

If the class set is too large for readable labels, group to top 10 + "other" for display only; compute on the full set.

## 6. Playback mode

When the play button is pressed, the app auto-advances every 3 seconds (configurable via speed toggle). On each advance:

- Timeline card transition: scale + glow animates to the new current card.
- Sections 2, 3, 5 fade-crossfade to new content (Framer Motion, 400ms).
- Section 4 does NOT crossfade — the charts keep their full context and just highlight the new current-iteration point.
- URL updates via `router.replace` (not `push`) so back-button isn't polluted with every auto-step.

## 7. Visual design

Dark mode only. Palette:

- Background: `#0a0a0b` (almost black, slight blue tint)
- Surface: `#131315`
- Border: `#27272a`
- Text primary: `#fafafa`
- Text secondary: `#a1a1aa`
- Accent: `#22d3ee` (cyan) — used sparingly for active timeline card, primary button
- Success (accuracy up / additions): `#10b981`
- Warning (accuracy dip): `#f59e0b`
- Error (regressions / removals): `#ef4444`

Typography:

- UI: Inter variable from `next/font/google`.
- Code: JetBrains Mono variable.
- No serif anywhere.
- Scale: 14px base, 12px for dense metadata, 18px/24px/32px for section headers.

Spacing: use Tailwind's default scale. Panels get `rounded-xl border border-border bg-surface p-6`. Charts get ample padding.

No shadows. No gradients. Flat, sharp, research-tool aesthetic. Reference: the Anthropic engineering blog, the OpenAI research pages, Distill.pub.

## 8. Top-of-page hero

Above the timeline, a ~60px-tall hero strip with:

```
  KimiHarness Replay
  12 iterations · Symptom2Disease · 0.69 → 1.00 accuracy · $0.73 total · Kimi K2.6 proposer
```

That sentence is the entire pitch. Must be visible above the fold on a 1366×768 laptop.

Below the stats, one-line link: `Source: github.com/alanrocques/KimiHarness · Paper: arXiv:2603.28052`.

## 9. SEO and shareability

- `<title>`: "KimiHarness Replay — Meta-Harness search visualized"
- Meta description: the hero sentence.
- Open Graph image: generated via `app/opengraph-image.tsx` using Next's ImageResponse API. Content: the accuracy-over-iterations line chart on a dark background with the title and "0.69 → 1.00 in 12 iterations" overlaid.
- Twitter card: `summary_large_image`.

This matters. A link that renders a rich preview on Twitter/LinkedIn gets 3x more clicks.

## 10. Performance targets

- Largest Contentful Paint: < 1.5s on a cold cache over 4G.
- Total JS shipped: < 200KB gzipped.
- No layout shift once loaded (CLS < 0.05).
- All code highlighting and diffs are computed at build time — zero client-side shiki.
- Use `next/dynamic` with `ssr: false` only for D3 components that touch the DOM.

## 11. Component architecture

```
app/
├── page.tsx                         # orchestrates state, renders sections
├── iteration/[n]/page.tsx
└── _components/
    ├── Hero.tsx
    ├── TimelineScrubber.tsx         # section [1]
    ├── PlaybackControls.tsx         # play/pause/speed (inside scrubber)
    ├── ReasoningPanel.tsx           # section [2] top
    ├── FilesystemReads.tsx          # section [2] bottom
    ├── CodeTabs.tsx                 # section [3] container
    ├── CodeView.tsx
    ├── DiffView.tsx
    ├── FailuresTable.tsx
    ├── MetricsStrip.tsx             # section [4] container
    ├── AccuracyChart.tsx
    ├── CostChart.tsx
    ├── TokensChart.tsx
    └── ConfusionMatrixPair.tsx      # section [5]

lib/
├── types.ts                         # mirrors KimiHarness types.py
├── run-data.ts                      # import data/run.json, export typed
└── diff.ts                          # small utility wrapping `diff`

scripts/
└── build-run-data.ts                # walks runs/ dir, outputs data/run.json
```

State management: a single `useRunState` hook in `lib/hooks.ts` owning `{currentIteration, isPlaying, speed}`. Children read via props; no context needed at this scale.

## 12. Build-data script

`scripts/build-run-data.ts`:

```typescript
// Run this as part of `next build`. Add to package.json:
//   "prebuild": "tsx scripts/build-run-data.ts"

import { readFile, readdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { createHighlighter } from "shiki";
import { createTwoFilesPatch } from "diff";

const RUN_DIR = process.env.RUN_DIR ?? "data/runs/2026-04-23_17-21-21";
const OUT = "data/run.json";

async function main() {
  const highlighter = await createHighlighter({
    themes: ["github-dark-default"],
    langs: ["python", "diff"],
  });

  const iterDir = join(RUN_DIR, "iterations");
  const iterNames = (await readdir(iterDir)).sort();

  const iterations: IterationDetail[] = [];
  let prevHarnessCode = "";

  for (const name of iterNames) {
    const dir = join(iterDir, name);
    const harnessCode = await readFile(join(dir, "harness.py"), "utf8");
    const reasoning = await readFile(join(dir, "reasoning.md"), "utf8");
    const score = JSON.parse(await readFile(join(dir, "score.json"), "utf8"));
    const filesystemReads = (await readFile(join(dir, "filesystem_reads.jsonl"), "utf8"))
      .split("\n").filter(Boolean).map((line) => JSON.parse(line));
    const evalTrace = (await readFile(join(dir, "eval_trace.jsonl"), "utf8"))
      .split("\n").filter(Boolean).map((line) => JSON.parse(line));

    const harnessCodeHtml = highlighter.codeToHtml(harnessCode, { lang: "python", theme: "github-dark-default" });

    let diffFromPrevHtml: string | null = null;
    if (prevHarnessCode) {
      const patch = createTwoFilesPatch("prev.py", "curr.py", prevHarnessCode, harnessCode);
      diffFromPrevHtml = highlighter.codeToHtml(patch, { lang: "diff", theme: "github-dark-default" });
    }

    iterations.push({
      index: Number(name),
      harnessCode, harnessCodeHtml, reasoning,
      filesystemReads, evalTrace, score,
      diffFromPrevHtml,
      // cost + timestamps: compute from score.json or separate cost.json
    });
    prevHarnessCode = harnessCode;
  }

  const config = JSON.parse(await readFile(join(RUN_DIR, "config.json"), "utf8"));
  const cost = JSON.parse(await readFile(join(RUN_DIR, "cost.json"), "utf8"));
  const summary = JSON.parse(await readFile(join(RUN_DIR, "summary.json"), "utf8"));

  const classLabels = Array.from(new Set(iterations.flatMap((it) => it.evalTrace.map((e) => e.gold_label)))).sort();

  const runData = { config, cost, summary, iterations, classLabels };
  await writeFile(OUT, JSON.stringify(runData));
  console.log(`Wrote ${OUT} (${iterations.length} iterations)`);
}

main().catch((err) => { console.error(err); process.exit(1); });
```

The actual script is longer — fill in the cost/timestamp extraction to match whatever `summary.json` has. Validate `config.schema_version === "0.1.0"` and fail if not.

## 13. Accessibility

- All interactive elements reachable by keyboard; tab order matches visual order.
- Timeline cards have `aria-label="Iteration N, accuracy X%"`.
- Charts have visually-hidden data tables as fallback (Recharts supports this via `accessibilityLayer`).
- Color is never the only signal — iteration cards also show the numeric iteration index.
- `prefers-reduced-motion` disables auto-play animation.

## 14. Things to deliberately NOT build in v1

- **Light mode.** Dark-only, ship faster.
- **Upload your own run.** Single hardcoded run. Mention in README that the data format is documented and others can rebuild with `RUN_DIR=... npm run build`.
- **Comparison of two runs side-by-side.** Tempting. Skip.
- **Backend / database.** Static export only.
- **Authentication, analytics beyond a single Plausible or Vercel Analytics script.**

Each of these can be a v2 PR after the site is deployed and on your resume.

## 15. Build order

1. `create-next-app` with TypeScript, Tailwind, App Router.
2. Add the KimiHarness repo as a submodule under `data/runs-source/` — OR — copy `2026-04-23_17-21-21/` into `data/runs/`. Go with copy for first pass; submodule is a follow-up.
3. Write `lib/types.ts` mirroring the Python pydantic models.
4. Write `scripts/build-run-data.ts` and wire it into `prebuild`. Verify `data/run.json` is well-formed.
5. Build the **timeline scrubber** first with mock state. This is the most novel UI piece — prove it works before anything else.
6. Wire up `useRunState` hook and the iteration detail panels (reasoning, code, failures).
7. Add diff view and filesystem reads list.
8. Add the metrics strip (three Recharts panels).
9. Add confusion matrices.
10. Build the hero.
11. Playback + keyboard shortcuts.
12. OpenGraph image.
13. Deploy to Vercel. Buy a domain if you want (`kimiharness-replay.com`), optional.
14. Polish pass: check mobile, check Lighthouse, check how it looks in a tweet preview.

## 16. First-pass success criteria

Before calling v1 done, verify:

- [ ] A stranger with no context, given the URL, can understand what happened in < 60 seconds.
- [ ] The iteration-1 accuracy drop is visible within 5 seconds of landing.
- [ ] The harness code for iteration 11 is readable and clearly shows the post-correction rules.
- [ ] Lighthouse: Performance ≥ 95, Accessibility ≥ 95, Best Practices ≥ 95.
- [ ] OpenGraph image renders correctly when pasted into Twitter/LinkedIn preview tool.
- [ ] The URL `/iteration/11` loads directly with iteration 11 pre-selected.
- [ ] Keyboard arrows work on the timeline.
- [ ] Play button auto-advances through the run and pauses cleanly at iteration 12.

## 17. After v1 ships

In the KimiHarness README, add a link at the top: "▶ [Interactive replay](https://...)". That cross-link is how both projects amplify each other in a portfolio review.

Also write a short blog post or Twitter thread about the visualizer — the accuracy-over-iterations story is inherently shareable, and the paper being three weeks old means there's zero competition on this keyword right now.

---

**End of spec.** Start at step 15.1.