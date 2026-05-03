# GL-SPEC-003 — Dynamic appeal bonds to bound griefing

**Status:** Draft for discussion  
**References:** [Optimistic Democracy appeals](https://docs.genlayer.com/understand-genlayer-protocol/core-concepts/optimistic-democracy)

## 1. Problem

Fixed appeal bonds may be **too low** (griefing, spam appeals) or **too high** (legitimate users cannot challenge fraud).

## 2. Goal

Bond `B` should be a function of **stake at risk in the disputed transaction**, **historical appeal success rate**, and **global network load**.

## 3. Parameters (governance-tunable)

| Symbol | Meaning | Suggested initial |
|--------|---------|-------------------|
| `S_tx` | Economic value secured by the disputed state transition (USD or native coin oracle; see open questions) | measured off-chain in v0 |
| `k1` | Linear coefficient | 0.5% of `S_tx` |
| `k2` | Floor in native gas token | protocol constant |
| `k3` | Load multiplier | `1 + min(2, mempool_appeal_depth / Q)` |
| `alpha` | Success-rate exponent for appellant | in `[0,1]` |

## 4. Bond formula (v0)

Let `r` be the appellant’s historical appeal success ratio (wins / attempts), capped to `[0.05, 0.95]` to avoid div-by-zero gaming.

```
B_base = max(k2, k1 * S_tx)
B = B_base * k3 * (1 - alpha * r)
```

Interpretation: **good track record** lowers bond modestly; **congested appeal mempool** raises bond.

## 5. Protocol hooks

- `APPEAL_OPEN` carries `bond_locked = B`.  
- If appeal fails, `B` flows to **validators + treasury** split per existing slashing economics.  
- If appeal succeeds, return `B` plus **reward** from slashed adversarial stake (unchanged from baseline where applicable).

## 6. Security analysis

- **Attack:** manipulate `S_tx` oracle. Mitigation: v0 uses **contract-declared nominal cap** signed by deployer instead of external oracle.  
- **Attack:** Sybil appellants to farm low `B`. Mitigation: per-address cooldown and escalating `k3` per address streak.

## 7. Test plan

- Monte Carlo: random `S_tx`, mempool depth, and `r` → verify griefing cost exceeds expected validator compute + opportunity cost under documented assumptions.

## 8. Open questions

- Whether `S_tx` should be **self-reported** by contracts (`max_liability` field) with strict slashing for lies.  
- Interaction with **micro-transactions** where `S_tx` is tiny but social harm is large (policy layer).
