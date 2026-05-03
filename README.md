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

```bash
cd benchmarks
# One-time: create a CLI account so deploy does not block on prompts
genlayer account create --name default

# Terminal A: start localnet if needed
genlayer up

# Terminal B: use the RPC from `genlayer network info` (localnet is often this URL)
export GENLAYER_RPC="http://127.0.0.1:4000/api"
python3 harness/benchmark.py --contract contracts/bench_storage.py --rpc "$GENLAYER_RPC" --iterations 5
```

The harness prints JSON to stdout and writes `results/benchmark_<timestamp>.json`.

See [benchmarks/README.md](benchmarks/README.md) for methodology, metrics definitions, and regression guidance.

For **GenLayer Points** evidence and portal copy-paste text, use **[PORTAL_SUBMISSION.md](PORTAL_SUBMISSION.md)**.

## Blog (draft → publish)

Long-form article draft for Medium / Dev.to / your site: **[blog/genlayer-intelligent-contracts-benchmarks-security-and-protocol-notes.md](blog/genlayer-intelligent-contracts-benchmarks-security-and-protocol-notes.md)** — publishing steps in **[blog/README.md](blog/README.md)**. After you post, add your **public URL** here and in the portal as a **Blog Post** contribution.

## Repository layout

| Path | Purpose |
|------|---------|
| `benchmarks/contracts/` | Minimal Intelligent Contracts for controlled workloads |
| `benchmarks/harness/benchmark.py` | Deploy (once) + timed `write` / `call` rounds |
| `security/AUDIT_AND_THREAT_MODEL.md` | Attack surfaces, vectors, mitigations, audit checklist |
| `specs/` | Numbered enhancement specification drafts |
| `PORTAL_SUBMISSION.md` | Checklist + copy-paste text for GenLayer Points / portal |
| `scripts/push-to-github.sh` | Helper to create a public GitHub repo via `gh` |
| `blog/` | Blog draft(s) + publishing notes |

## Disclaimer

This is **independent research material**. It is not an official GenLayer security audit. Numbers from benchmarks depend on your hardware, RPC, and network release; use them for **relative** comparisons across contract versions, not absolute SLAs.
