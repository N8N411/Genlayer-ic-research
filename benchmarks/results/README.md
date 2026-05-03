# Benchmark result JSON files

The harness writes `benchmark_<UTC-timestamp>.json` here when you run:

```bash
python3 harness/benchmark.py --contract contracts/bench_storage.py --rpc "$GENLAYER_RPC"
```

To keep benchmark JSON in version control, use `git add -f benchmarks/results/yourfile.json` (see root `.gitignore`: `*.json` here is ignored by default so runs are not committed accidentally).
