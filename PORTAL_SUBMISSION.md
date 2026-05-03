# GenLayer Portal — submission pack for this repo

Use this file when filing **GenLayer Points** contributions ([Quickstart](https://mintlify.com/genlayer-foundation/points/quickstart), [Builders guide](https://mintlify.com/genlayer-foundation/points/guides/builders)). Replace every `REPLACE_*` placeholder after you complete that step.

## Your GitHub (prefilled)

| | URL |
|--|-----|
| **Profile** | [github.com/N8N411](https://github.com/N8N411) |
| **Repo (canonical URL)** | [https://github.com/N8N411/Genlayer-ic-research](https://github.com/N8N411/Genlayer-ic-research) |

Use **`https://github.com/N8N411/Genlayer-ic-research`** anywhere this doc says `REPLACE_GITHUB_REPO_URL`.

---

## Step 0 — One-time CLI setup (before deploy / benchmarks)

```bash
genlayer account list
# If empty:
genlayer account create --name default
genlayer network set localnet   # or studionet / testnet-asimov after `genlayer network list`
genlayer network info           # copy the printed `rpc` value — use it as GENLAYER_RPC
genlayer up                     # if using localnet (separate terminal is fine)
```

**Important:** `genlayer deploy` prompts if no `default` account exists. Create the account first so deploy is non-blocking.

Current **localnet** RPC from `genlayer network info` (verify on your machine): `http://127.0.0.1:4000/api`

---

## Step 1 — Public GitHub repository

Your machine: `gh auth login` must succeed, then:

```bash
cd /Users/frankchinonso/genlayer-ic-research
gh repo create Genlayer-ic-research --public --source=. --remote=origin --push
```

If the repo already exists on GitHub under another name, use:

```bash
git remote add origin https://github.com/N8N411/Genlayer-ic-research.git
git push -u origin main
```

**After push, save:**

| Field | Your value |
|-------|------------|
| `REPLACE_GITHUB_REPO_URL` | `https://github.com/N8N411/Genlayer-ic-research` |

---

## Step 2 — Deploy a benchmark contract (Contract Deployed)

```bash
cd /Users/frankchinonso/genlayer-ic-research/benchmarks
export GENLAYER_RPC="$(genlayer network info 2>/dev/null | sed -n 's/.*rpc: //p' | tr -d \"'\" | head -1)"
# or set manually, e.g. export GENLAYER_RPC="http://127.0.0.1:4000/api"

genlayer deploy --contract contracts/bench_storage.py --rpc "$GENLAYER_RPC"
```

**Save:**

| Field | Your value |
|-------|------------|
| `REPLACE_CONTRACT_ADDRESS` | `0x…` from CLI output |
| `REPLACE_DEPLOY_TX_OR_EXPLORER` | Link from explorer or `genlayer receipt <txId>` output |

---

## Step 3 — Run benchmarks (JSON evidence)

```bash
cd /Users/frankchinonso/genlayer-ic-research/benchmarks
export GENLAYER_RPC="…same as above…"
python3 harness/benchmark.py --contract contracts/bench_storage.py --rpc "$GENLAYER_RPC" --iterations 5
python3 harness/benchmark.py --contract contracts/bench_loop.py --rpc "$GENLAYER_RPC" --iterations 5 --method accumulate --args 50000
```

Commit the generated files so they appear on GitHub (or paste a **Gist** URL in the portal):

```bash
cd /Users/frankchinonso/genlayer-ic-research
git add benchmarks/results/*.json
git commit -m "Add benchmark run artifacts for portal evidence"
git push
```

**Save:**

| Field | Your value |
|-------|------------|
| `REPLACE_RESULTS_TREE_URL` | `https://github.com/N8N411/Genlayer-ic-research/tree/main/benchmarks/results` |
| or `REPLACE_GIST_URL` | Link to gist containing JSON |

---

## Step 4 — Portal submissions (suggested split)

Submit **separate** contributions so stewards can score each type clearly ([Contribution types](https://mintlify.com/genlayer-foundation/points/guides/contribution-types)).

### A) GitHub Repository

- **Type:** GitHub Repository (and optionally Developer Tool)
- **Evidence URL:** `REPLACE_GITHUB_REPO_URL`
- **Description (copy-paste, edit names):**

> Public repo: GenLayer Intelligent Contract research kit — CLI benchmark harness (`benchmarks/harness/benchmark.py`), two micro-benchmark contracts (`bench_storage`, `bench_loop`), threat model (`security/AUDIT_AND_THREAT_MODEL.md`), and three protocol spec drafts (`specs/GL-SPEC-*`). Intended for steward review and regression benchmarking on GenVM / testnet.

### B) Contract Deployed

- **Type:** Contract Deployed
- **Evidence URL:** `REPLACE_DEPLOY_TX_OR_EXPLORER` (and/or explorer search for `REPLACE_CONTRACT_ADDRESS`)
- **Extra URL in description:** `REPLACE_GITHUB_REPO_URL` (path `benchmarks/contracts/bench_storage.py`)
- **Description:**

> Deployed benchmark Intelligent Contract `BenchStorage` from this repo for performance regression testing. Functional `write_many` / `sum_values` methods; bounded TreeMap usage only. Source and reproduction steps in repo README and PORTAL_SUBMISSION.md.

### C) Tutorial / Documentation (threat model + specs)

- **Type:** Tutorial / Documentation (or Blog Post if you mirror the same content on Medium/Dev.to)
- **Evidence URL:** `REPLACE_GITHUB_REPO_URL` (stewards can read `security/` and `specs/` on `main`)
- **Description:**

> In-repo documentation: security threat model with audit checklist (`security/AUDIT_AND_THREAT_MODEL.md`); three enhancement specs with test plans (`specs/GL-SPEC-001` telemetry, `GL-SPEC-002` model diversity, `GL-SPEC-003` appeal bonds). Links to official GenLayer docs are included in those files.

### D) (Optional) Blog Post

If you publish a narrative write-up, add a **Blog Post** contribution with that URL and one paragraph summarizing benchmarks + security + specs.

**Draft in this repo:** [blog/genlayer-intelligent-contracts-benchmarks-security-and-protocol-notes.md](blog/genlayer-intelligent-contracts-benchmarks-security-and-protocol-notes.md) — copy into Medium/Dev.to, then submit the **published** URL as evidence ([publishing steps](blog/README.md)).

---

## Step 5 — Track review

Open **[My Submissions](https://portal.genlayer.foundation/#/my-submissions)** on the portal and wait for steward review. Link GitHub on your profile before code-related types ([Builders guide](https://mintlify.com/genlayer-foundation/points/guides/builders)).

---

## Checklist

- [ ] `gh auth login` and repo pushed under [N8N411/Genlayer-ic-research](https://github.com/N8N411/Genlayer-ic-research); `REPLACE_GITHUB_REPO_URL` = that URL  
- [ ] `default` GenLayer account created; network + RPC correct  
- [ ] `bench_storage` (or `bench_loop`) deployed; explorer/tx saved  
- [ ] Benchmark JSON generated and pushed or pasted to Gist  
- [ ] Portal: Submit A → B → C (separate forms)  
- [ ] Profile: GitHub linked  
