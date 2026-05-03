# GenLayer Intelligent Contracts — Security audit framing and threat model

**Document type:** Community research / audit prep  
**Scope:** Intelligent Contract execution (GenVM), Optimistic Democracy, equivalence checks, web and LLM integrations, economic parameters  
**Primary references:** [Optimistic Democracy](https://docs.genlayer.com/understand-genlayer-protocol/core-concepts/optimistic-democracy), [How GenLayer works](https://docs.genlayer.com/understand-genlayer-protocol/optimistic-democracy-how-genlayer-works), [GenVM](https://docs.genlayer.com/understand-genlayer-protocol/core-concepts/genvm), [Making AI on the Blockchain Safe](https://www.genlayer.com/post/making-ai-on-the-blockchain-safe)

---

## 1. System model

### 1.1 Assets

- On-chain contract state and balances controlled by Intelligent Contracts.
- User funds locked in escrow, markets, or bounties until consensus-final outcomes.
- Validator stake, delegations, slashing conditions, and appeal bonds.
- Reputation implied by historical agreement with final outcomes (if surfaced in protocol or off-chain indexers).

### 1.2 Trust boundaries

| Zone | Trusted today (assumption) | Untrusted |
|------|----------------------------|-----------|
| Contract Python / WASM execution | GenVM sandbox correctness | Contract author |
| LLM outputs | Honest majority + diversity thesis | Adversarial prompts, model defects |
| Web content | Cross-validator sampling | Target site, CDN, geo splits, TLS MITM outside node policy |
| Leader | Random selection | Bribery, lazy execution, censorship |
| Appealant | Bond posting | Griefing if bonds too low |

---

## 2. Threat categories and example attack vectors

### 2.1 Consensus and economics

| ID | Vector | Idea | Impact | Detection / tests |
|----|--------|------|--------|-------------------|
| C-01 | **Lazy follower** | Validator approves leader without recomputing | Wrong state accepted | Compare execution traces; spot-check recomputation logs |
| C-02 | **Leader censorship** | Leader never proposes valid txs for target addresses | Liveness / fairness | Mempool analytics, rotate leaders |
| C-03 | **Appeal griefing** | Cheap appeals flood network | Cost and delay | Bond curve analysis; simulation |
| C-04 | **Stake cartel** | Coordinated validators push biased subjective outcomes | Settlement fraud | Stake distribution dashboards; appeal outcomes |
| C-05 | **Timeout games** | Exploit replacement rules for non-voters | Consensus stalls | Fuzz timeout parameters |

### 2.2 Equivalence and non-determinism

| ID | Vector | Idea | Impact | Mitigations (directional) |
|----|--------|------|--------|---------------------------|
| E-01 | **Equivalence gap** | Two honest models produce “different but valid” answers under loose equivalence | Flip outcomes round-to-round | Tighten equivalence spec; add telemetry (see specs) |
| E-02 | **Floating comparisons** | Numeric outputs compared too strictly | False rejections | Standardize rounding / canonical serialization |
| E-03 | **Non-comparative prompts** | Ambiguous criteria in `eq_principle_prompt_non_comparative` | Jury variance | Prompt linting; mandatory rubrics in contracts |

### 2.3 LLM-specific

| ID | Vector | Idea | Impact |
|----|--------|------|--------|
| L-01 | **Prompt injection** | Malicious user text in `exec_prompt` paths steers verdict | Fraudulent verification |
| L-02 | **Jailbreak** | Universal payload against several open models | Collapsed diversity assumption |
| L-03 | **Model monoculture** | Cost pressure makes validators converge on one model family | Single-point failure |
| L-04 | **Token exhaustion** | Huge inputs force truncation → wrong decisions | Availability / integrity |

**Greyboxing** (per GenLayer materials) reduces injection surface; audits should verify **per-validator parameterization** and failure modes when greybox disagrees.

### 2.4 Web and external data

| ID | Vector | Idea | Impact |
|----|--------|------|--------|
| W-01 | **Split-brain content** | Different validators fetch different page versions at same logical time | Divergent votes |
| W-02 | **API poisoning** | Compromised endpoint returns crafted JSON/HTML | False evidence |
| W-03 | **Geo blocking** | Some validators cannot fetch URL | False “unavailable” consensus |
| W-04 | **Time-based pages** | Content changes during finality window | Appeal flips |

Contracts using `gl.get_webpage` should document **expected stability** of sources and **minimum evidence length** (pattern already in community examples).

### 2.5 GenVM / implementation

| ID | Vector | Idea | Impact |
|----|--------|------|--------|
| V-01 | **Sandbox escape** | WASM / host ABI bug | Critical chain compromise |
| V-02 | **Resource exhaustion** | Unbounded memory / loops in contract | DoS of validators |
| V-03 | **Determinism violations** | Forbidden patterns cause consensus-ok / execution-fail split | User confusion, griefing | Fuzz contracts; static lint |

---

## 3. Audit checklist (contract + protocol)

**Contract-level (per Intelligent Contract)**

- [ ] All `write` entrypoints: explicit bounds on loops, storage growth, and external calls.
- [ ] Web URLs: allowlist where possible; document trust assumptions.
- [ ] LLM prompts: structured rubric; restrict free-form user text reaching the model.
- [ ] State machine: impossible states rejected; events or return strings aid off-chain indexers.
- [ ] Equivalence API choice: `eq_principle_strict_eq` vs prompt variants justified in comments.
- [ ] Failure handling: no partial updates on rejected branches.

**Protocol-level (node / spec)**

- [ ] Leader selection randomness source and bias resistance.
- [ ] Appeal bond sufficiency vs griefing cost at expected fee levels.
- [ ] Slashing: provable conditions, appeal impact, non-slashable honest minority paths.
- [ ] Finality window vs user-facing UX for high-value flows.
- [ ] Model attestation / diversity policy (if any on-chain hooks).

---

## 4. Suggested evidence artifacts for an external audit

1. Formal **state machine** diagrams for Optimistic Democracy with appeals.  
2. **Executable test vectors** for equivalence edge cases.  
3. **Fuzzing** harness for contract ABI + prompt injection strings.  
4. **Economic simulation** (Python or cadCAD-style) for bonds and appeal rounds.

This repository’s `benchmarks/` folder supplies reproducible **performance** evidence; extend it with **security** fuzz corpora as needed.
