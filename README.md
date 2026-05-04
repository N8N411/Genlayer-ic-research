# GenLayer Intelligent Contract — Benchmarks, Security, and Protocol Specs

This repository is a **research and engineering kit** for:

1. **Performance benchmarks** — repeatable Intelligent Contract workloads and a harness that measures end-to-end CLI latency (localnet or remote RPC).
2. **Security posture** — threat model and audit checklist aligned with GenLayer concepts (GenVM, Optimistic Democracy, appeals, equivalence checks, web and LLM surfaces).
3. **Protocol enhancements** — concrete specification drafts suitable for steward or core-team review.

Official references: [GenLayer docs](https://docs.genlayer.com/), [GenVM overview](https://sdk.genlayer.com/main/overview/index.html), [Optimistic Democracy](https://docs.genlayer.com/understand-genlayer-protocol/core-concepts/optimistic-democracy).

## Prerequisites

- [GenLayer CLI](https://docs.genlayer.com/) (`genlayer`) on your `PATH`.
- A running network: `genlayer up` (local simulator) or a testnet RPC URL from `genlayer network` / your validator operator docs.

## Quick start — benchmarks

One-time: create a CLI account so deploy does not block on prompts. **Check your CLI:** `genlayer account create --help`. Some versions **require** `--name`; others reject unknown flags — use exactly what `--help` shows.

Typical patterns:

```bash
genlayer account create --name default
```

or (if your build has no `--name`):

```bash
genlayer account create
```

Official reference: [`account create`](https://docs.genlayer.com/api-references/genlayer-cli/accounts/account/create).

Start localnet in **one** terminal (`genlayer up`). In **another** terminal:

The harness calls `genlayer deploy` via Python (no interactive password prompt). **Unlock your account once** in that same terminal so signing uses the macOS keychain:

```bash
cd benchmarks
genlayer account unlock --account default
export GENLAYER_RPC="http://127.0.0.1:4000/api"
python3 harness/benchmark.py --contract contracts/bench_storage.py --rpc "$GENLAYER_RPC" --iterations 5
```

If you see `Maximum password attempts exceeded`, you hit deploy without a prior unlock (or the wrong password was tried). Run `unlock` again with the correct password, then re-run the harness immediately.

Confirm the RPC URL with `genlayer network info` if localnet is not on `127.0.0.1:4000`.

The harness prints JSON to stdout and writes `results/benchmark_<timestamp>.json`.

See [benchmarks/README.md](benchmarks/README.md) for methodology, metrics definitions, and regression guidance.

## Repository layout

| Path | Purpose |
|------|---------|
| `benchmarks/contracts/` | Minimal Intelligent Contracts for controlled workloads |
| `benchmarks/harness/benchmark.py` | Deploy (once) + timed `write` / `call` rounds |
| `security/AUDIT_AND_THREAT_MODEL.md` | Attack surfaces, vectors, mitigations, audit checklist |
| `specs/` | Numbered enhancement specification drafts |
| `scripts/push-to-github.sh` | Helper to create a public GitHub repo via `gh` |
| `audits/` | Independent security assessment notes ([audits/README.md](audits/README.md)) |

## Disclaimer

This is **independent research material**. It is not an official GenLayer security audit. Numbers from benchmarks depend on your hardware, RPC, and network release; use them for **relative** comparisons across contract versions, not absolute SLAs.
