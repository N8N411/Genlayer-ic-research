# Benchmark result JSON files

The harness writes `benchmark_<UTC-timestamp>.json` here when you run:

```bash
python3 harness/benchmark.py --contract contracts/bench_storage.py --rpc "$GENLAYER_RPC"
```

**For the GenLayer Portal:** push these JSON files to your **public** GitHub branch so stewards can open:

`https://github.com/N8N411/genlayer-ic-research/tree/main/benchmarks/results` (after you push this repo under that name)

Alternatively, paste the JSON into a **GitHub Gist** and use the gist URL as evidence.

`*.json` in this directory is listed in `.gitignore` so secrets are not forced into git by mistake — **remove those lines from `.gitignore` temporarily** if you want benchmark artifacts committed, or use `git add -f benchmarks/results/yourfile.json`.
