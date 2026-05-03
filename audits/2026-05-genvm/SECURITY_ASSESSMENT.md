# Independent security assessment — GenVM executor & GenLayer Python SDK (client)

| Field | Value |
|-------|--------|
| **Report ID** | GLA-2026-05-03 |
| **Assessment type** | Time-boxed source review + dependency surface scan (not a formal third-party audit) |
| **Date** | 2026-05-03 |
| **Targets** | [genlayerlabs/genvm](https://github.com/genlayerlabs/genvm) @ `a0b903b` (shallow `main`); [genlayerlabs/genlayer-py](https://github.com/genlayerlabs/genlayer-py) @ `cf421ed` (shallow `main`) |
| **Out of scope** | Validator binaries not published under `genlayerlabs` org in this pass; on-chain Solidity consensus contracts; production keys; social engineering; live exploit testing against mainnet/testnet infrastructure |

**Disclaimer:** This document was prepared in an independent research context. It is **not** an official GenLayer Labs security audit, does not imply endorsement by GenLayer, and must not be used as the sole basis for insurance, listing, or compliance decisions.

---

## 1. Executive summary

We performed a **limited static review** of the open-source **GenVM executor** (Rust) and **genlayer-py** (Python client / SDK surface), plus shallow repository reconnaissance for other `genlayerlabs/*` repositories. **Dynamic build verification** (`cargo check` / `cargo test`) and **Python tests** were **not executed** in this environment because a Rust toolchain (`cargo`) and `pytest` were not available on the review host.

**Theme:** The GenVM executor’s **host↔executor IPC** path trusts length-prefixed framing from the peer. Under the intended threat model (local supervisor owns both ends of a Unix socket), several observations are **defense-in-depth** or **trust-boundary** items rather than remote RCE. The public SDK repos **do not publish `SECURITY.md`**, which slows coordinated disclosure.

**Severity counts (this review):** 0 Critical, 0 High, 1 Medium (conditional), 3 Low, 3 Informational.

---

## 2. Methodology

| Activity | Result |
|----------|--------|
| Shallow clone `genvm` | Success |
| Shallow clone `genlayer-py` | Success |
| `cargo check` / `cargo test` (executor) | **Not run** — `cargo` not on PATH |
| `pytest` (genlayer-py) | **Not run** — `pytest` module missing |
| Pattern grep: `unsafe`, `Command::`, `process::` | See findings |
| GitHub org repo search | No obvious public repo named `*node*` for core validator; consensus logic likely split across private repos, `genlayer-py` contract addresses, and/or other artifacts |

**Recommendation for GenLayer Labs:** publish an **auditor-facing scope document** (which repositories + commit tags constitute “core protocol” for a bounty or engagement).

---

## 3. Findings (severity triage)

### GLA-2026-001 — Unbounded allocation on host-framed message length (Medium, conditional)

| Attribute | Detail |
|-----------|--------|
| **Component** | `genlayerlabs/genvm` — `executor/src/host/mod.rs` |
| **Location** | `read_bytes`: reads `u32` length, then `Box::new_uninit_slice(len as usize)` without an explicit cap |
| **Description** | A malicious or compromised **host peer** could advertise a very large length, causing large allocation attempts or OOM before `read_exact` completes. |
| **Preconditions** | Attacker can write arbitrary framed bytes on the executor↔host transport **or** compromise the host supervisor. |
| **Impact** | **Denial of service** of the executor process (local). |
| **Recommendation** | Enforce a **hard maximum message size** aligned with worst-case calldata / result encoding; fail closed with a typed error. Add fuzz tests for framing. |
| **References** | `genlayerlabs/genvm` → `executor/src/host/mod.rs` lines 71–78 (`read_bytes`) |

### GLA-2026-002 — `fd://` host connection uses `unsafe` `FromRawFd` (Low)

| Attribute | Detail |
|-----------|--------|
| **Component** | `executor/src/host/mod.rs` — `Host::connect` |
| **Description** | File descriptor is parsed from config and wrapped with `UnixStream::from_raw_fd` in `unsafe` block. Incorrect FD or FD reuse can violate Rust safety assumptions. |
| **Preconditions** | Misconfiguration or FD injection in the supervisor. |
| **Recommendation** | Validate FD type with `libc::getsockopt` / peer credentials where supported; document trust model; consider avoiding `fd://` in production defaults. |
| **References** | `executor/src/host/mod.rs` lines 48–53 (`fd://` branch) |

### GLA-2026-003 — Abrupt process exit helper (Low)

| Attribute | Detail |
|-----------|--------|
| **Component** | `executor/src/host/mod.rs` — `all_useful_work_done` calls `std::process::exit(0)` |
| **Description** | Centralized exit can mask shutdown ordering bugs or skip deferred cleanup if future code relies on destructors beyond this point. |
| **Impact** | Mostly **maintainability / robustness**; potential surprise in embedded callers. |
| **Recommendation** | Prefer structured shutdown returning to `main`; if exit is required, document invariant. |

### GLA-2026-004 — Web / nondet example uses fixed HTTPS URL (Informational)

| Attribute | Detail |
|-----------|--------|
| **Component** | `executor/crates/sdk-rs/examples/fetch_webpage.rs` |
| **Description** | Example fetches `https://test-server.genlayer.com/...` — appropriate for demos; ensure docs warn developers not to generalize to arbitrary user URLs without SSRF controls at the **host** policy layer. |
| **Recommendation** | Keep examples on allowlisted domains; align with validator web policy docs ([GenVM configuration](https://docs.genlayer.com/validators/genvm-configuration)). |

### GLA-2026-005 — Public repos lack `SECURITY.md` (Informational / process)

| Attribute | Detail |
|-----------|--------|
| **Evidence** | GitHub “Security” overview for [genlayer-js](https://github.com/genlayerlabs/genlayer-js/security), [genlayer-cli](https://github.com/genlayerlabs/genlayer-cli/security), [genlayer-py](https://github.com/genlayerlabs/genlayer-py/security) reports no published policy file at time of review. |
| **Impact** | Researchers may open public issues for sensitive bugs; response times unclear. |
| **Recommendation** | Add `SECURITY.md` to each public repo with **encrypted contact** (e.g. PGP) or GitHub **private vulnerability reporting** enabled org-wide. |

### GLA-2026-006 — Consensus / node implementation not in assessed clones (Informational / scope gap)

| Attribute | Detail |
|-----------|--------|
| **Description** | Optimistic Democracy and appeal state machines are described in [public documentation](https://docs.genlayer.com/understand-genlayer-protocol/core-concepts/optimistic-democracy) but **were not** located in a single obvious open repository in this pass. `genlayer-py` tests reference transaction statuses (`APPEAL_*`, `VALIDATORS_TIMEOUT`, etc.) implying richer on-chain/off-chain logic elsewhere. |
| **Recommendation** | For any serious audit, scope must explicitly include **consensus contracts**, **validator node**, and **GenVM supervisor** versions shipped in testnet tarballs. |

### GLA-2026-007 — `unsafe` concentration in sync / storage / WASI glue (Low)

| Attribute | Detail |
|-----------|--------|
| **Description** | Multiple `unsafe` blocks in `executor/crates/sdk-rs`, `executor/crates/common`, and VM runtime — expected for WASM hosts but **requires** manual invariant review and fuzzing (project already has some fuzz targets under `executor/crates/sdk-rs/fuzz/`). |
| **Recommendation** | Run `cargo fuzz` in CI for storage / calldata parsers; `miri` where applicable on pure Rust subcomponents. |

---

## 4. “Executed security tests” (what actually ran)

| Test | Status |
|------|--------|
| Clone `genvm` @ `a0b903b` | **Executed** — success |
| Clone `genlayer-py` @ `cf421ed` | **Executed** — success |
| `cargo check` / unit tests | **Not executed** — toolchain missing |
| `pytest` | **Not executed** — `pytest` not installed |
| Live RPC / localnet fuzzing | **Not executed** — out of scope for this desk review |

**To reproduce locally:** install Rust + `cargo`, run `cargo test` in `genvm/executor`; install `pytest`, run `pytest` in `genlayer-py`.

---

## 5. Responsible disclosure (recommended channels)

This assessment does **not** claim to contain zero-day material; if you discover a **serious vulnerability**, prefer **private** channels:

1. **GitHub:** Use **“Report a vulnerability”** on the affected repository (e.g. [genlayerlabs/genvm](https://github.com/genlayerlabs/genvm/security)) if enabled for the org.  
2. **Email:** GenLayer Labs lists **`info@genlayerlabs.com`** as a contact on their [privacy policy](https://www.genlayer.com/privacy-policy) — for **security-sensitive** reports, request a security contact or PGP key in the initial message and avoid public disclosure until coordinated.  
3. **Do not** attach exploit payloads to public issues.

---

## 6. Protocol enhancement pointers (cross-reference)

Design memos in this repository (`specs/GL-SPEC-001` … `003`) align with themes raised here: **equivalence observability**, **model diversity**, **appeal economics**. They are **not** GenLayer-approved roadmaps.

---

## 7. Sign-off

Prepared as an **independent technical note** for the maintainer of [github.com/N8N411/Genlayer-ic-research](https://github.com/N8N411/Genlayer-ic-research). Re-run after toolchain setup and attach CI logs for a stronger “executed verification” appendix.
