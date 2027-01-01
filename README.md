# BloodG2P

Native, model-independent grapheme-to-phoneme library in Blood, covering the
implementation brief from toolchain/reference audit through the model codecs,
bindings and WASM portability path.

## Quick start

Requirements: Blood `0.0.30` and (for C/Python checks) a C compiler and Python 3.
The library itself has no mandatory external runtime for dictionary/rule
operation.

```sh
blood check
blood lint
blood test --skip-tag optional_provider
blood build examples/minimal.blood -o /tmp/bloodg2p-minimal
/tmp/bloodg2p-minimal
```

Expected minimal output:

```text
IPA: kæt ʃɪp! ɡʁyːsə
Kokoro symbols: kætʃɪp!ɡʁysə
Kokoro IDs: 53 72 62 131 102 58 5 92 128 67 61 83
```

Fixture regeneration is explicit and separate from tests:

```sh
tools/generate_all_fixtures.sh
```

Optional checks:

```sh
tools/check_bindings.sh
python3 tools/run_benchmarks.py
blood test --seeds 0:100 src/property_tests.blood
blood test src/optional_provider_tests.blood
```

## What is implemented

- Checked UTF-8 spans, deterministic lossless tokenization, typed errors,
  diagnostics, annotations and lossless pronunciation records.
- Native G2Lex Binary Lexicon v1 reader (header/TOC/section hashes, front-coded
  keys, typed values, tags, zlib/none blocks, bounded cache, limits).
- Offline asset states and layered resolution with first raw-key presence,
  explicit null no-fallthrough, selectors, language/alphabet checks, case alias
  policy, provenance and actionable diagnostics.
- Explicit English/German routing, spans, opt-in allowlisted auto routing,
  token-aligned overrides, unresolved diagnostics and strict mode.
- Narrow German reference rule port and English heteronym resolver with pinned
  golden fixtures; source labels distinguish lexicon, rules, heteronym,
  override and unresolved output.
- Kokoro v1.0 codec and profiles with 16 pinned golden cases, folding, framing,
  dropped-symbol diagnostics and sentence frames.
- Kitten v0.8 and TTS 2 (nano/pico/mini), Inflect v2 and Piper codecs with
  pinned golden cases; optional eSpeak NG CLI provider with lifecycle/version/
  fallback diagnostics.
- C ABI v1 with emitted header, opaque handles, explicit buffers/lengths,
  status codes and a C test harness. Python ctypes bindings convert byte spans
  explicitly to Unicode scalar character offsets. WASM byte-backed probe.
- Malformed fixtures, deterministic property tests, real-asset differential
  check, benchmark tooling and CI.

## Documentation

- [`docs/toolchain.md`](docs/toolchain.md) - toolchain probes and commands
- [`docs/reference-contracts.md`](docs/reference-contracts.md) - reference matrix
- [`docs/architecture.md`](docs/architecture.md) - module ownership and data flow
- [`docs/languages.md`](docs/languages.md) - language coverage and routing
- [`docs/kokoro.md`](docs/kokoro.md) - Kokoro v1.0 profile and codec
- [`docs/other-codecs.md`](docs/other-codecs.md) - Kitten, Piper, Inflect, eSpeak
- [`docs/abi.md`](docs/abi.md), [`docs/bindings.md`](docs/bindings.md), [`docs/wasm.md`](docs/wasm.md)
- [`docs/testing.md`](docs/testing.md), [`docs/test-report.md`](docs/test-report.md)
- [`docs/limitations.md`](docs/limitations.md) - explicit uncovered behavior
- [`benchmarks/report.md`](benchmarks/report.md) - measured host report

## Licensing

Original BloodG2P code is MIT licensed (see `LICENSE`). Reference projects and
generated compatibility tables are Apache-2.0 with attribution in
`THIRD_PARTY_NOTICES.md` and `NOTICE`; no third-party runtime assets are
committed. Provisioning remains explicit and offline lookup never downloads.
