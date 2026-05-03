# GL-SPEC-002 — Validator model diversity score and quorum constraints

**Status:** Draft for discussion  
**References:** [Making AI on the Blockchain Safe](https://www.genlayer.com/post/making-ai-on-the-blockchain-safe), [Optimistic Democracy](https://docs.genlayer.com/understand-genlayer-protocol/core-concepts/optimistic-democracy)

## 1. Problem

Economic pressure may push validators toward **a small set of cheap, correlated models**, weakening the “diverse models ⇒ robust consensus” assumption.

## 2. Goal

Introduce a **diversity score** for each validator committee and enforce **minimum diversity** before a subjective transaction may reach provisional acceptance.

## 3. Definitions

### 3.1 Model fingerprint

Each validator registers `model_fp = keccak256(provider_id || model_name || weights_revision || context_length)`.

### 3.2 Committee diversity score

For committee multiset `M` of size `n`:

Let `c_i` be the count of validators sharing the same `model_fp_i`.

Define penalty `P = sum_i (c_i / n)^2` (Herfindahl index on fingerprints).

Define `diversity = 1 - P` ∈ [0, 1].

Examples:

- All distinct models → `P = n*(1/n)^2 = 1/n`, diversity high.  
- All same model → `P = 1`, diversity `0`.

### 3.3 Thresholds (initial suggestion, tunable via governance)

| Parameter | Default | Notes |
|-----------|---------|-------|
| `D_min_provisional` | 0.60 | Minimum diversity for first-round acceptance |
| `D_min_final` | 0.40 | Minimum after appeals if stake-weighted quorum differs |

If `diversity < D_min_provisional`, the protocol **extends the committee** by drawing additional validators until threshold met or `max_round_validators` reached.

## 4. Protocol changes (high level)

1. **Registration transaction** `REGISTER_MODEL_FP` signed by validator operator.  
2. **Committee selection** filters out duplicate `model_fp` until pool exhausted; if exhausted, allow duplicates but **downgrade** provisional confidence flag on receipt.  
3. **Receipt metadata** includes `diversity` scalar for wallets to display risk warnings.

## 5. Security analysis

- **Attack:** operators lie about `model_fp`. Mitigation: periodic **spot inference challenges** (signed probes) comparing outputs to expected fingerprints; slash on mismatch.  
- **Attack:** Sybil many fake fingerprints but one backend. Mitigation: stake-weighted challenges + hardware attestation (optional future work).

## 6. Rollout

- Testnet-only flag `--enforce-diversity=false` default for two releases; then `true` on Bradbury-like nets.

## 7. Test plan

- Simulated committees with controlled fingerprints → verify selection algorithm meets `D_min_*`.  
- Edge case: validator pool smaller than committee size → document behavior (fail closed vs allow with warning).
