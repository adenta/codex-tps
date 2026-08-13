# Preserved experiment branches

Each branch is one independent implementation of the same benchmark task, committed directly from its original worktree. All branches start from `8a8dac730a740e47157cc231bdd985b911ff1439`.

| Condition | Branch | Commit |
|---|---|---|
| Stock Desktop + API key + service_tier=fast | [`experiments/desktop-api-stock-tier-only`](https://github.com/adenta/codex-tps/tree/experiments/desktop-api-stock-tier-only) | `94614f9` |
| Green Desktop + API key + forced Fast UI state | [`experiments/desktop-api-green-forced-fast`](https://github.com/adenta/codex-tps/tree/experiments/desktop-api-green-forced-fast) | `06bce80` |
| Stock Desktop + API key + tier + fast_mode feature | [`experiments/desktop-api-stock-tier-and-feature`](https://github.com/adenta/codex-tps/tree/experiments/desktop-api-stock-tier-and-feature) | `0892692` |
| Stock Desktop + API key + fast_mode feature only | [`experiments/desktop-api-stock-feature-only`](https://github.com/adenta/codex-tps/tree/experiments/desktop-api-stock-feature-only) | `8fad4a2` |
| Stock Desktop + API key + no Fast settings | [`experiments/desktop-api-stock-baseline`](https://github.com/adenta/codex-tps/tree/experiments/desktop-api-stock-baseline) | `18f0bee` |
| CLI + API key + Standard | [`experiments/cli-api-standard`](https://github.com/adenta/codex-tps/tree/experiments/cli-api-standard) | `ddd45fa` |
| CLI + API key + Fast | [`experiments/cli-api-fast`](https://github.com/adenta/codex-tps/tree/experiments/cli-api-fast) | `ef71502` |
| Desktop + ChatGPT account + Standard | [`experiments/desktop-chatgpt-standard`](https://github.com/adenta/codex-tps/tree/experiments/desktop-chatgpt-standard) | `8dbb45a` |
| Desktop + ChatGPT account + Fast/Priority | [`experiments/desktop-chatgpt-fast`](https://github.com/adenta/codex-tps/tree/experiments/desktop-chatgpt-fast) | `9b9ae6a` |

## Offline restoration

The portable bundle at `data/codex-tps-implementation-branches.bundle` contains the complete history for all nine branches. Verify it with:

```sh
git bundle verify data/codex-tps-implementation-branches.bundle
```
