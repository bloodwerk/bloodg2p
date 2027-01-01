#!/usr/bin/env python3
"""Build and run reproducible native BloodG2P benchmarks, recording environment."""
from __future__ import annotations
import argparse, json, os, platform, resource, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path

def parse_kv(text: str) -> dict[str, str]:
    result = {}
    for line in text.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            result[key.strip()] = value.strip()
    return result

def cpu_model() -> str:
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or "unknown"

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--report", type=Path, default=None)
    p.add_argument("--warm-iterations", type=int, default=300)
    p.add_argument("--lookup-iterations", type=int, default=2000)
    p.add_argument("--cold-runs", type=int, default=5)
    a = p.parse_args()
    root = a.root.resolve()
    report_path = a.report or (root / "benchmarks/report.md")
    out_dir = Path(tempfile.mkdtemp(prefix="bloodg2p-bench-"))
    bench = out_dir / "bench"
    lookup = out_dir / "bench_lookup"
    build_cmd = ["blood", "build", "examples/bench.blood", "--release", "-o", str(bench)]
    subprocess.run(build_cmd, cwd=root, check=True, capture_output=True, text=True)
    subprocess.run(["blood", "build", "examples/bench_lookup.blood", "--release", "-o", str(lookup)], cwd=root, check=True, capture_output=True, text=True)
    blood_version = subprocess.run(["blood", "--version"], cwd=root, capture_output=True, text=True, check=True).stdout.strip()

    cold_times = []
    for _ in range(a.cold_runs):
        started = time.perf_counter()
        result = subprocess.run([str(bench), "0"], cwd=root, check=True, capture_output=True, text=True)
        cold_times.append((time.perf_counter() - started) * 1000.0)
    time_cmd = shutil.which("time")
    rss_file = out_dir / "rss.txt"
    if time_cmd:
        warm = subprocess.run([time_cmd, "-f", "%M", "-o", str(rss_file), str(bench), str(a.warm_iterations)], cwd=root, check=True, capture_output=True, text=True)
        rss_after_warm = int(rss_file.read_text(encoding="utf-8").strip())
    else:
        warm = subprocess.run([str(bench), str(a.warm_iterations)], cwd=root, check=True, capture_output=True, text=True)
        rss_after_warm = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    warm_metrics = parse_kv(warm.stdout)

    default_asset = Path(os.environ.get("BLOODG2P_BENCH_LEXICON", "/home/nahrstaedt/.local/share/lexphon/assets/en-us__lexhint/2026.09.12/g2lex-en-us-lexhint.g2lex"))
    fixture = root / "tests/fixtures/g2lex/basic-none.g2lex"
    found_flag = "1"
    if default_asset.exists():
        lookup_path = default_asset
        lookup_key = "hello"
    else:
        lookup_path = fixture
        lookup_key = "word"
    lookup_result = subprocess.run([str(lookup), str(lookup_path), lookup_key, str(a.lookup_iterations)], cwd=root, check=True, capture_output=True, text=True)
    lookup_metrics = parse_kv(lookup_result.stdout)
    if lookup_metrics.get("lookup_found") != "1":
        lookup_path = fixture
        lookup_key = "word"
        lookup_result = subprocess.run([str(lookup), str(lookup_path), lookup_key, str(a.lookup_iterations)], cwd=root, check=True, capture_output=True, text=True)
        lookup_metrics = parse_kv(lookup_result.stdout)
    rss_kb = rss_after_warm
    report = f"""# BloodG2P benchmark report

Recorded environment:

- Date: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
- Platform: {platform.platform()} ({platform.machine()})
- CPU: {cpu_model()}
- Logical CPUs: {os.cpu_count()}
- Python: {platform.python_version()}
- Compiler: `{blood_version}`
- Build command: `blood build examples/bench.blood --release -o ...`
- Benchmark commands: `bench <iterations>`, `bench_lookup <asset> <key> <iterations>`
- Warmup: 100 corpus iterations inside bench; lookup warmup 100 lookups
- Repetitions: warm corpus {a.warm_iterations} iterations over 4 sentences; cold startup {a.cold_runs} runs with 0 iterations
- Backend/profile: native Blood tokenizer+rules engine, alphabet `ipa`, no external provider process in the warm corpus measurement
- Allocations: not measurable with current runtime tooling (`not_measured`)
- Peak RSS (child max, KiB): {rss_kb}

## Cold startup (process launch + minimal setup)

Median of {a.cold_runs} runs: {statistics.median(cold_times):.3f} ms (min {min(cold_times):.3f}, max {max(cold_times):.3f}).

## Native warm corpus

| Metric | Value |
| --- | --- |
| Processed sentences | {warm_metrics.get('processed_sentences', 'n/a')} |
| Warmup sentences | {warm_metrics.get('warmup_sentences', 'n/a')} |
| Total time (ns) | {warm_metrics.get('total_ns', 'n/a')} |
| Throughput (sentences/s) | {warm_metrics.get('throughput_sentences_per_sec', 'n/a')} |
| p50 latency (ns) | {warm_metrics.get('p50_ns', 'n/a')} |
| p95 latency (ns) | {warm_metrics.get('p95_ns', 'n/a')} |
| p99 latency (ns) | {warm_metrics.get('p99_ns', 'n/a')} |
| Sample symbols | {warm_metrics.get('sample_symbols', 'n/a')} |

## Integer lookup rate

- Asset: `{lookup_path.name}` (path not committed; separate from source control)
- Key: `{lookup_key}`
- Iterations: {lookup_metrics.get('lookup_iterations', 'n/a')}
- Total lookup time (ns): {lookup_metrics.get('lookup_total_ns', 'n/a')}
- Lookup rate (lookups/s): {lookup_metrics.get('lookups_per_sec', 'n/a')}
- Found: {lookup_metrics.get('lookup_found', 'n/a')}

## Binary size

| Binary | Bytes |
| --- | --- |
| bench (`--release`) | {bench.stat().st_size} |
| bench_lookup (`--release`) | {lookup.stat().st_size} |
| WASM probe (last build, if produced by bindings check) | see `tools/check_bindings.sh` output |

No speed claim is made for machines other than the recorded environment. Native processing is reported separately from any optional eSpeak CLI provider timing.
"""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    print(report)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
