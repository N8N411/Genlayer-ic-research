# GL-SPEC-001 — Equivalence decision telemetry and post-hoc review

**Status:** Draft for discussion  
**Author:** Community research kit  
**Depends on:** Equivalence Principle as defined in [GenVM SDK overview](https://sdk.genlayer.com/main/overview/index.html)

## 1. Problem

When validators disagree under subjective execution, operators and contract authors lack **standardized, privacy-preserving artifacts** explaining *why* a vote failed equivalence checks. This slows debugging, audits, and safe iteration on `eq_principle_*` usage.

## 2. Goals

- Emit structured **telemetry events** (on-chain hashes + optional off-chain blobs) for each equivalence check without leaking full prompts by default.
- Enable **stewards** and **authors** to correlate user incidents with committee behavior across releases.

## 3. Non-goals

- Storing full webpage HTML on-chain.
- Mandating a specific LLM provider.

## 4. Proposal

### 4.1 Data model (per transaction attempt)

| Field | Type | Description |
|-------|------|-------------|
| `tx_id` | bytes32 | Transaction identifier |
| `round` | uint8 | Validation / appeal round index |
| `validator_id` | bytes32 | Validator identity |
| `eq_kind` | enum | `STRICT_EQ`, `PROMPT_NON_COMPARATIVE`, ... |
| `input_digest` | bytes32 | Hash of canonical serialized inputs to equivalence |
| `output_digest` | bytes32 | Hash of canonical serialized leader output |
| `vote` | enum | `AGREE`, `DISAGREE`, `ABSTAIN` |
| `reason_code` | uint16 | Compact machine-readable reason when `DISAGREE` |

`reason_code` registry (examples, extensible):

- `0x0000` — unspecified  
- `0x0001` — length mismatch  
- `0x0002` — semantic mismatch per rubric  
- `0x0003` — web fetch empty / below minimum size  
- `0x0004` — model timeout  

### 4.2 Optional off-chain attestation

Validators MAY publish encrypted bundles to a configured **telemetry relay** URL containing:

- Truncated prompt (with user PII redacted by policy)  
- Rubric version string  
- Model id + revision  

On-chain stores only **CID** or **digest** of the bundle.

### 4.3 Privacy

- Default path is **hashes only**.  
- Full prompts require **explicit contract flag** `telemetry: verbose` set at deploy time, default `false`.

## 5. Compatibility

- Soft fork: new events appended; old nodes ignore.  
- Contracts unchanged unless they opt into verbose mode.

## 6. Test plan

- Golden tests: two synthetic outputs that should / should not pass equivalence for each `eq_kind`.  
- Load test: telemetry emission must not dominate block gas / size budgets (define local budgets in implementation PR).

## 7. Open questions

- Whether `reason_code` is validator-asserted (honest) or derived from automated diff tooling on-node.  
- Retention policy for off-chain bundles.
