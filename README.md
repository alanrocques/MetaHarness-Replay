# MetaHarness Replay

Interactive replay of the `2026-04-23_17-21-21` KimiHarness run.

## Data setup

Two supported ways to provide the run input:

1. Copy `runs/2026-04-23_17-21-21/` from `alanrocques/KimiHarness` into `data/runs/2026-04-23_17-21-21/`.
2. Clone `alanrocques/KimiHarness` as a submodule under `public/runs-source/` and set `RUN_DIR=public/runs-source/runs/2026-04-23_17-21-21`.

`npm run build` runs `scripts/build-run-data.ts` first. If the real run directory is missing, the script keeps the checked-in demo `data/run.json` so the app remains previewable.

Interactive replay → [harness.xyz](https://harness.xyz)
