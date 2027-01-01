# Test and benchmark protocol

## Offline test commands

```sh
blood check
blood lint
blood test --skip-tag optional_provider
tools/generate_all_fixtures.sh   # explicit fixture regeneration only, requires pinned local references
python3 tools/check_real_asset_parity.py --probe /tmp/lexicon_probe --g2lex-root ../../wandler/g2lex
tools/check_bindings.sh
python3 tools/run_benchmarks.py
```

- Production tests (`blood test`) run without reference packages, networking,
  or automatic downloads. Fixture generation is separated into `tools/`.
- Golden/differential fixtures pin the reference commit in `refs.lock`. Never
  regenerate expected outputs to silence a failure.
- Property tests use deterministic seeds (`blood test src/property_tests.blood`,
  also executable across seeds via `--seeds`/`--fuzz` when supported by the
  compiler). Malformed-input tests cover UTF-8 bytes, G2Lex truncation, magic,
  schema, section/record checksums, compressed block failure, key offsets and
  resource limits.
- Optional external-provider tests use the locally installed `espeak-ng` CLI
  and are isolated in `src/other_codecs_tests.blood`; dictionary-only tests
  never require eSpeak.
- Real-asset differential checking against the installed `en-us:lexhint` asset
  is a separate optional command and is skipped when the asset is absent.
- Concurrency coverage includes per-thread C ABI/Python engines and provider
  lifecycle tests; output order is preserved by the caller.
- Benchmarks record hardware, compiler version, build flags, warmup,
  repetitions, cold startup, warm throughput, p50/p95/p99, lookup rate, peak
  RSS, binary size and allocations where measurable. Native processing is kept
  separate from external provider time.

## Current evidence

- `blood test`: 42 tests passing (core, G2Lex real/fixture/malformed, resolution,
  language reference goldens, engine, Kokoro golden, other codec goldens,
  property seeds); `blood test src/property_tests.blood --seeds 0:100` passes 100 seeds per property target.
- `tools/check_bindings.sh`: C ABI harness, Python binding tests (including
  explicit UTF-8 byte/character offsets and concurrent separate engines), WASM
  build and native byte-backed probe pass.
- Real asset differential: 8 keys matched against pinned Python `g2lex`.
- Benchmarks: `benchmarks/report.md` records measured numbers for this host.
