# BloodG2P benchmark report

Recorded environment:

- Date: 2027-01-01T13:00:39Z
- Platform: Linux-6.18.33.2-microsoft-standard-WSL2-x86_64-with-glibc2.42 (x86_64)
- CPU: Intel(R) Core(TM) Ultra 7 355
- Logical CPUs: 8
- Python: 3.13.18
- Compiler: `blood 0.0.28 (#de7e0ab5, store vintage #b6a0044a)`
- Build command: `blood build examples/bench.blood --release -o ...`
- Benchmark commands: `bench <iterations>`, `bench_lookup <asset> <key> <iterations>`
- Warmup: 100 corpus iterations inside bench; lookup warmup 100 lookups
- Repetitions: warm corpus 300 iterations over 4 sentences; cold startup 5 runs with 0 iterations
- Backend/profile: native Blood tokenizer+rules engine, alphabet `ipa`, no external provider process in the warm corpus measurement
- Allocations: not measurable with current runtime tooling (`not_measured`)
- Peak RSS (child max, KiB): 2168

## Cold startup (process launch + minimal setup)

Median of 5 runs: 0.913 ms (min 0.829, max 1.001).

## Native warm corpus

| Metric | Value |
| --- | --- |
| Processed sentences | 1200 |
| Warmup sentences | 400 |
| Total time (ns) | 2690482 |
| Throughput (sentences/s) | 446016.73603465845 |
| p50 latency (ns) | 1981 |
| p95 latency (ns) | 3492 |
| p99 latency (ns) | 3693 |
| Sample symbols | kæt ʃɪp foʊn dɑɡ |

## Integer lookup rate

- Asset: `g2lex-en-us-lexhint.g2lex` (path not committed; separate from source control)
- Key: `hello`
- Iterations: 2000
- Total lookup time (ns): 16745822
- Lookup rate (lookups/s): 119432.7755305174
- Found: 1

## Binary size

| Binary | Bytes |
| --- | --- |
| bench (`--release`) | 393336 |
| bench_lookup (`--release`) | 362480 |
| WASM probe (last build, if produced by bindings check) | see `tools/check_bindings.sh` output |

No speed claim is made for machines other than the recorded environment. Native processing is reported separately from any optional eSpeak CLI provider timing.
