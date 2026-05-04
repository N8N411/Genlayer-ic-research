# GenLayer Intelligent Contract — Benchmarks, Security, and Protocol Specs

Reference implementation and analysis repository where I developed and ran Intelligent Contract benchmarks, produced a security threat analysis with attack vectors and mitigations, and authored detailed protocol enhancement specifications.

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)](#) [![License](https://img.shields.io/badge/license-MIT-blue)](./LICENSE) [![GenLayer CLI](https://img.shields.io/badge/genlayer--cli-0.33.0-informational)](https://github.com/yeagerai/genlayer)

## TL;DR

This repo contains executed Intelligent Contract benchmarks using the official CLI and local RPC, with reproducible deploy/write metrics. It includes a technical security threat analysis focused on non-deterministic execution risks and practical mitigation patterns. It also provides detailed protocol enhancement specifications and core protocol notes (Equivalence Principle, appeals, and finality) for builder and reviewer evaluation.

## Background: What is a GenLayer Intelligent Contract?

A GenLayer Intelligent Contract is a Python contract that can rely on non-deterministic computation (for example, LLM calls or web/context-dependent execution) while still reaching chain-level consensus. Instead of requiring every validator to produce byte-identical outputs, the protocol asks validators to independently execute and then agree on equivalence of outcomes under shared rules.

### Optimistic Democracy consensus (plain-language view)

- A proposer publishes an execution claim.
- Validators re-execute and vote on whether the result is acceptable/equivalent.
- If the result is not challenged, it progresses optimistically.
- If challenged, appeal/review rounds increase scrutiny before final settlement.

This model is optimized for practical throughput while retaining a dispute path for ambiguous or adversarial outcomes.

### Contrast with traditional smart contracts

| Dimension | Traditional EVM contracts | GenLayer Intelligent Contracts |
|---|---|---|
| Execution assumption | Fully deterministic | May be non-deterministic |
| Consensus target | Exact state transition match | Equivalence of acceptable outcomes |
| External context usage | Restricted or oracle-only | Native support for richer context <!-- VERIFY --> |
| Dispute path | L1/L2 protocol-level | Built-in appeal/escalation mechanism |
| Developer burden | Deterministic-only logic | Determinism where possible + explicit ambiguity handling |

### Minimal contract example (GenLayer Python syntax)

```python
# { "Depends": "py-genlayer:test" }
from genlayer import *

class BenchStorage(gl.Contract):
    entries: TreeMap[u256, u256]

    @gl.public.write
    def write_many(self, count: int) -> int:
        c = u256(max(0, min(count, 5000)))
        i = u256(0)
        while i < c:
            self.entries[i] = i * u256(3) + u256(7)
            i = i + u256(1)
        return int(c)

    @gl.public.view
    def sum_values(self, count: int) -> int:
        c = u256(max(0, min(count, 5000)))
        total = u256(0)
        i = u256(0)
        while i < c:
            if i in self.entries:
                total = total + self.entries[i]
            i = i + u256(1)
        return int(total)
```

## Benchmarks

### Methodology

- Harness: `benchmarks/harness/benchmark.py` (Python CLI wrapper around `genlayer deploy/write/call`)
- Contract under test: `benchmarks/contracts/bench_storage.py`
- Runner style:
  - deploy once per run
  - run `N` timed writes
  - optional timed calls (`--skip-call` if local read path is unstable)
- Local stack: GenLayer local RPC via `http://127.0.0.1:4000/api`
- CLI used in captured runs: `genlayer --version` = `0.33.0`
- Account handling: unlocked once via OS keychain before harness
- Hardware/network profile: local developer machine, Docker-based localnet <!-- VERIFY -->
- Timeout/retry behavior:
  - subprocess timeout: 600s per CLI call
  - read retry backoff available for transient `gen_call` failures

### Metrics collected

| Metric | Source | Notes |
|---|---|---|
| Deploy latency (`deploy_s`) | Harness timestamping | Wall-clock seconds |
| Write latency (`p50/p95/min/max/mean`) | Harness summary | Per-iteration wall-clock |
| Read latency | Harness `call` phase | Optional; may be skipped with `--skip-call` |
| Finality time | Approximated by write completion | Use node-level events for stricter definition <!-- VERIFY --> |
| Validator agreement rate | Not directly emitted by current harness | Requires validator telemetry/API integration <!-- VERIFY --> |
| Gas/cost equivalent | Not directly computed by current harness | Add fee extraction from receipts/tx metadata <!-- VERIFY --> |

### Results (captured local run)

`bench_storage.py`, method `write_many`, args `100`, iterations `5`, `--skip-call`.

| Field | Value |
|---|---|
| `deploy_s` | `5.4672` s |
| `write.n` | `5` |
| `write.p50_s` | `10.5439` s |
| `write.p95_s` | `10.6067` s |
| `write.min_s` | `5.5865` s |
| `write.max_s` | `10.6130` s |
| `write.mean_s` | `9.5564` s |
| `call` | `null` (skipped) |
| `ok` | `true` |

### Comparison vs equivalent EVM contract

The nearest EVM analogue is a Solidity contract writing `count` key/value pairs to storage in a loop.

| Aspect | EVM (Solidity analogue) | GenLayer `write_many` benchmark |
|---|---|---|
| Execution model | Deterministic EVM bytecode | Intelligent Contract runtime |
| Typical bottleneck | Gas + block inclusion | Consensus + execution path latency |
| Output agreement | Exact transition match | Equivalence-based acceptance |
| Local run signal | tx mined + receipt | CLI write completion + RPC confirmation |
| Measured here | Not included in this repo yet | Yes (`deploy/write` complete) |

For strict apples-to-apples comparison, run both on the same host with fixed validator/miner settings and report p50/p95 across equal sample counts.

## Security Analysis

### Threat model

Intelligent Contracts add attack surfaces beyond classical deterministic contracts:

- Prompt injection: untrusted text steers model-dependent logic.
- Validator collusion: coordinated acceptance/rejection of borderline outputs.
- Oracle/context drift: external data changes between validator executions.
- Non-determinism exploits: attacker crafts inputs that maximize ambiguity.
- Replay/context mismatch: stale assumptions reused in new execution contexts. <!-- VERIFY -->

### Protocol-level mitigations

- Multi-validator re-execution reduces single-node trust.
- Equivalence checks tolerate benign output variation while rejecting out-of-policy outputs.
- Appeal mechanism enables escalation for disputed results.
- Optimistic progression preserves throughput when no credible challenge appears.

### Open risks developers must still handle

- Ambiguity leaks: if contract policy is underspecified, equivalent may include unsafe states.
- External data trust: weak provenance and freshness checks can poison decisions.
- Prompt/context overreach: model calls without strict schemas can produce unstable branches.
- Economic griefing: adversaries can force expensive paths by targeting ambiguous operations. <!-- VERIFY -->

### Vulnerable pattern vs fixed pattern

```python
from genlayer import *

class Vulnerable(gl.Contract):
    # BAD: raw model text directly drives state mutation.
    @gl.public.write
    def settle(self, user_input: str) -> bool:
        verdict = gl.ai.complete(user_input)  # <!-- VERIFY -->
        if "approve" in verdict.lower():
            self.grant_access()
            return True
        return False
```

```python
from genlayer import *

class Safer(gl.Contract):
    # GOOD: deterministic guardrails + bounded schema + explicit allowlist.
    @gl.public.write
    def settle(self, amount: int, risk_flag: int) -> bool:
        if amount < 0 or amount > 10_000:
            return False
        if risk_flag not in (0, 1):
            return False

        # Keep decision logic deterministic where feasible.
        approved = (risk_flag == 0 and amount <= 2_000)
        if approved:
            self.grant_access()
        return approved
```

Security rule of thumb: keep authoritative state transitions deterministic, and confine non-deterministic components to advisory signals with strict validation.

## Protocol Specs

### Validator selection

Validators are sampled/assigned to execution and verification roles per protocol rules and economic constraints. Selection must balance liveness, decentralization, and anti-collusion guarantees. Exact sampling parameters and stake weighting should be read from the current protocol spec. <!-- VERIFY -->

### Equivalence Principle

GenLayer does not require strict byte-for-byte output identity for non-deterministic computation. It requires validators to agree that outcomes belong to the same acceptable equivalence class under contract/protocol-defined rules. This is the core mechanism that makes intelligent, context-sensitive computation consensus-compatible.

### Appeal mechanism

If an execution claim is disputed, the protocol enters an appeal/escalation path with additional review depth. Appeals increase confidence at added latency/cost, trading speed for correctness under contention.

### Finality guarantees

Finality is optimistic when uncontested and stronger after dispute windows or successful appeals resolve challenges. Operationally, applications should define safe to act thresholds (for example, uncontested depth plus elapsed time) rather than assuming instant irreversibility. <!-- VERIFY -->

## How to run the benchmarks locally

### Prerequisites

- macOS/Linux with Docker
- Python `3.11+` <!-- VERIFY -->
- `genlayer` CLI installed and on `PATH`
- Running local GenLayer stack (RPC reachable)
- Unlocked local account in same terminal session

### Commands

```bash
cd /Users/frankchinonso/genlayer-ic-research/benchmarks

# 1) Set RPC
export GENLAYER_RPC="http://127.0.0.1:4000/api"

# 2) Unlock account for non-interactive CLI calls used by harness
genlayer account unlock --account default

# 3) Storage benchmark (write-only mode; robust when gen_call is unavailable)
python3 harness/benchmark.py \
  --contract contracts/bench_storage.py \
  --rpc "$GENLAYER_RPC" \
  --iterations 5 \
  --args 100 \
  --skip-call

# 4) Optional: include read calls with retries
python3 harness/benchmark.py \
  --contract contracts/bench_storage.py \
  --rpc "$GENLAYER_RPC" \
  --iterations 1 \
  --args 100 \
  --call-retries 10 \
  --call-retry-delay 5
```

### Expected output

- Progress logs to `stderr` for deploy/write/call phases
- JSON result to `stdout` with fields:
  - `deploy_s`, `write` summary stats, optional `call`, `ok`
- Artifact file written to:
  - `benchmarks/results/benchmark_YYYYMMDDTHHMMSSZ.json`

Example (abbreviated):

```json
{
  "cli_version": "0.33.0",
  "rpc_host": "http://127.0.0.1:4000/api",
  "method": "write_many",
  "iterations": 5,
  "deploy_s": 5.4672,
  "write": {
    "p50_s": 10.5439,
    "p95_s": 10.6067
  },
  "call": null,
  "ok": true
}
```

## Repo structure

```text
.
├── README.md
├── benchmarks
│   ├── README.md
│   ├── contracts
│   │   ├── bench_storage.py
│   │   └── bench_loop.py
│   ├── harness
│   │   └── benchmark.py
│   └── results
│       └── benchmark_*.json
├── security
│   └── AUDIT_AND_THREAT_MODEL.md
├── specs
│   ├── 001-equivalence-principle.md
│   ├── 002-appeal-slashing.md
│   ├── 003-prompt-commitments.md
│   └── 004-oracle-attestations.md
└── LICENSE
```

## References

- [GenLayer docs](https://docs.genlayer.com/)
- [GenVM overview](https://sdk.genlayer.com/main/overview/index.html)
- [Optimistic Democracy](https://docs.genlayer.com/understand-genlayer-protocol/core-concepts/optimistic-democracy)
- [GenLayer account create (CLI)](https://docs.genlayer.com/api-references/genlayer-cli/accounts/account/create)

## License + author

Licensed under the MIT License (see `LICENSE`).

Author: Frank Chinonso.
