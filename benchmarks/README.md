# Intelligent Contract performance benchmarks

## Prerequisites

Run **`genlayer account unlock --account <name>`** in the same terminal session before `harness/benchmark.py`. The harness invokes `genlayer deploy` / `write` / `call` via subprocess, so the CLI cannot prompt for your keystore password; without a prior unlock you may get `Maximum password attempts exceeded`.

## Goals

- Separate **consensus / finality latency** (network + validators) from **GenVM execution characteristics** (bounded work, storage patterns) where tooling allows.
- Produce **reproducible artifacts**: CLI version, git commit, RPC URL host (not secrets), contract source hash, iteration counts, p50/p95 of wall time.

## Metrics

| Metric | Definition |
|--------|------------|
| `deploy_s` | Wall time for `genlayer deploy --contract <path>` until CLI exit 0 |
| `write_s` | Wall time for `genlayer write <addr> <method> ...` until exit 0 |
| `call_s` | Wall time for `genlayer call <addr> <method> ...` until exit 0 |
| `success` | Boolean; parse CLI stderr on failure |

For deeper GenVM-only profiling, extend this kit with node-side traces if your operator provides them.

## Workloads in `contracts/`

- **bench_storage** — many `TreeMap` inserts and reads (storage-heavy path).
- **bench_loop** — fixed-depth integer loop (CPU-bound path within GenVM limits).

Add workloads that mirror your production contracts (e.g. `gl.eq_principle_*`, `gl.get_webpage`) in separate files so regressions are attributable.

## Regression policy (suggested)

- Store **golden JSON** from a reference machine tagged `baseline-vN`.
- Fail CI if p95 `write_s` for `bench_storage` regresses more than **20%** vs baseline on the same runner profile.

## Evidence for GenLayer Points

When submitting to the builder program, attach: explorer links for deploy txs, this repo URL, and a short note pointing stewards to `results/*.json` and the methodology section above.
