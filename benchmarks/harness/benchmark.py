#!/usr/bin/env python3
"""
GenLayer IC benchmark harness — wraps the official CLI for reproducible timings.

Usage:
  python3 harness/benchmark.py --contract contracts/bench_storage.py --rpc URL --iterations 5
  python3 harness/benchmark.py --contract contracts/bench_loop.py --rpc URL --method accumulate --args 50000
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def run_cmd(argv: list[str], env: dict[str, str] | None = None) -> tuple[int, str, str]:
    merged = {**os.environ, **(env or {})}
    p = subprocess.run(argv, capture_output=True, text=True, env=merged, timeout=600)
    return p.returncode, p.stdout, p.stderr


def parse_deploy_address(stdout: str, stderr: str) -> str:
    text = stdout + "\n" + stderr
    # Common patterns: "0x" + 40 hex
    matches = re.findall(r"0x[a-fA-F0-9]{40}", text)
    if not matches:
        raise RuntimeError(f"Could not parse contract address from CLI output:\n{text[:4000]}")
    return matches[-1]


def percentile(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return float("nan")
    k = (len(sorted_vals) - 1) * p
    f = int(k)
    c = min(f + 1, len(sorted_vals) - 1)
    if f == c:
        return sorted_vals[f]
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark GenLayer Intelligent Contracts via CLI")
    parser.add_argument("--contract", required=True, type=Path, help="Path to contract .py")
    parser.add_argument("--rpc", default=os.environ.get("GENLAYER_RPC", ""), help="RPC URL (or set GENLAYER_RPC)")
    parser.add_argument("--iterations", type=int, default=5, help="Timed iterations after deploy")
    parser.add_argument("--method", default="", help="write method name (default: write_many for bench_storage, accumulate for bench_loop)")
    parser.add_argument("--args", nargs="*", default=None, help="Positional args for write/call")
    parser.add_argument(
        "--call-retries",
        type=int,
        default=6,
        help="Retries for transient `genlayer call` RPC failures",
    )
    parser.add_argument(
        "--call-retry-delay",
        type=float,
        default=3.0,
        help="Base delay (seconds) between call retries; grows linearly",
    )
    parser.add_argument(
        "--skip-call",
        action="store_true",
        help="Skip post-write view calls (useful when local RPC read path is unavailable)",
    )
    args = parser.parse_args()

    genlayer = shutil.which("genlayer")
    if not genlayer:
        print("genlayer CLI not found on PATH", file=sys.stderr)
        return 2

    contract_path = args.contract.resolve()
    if not contract_path.is_file():
        print(f"Contract not found: {contract_path}", file=sys.stderr)
        return 2

    rpc = args.rpc.strip()
    if not rpc:
        print("Missing --rpc or GENLAYER_RPC", file=sys.stderr)
        return 2

    stem = contract_path.stem
    default_method = "write_many" if "storage" in stem else "accumulate"
    method = args.method or default_method
    call_args = list(args.args) if args.args is not None else (["1000"] if method == "write_many" else ["50000"])

    def deploy() -> tuple[str, float]:
        print("Deploying contract (this can take several minutes on localnet)...", file=sys.stderr)
        t0 = time.perf_counter()
        code, out, err = run_cmd(
            [genlayer, "deploy", "--contract", str(contract_path), "--rpc", rpc],
        )
        dt = time.perf_counter() - t0
        if code != 0:
            raise RuntimeError(f"deploy failed ({code}): {err or out}")
        addr = parse_deploy_address(out, err)
        return addr, dt

    def bench_write(address: str) -> list[float]:
        times: list[float] = []
        for i in range(args.iterations):
            print(
                f"Timed write {i + 1}/{args.iterations} ({method} args={call_args!r}) — "
                "localnet consensus can take many minutes; do not interrupt unless stuck...",
                file=sys.stderr,
            )
            t0 = time.perf_counter()
            code, out, err = run_cmd(
                [genlayer, "write", "--rpc", rpc, address, method, "--args", *map(str, call_args)],
            )
            dt = time.perf_counter() - t0
            if code != 0:
                raise RuntimeError(f"write failed ({code}): {err or out}")
            times.append(dt)
        return times

    def bench_call(address: str) -> list[float]:
        times: list[float] = []
        view_method = "sum_values" if method == "write_many" else "peek"
        view_args = call_args if view_method == "sum_values" else []
        for i in range(args.iterations):
            print(f"Timed call {i + 1}/{args.iterations} ({view_method})...", file=sys.stderr)
            t0 = time.perf_counter()
            argv = [genlayer, "call", "--rpc", rpc, address, view_method]
            if view_args:
                argv.extend(["--args", *map(str, view_args)])
            code, out, err = run_cmd(argv)
            attempt = 0
            while code != 0 and attempt < args.call_retries:
                attempt += 1
                wait_s = args.call_retry_delay * attempt
                print(
                    f"Call attempt {attempt}/{args.call_retries} failed; retrying in {wait_s:.1f}s...",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
                code, out, err = run_cmd(argv)
            dt = time.perf_counter() - t0
            if code != 0:
                raise RuntimeError(f"call failed ({code}): {err or out}")
            times.append(dt)
        return times

    try:
        ver_s, ver_out, ver_err = run_cmd([genlayer, "--version"])
        cli_version = (ver_out or ver_err).strip() if ver_s == 0 else "unknown"
    except Exception:
        cli_version = "unknown"

    record: dict = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "cli_version": cli_version,
        "rpc_host": rpc,
        "contract": str(contract_path),
        "method": method,
        "args": call_args,
        "iterations": args.iterations,
    }

    try:
        addr, deploy_s = deploy()
        record["contract_address"] = addr
        record["deploy_s"] = deploy_s

        write_times = sorted(bench_write(addr))
        call_times: list[float] = []
        if args.skip_call:
            print("Skipping call benchmark (--skip-call enabled).", file=sys.stderr)
        else:
            call_times = sorted(bench_call(addr))

        def summarize(name: str, vals: list[float]) -> dict:
            return {
                "n": len(vals),
                "p50_s": percentile(vals, 0.50),
                "p95_s": percentile(vals, 0.95),
                "min_s": vals[0],
                "max_s": vals[-1],
                "mean_s": float(statistics.mean(vals)) if vals else float("nan"),
            }

        record["write"] = summarize("write", write_times)
        if call_times:
            record["call"] = summarize("call", call_times)
        else:
            record["call"] = None
        record["ok"] = True
    except Exception as e:
        record["ok"] = False
        record["error"] = repr(e)
        err_l = str(e).lower()
        if any(k in err_l for k in ("password", "keystore", "unlock", "attempts exceeded")):
            print(
                "\nHint: the harness runs `genlayer deploy` without an interactive TTY. "
                "Unlock first so the CLI can sign from the OS keychain:\n"
                "  genlayer account unlock --account default\n"
                "(use your real account name; enter the correct password once), "
                "then re-run this script in the same terminal session.\n",
                file=sys.stderr,
            )

    out_dir = Path(__file__).resolve().parent.parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_file = out_dir / f"benchmark_{stamp}.json"
    out_file.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    json.dump(record, sys.stdout, indent=2)
    sys.stdout.write("\n")
    print(f"Wrote {out_file}", file=sys.stderr)
    return 0 if record.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
