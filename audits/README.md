# Security assessments

| Folder | Contents |
|--------|----------|
| `2026-05-genvm/` | [SECURITY_ASSESSMENT.md](2026-05-genvm/SECURITY_ASSESSMENT.md) — independent desk review of `genlayerlabs/genvm` + `genlayerlabs/genlayer-py` |

Upstream clones used for review live under `2026-05-genvm/genvm-upstream/` and `genlayer-py-upstream/` and are **gitignored** (large). Reproduce:

```bash
git clone --depth 1 https://github.com/genlayerlabs/genvm.git audits/2026-05-genvm/genvm-upstream
git clone --depth 1 https://github.com/genlayerlabs/genlayer-py.git audits/2026-05-genvm/genlayer-py-upstream
```
