# Codex Fast Mode experiment — 2026-08-13

Open `report.html` for the author-facing analysis.

## Contents

- `report.html` — self-contained analysis with embedded summary charts
- `data/experiments.csv` — one row per experimental session
- `data/responses.csv` — every measured model response across all sessions
- `data/config-timeline.csv` — configuration transitions and session start times
- `data/codex-tps-implementation-branches.bundle` — portable Git bundle containing all nine implementation branches
- `data/sessions/` — original per-session exports from codex-tps
- `charts/` — summary and original per-session PNG charts
- `logs/` — copied, unredacted Codex rollout JSONL files
- `manifest.json` — machine-readable experiment metadata
- `BRANCHES.md` — preserved implementation branches and commit IDs
- `SHA256SUMS` — integrity hashes
- `PRIVACY.md` — mandatory pre-publication review warning

All nine sessions used `gpt-5.6-sol` with high reasoning effort and began from codex-tps commit `8a8dac730a740e47157cc231bdd985b911ff1439`.

## Important

The JSONL rollouts are intentionally unredacted and may contain local paths, prompts, source excerpts, and tool output. Read `PRIVACY.md` and manually inspect every log before publishing.
