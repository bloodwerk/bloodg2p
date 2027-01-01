# Test report

Environment: Blood `0.0.28` (`#de7e0ab5`, store vintage `#b6a0044a`), Linux
x86_64 (WSL2), local `espeak-ng` 1.52.0.1 optional provider, installed
`en-us:lexhint` asset `g2lex-en-us-lexhint.g2lex` (2026.09.12) kept outside the
repository.

## Commands and results

| Command | Result |
| --- | --- |
| `blood check` | `ok: check` |
| `blood lint` | `ok: 0 lint findings` (warnings/advice categories configured in `blood-lint.json`) |
| `blood test` | 42/42 tests passed |
| `blood test --skip-tag optional_provider` | 41/41 offline tests passed |
| `blood test src/property_tests.blood --seeds 0:100` | 100 cases per property target passed (200 total) |
| `tools/check_bindings.sh` | C ABI harness `C ABI OK`; 3 Python binding tests passed; WASM build and native byte-backed probe exited 0 |
| `blood build examples/minimal.blood ...` and run | `IPA: kæt ʃɪp! ɡʁyːsə`; Kokoro IDs `53 72 62 131 102 58 5 92 128 67 61 83` |
| `tools/check_real_asset_parity.py` | 8/8 keys matched against pinned Python `g2lex` on the installed licensed asset |
| `tools/generate_all_fixtures.sh` | deterministic regeneration verified by SHA-256 for g2lex, language, Kokoro and codec goldens |

## Coverage summary

- Core: empty/ASCII/German/decomposed/emoji/CJK/Korean/tie-bar/mixed-script
  round trips, punctuation/whitespace retention, invalid spans, malformed UTF-8,
  determinism, lossless pronunciation, static capabilities and error codes.
- G2Lex v1: zlib and uncompressed fixtures, typed values (scalar, ordered
  variants, tagged, explicit null, word-only, missing), front-coded key index,
  bounded cache, truncation, bad magic/schema, section hash mismatch, targeted
  record CRC, compressed-block and key-offset corruption, resource limit, and
  real licensed asset differential parity.
- Resolution/assets: ordered layer precedence, null no-fallthrough, selectors,
  membership, language/alphabet filtering, explicit case aliasing, generic IPA
  rejection, offline asset states (declared/installed/verified/missing/corrupt).
- Languages/routing: 20 German rule golden cases and 14 English heteronym
  golden cases from pinned Python references, narrow English rule tests,
  explicit spans, allowlists, opt-in auto routing, token-aligned overrides,
  annotations and diagnostics.
- Kokoro: 16 pinned Python golden cases, profile metadata, folding, sentence
  frames, unknown-symbol diagnostics, override + mixed-language end-to-end IDs.
- Other codecs/providers: 16 pinned golden cases across Kitten v0.8, Kitten TTS2
  (nano/pico/mini), Inflect v2 and Piper; strict/policy errors; Piper config,
  text-mode flag, sentence frames, raw blocks; eSpeak CLI lifecycle, version,
  fallback and explicit native-FFI unavailability.
- Bindings/portability: C ABI opaque handle/buffer/error-code harness, Python
  character-offset and error/close tests, concurrent separate-engine test, WASM
  byte-backed probe build and native execution.
- Performance: `benchmarks/report.md` records measured host hardware, compiler,
  cold startup, warm corpus throughput and percentiles, lookup rate, peak RSS
  and binary sizes; allocation counts are explicitly not measured.

## Compatibility evidence

- G2Lex fixture sha256 in `tests/fixtures/g2lex/basic.expected.json`.
- Real asset differential command:
  `PYTHONPATH=../../wandler/g2lex python3 tools/check_real_asset_parity.py --probe ...`
  compared normalized values from this Blood reader and Python `g2lex` for
  `hello`, `world`, `cat`, `the`, `pronunciation`, `hello world`, `Nothing`,
  `water`.
- German and heteronym goldens are generated from pinned `kokorog2p` and the
  golden fixture remains separate from test execution.
- Kokoro, Kitten, Inflect and Piper goldens are generated from pinned Python
  references with commit SHAs in `refs.lock`.

## Unverified or not claimed

- Native eSpeak FFI is deliberately not linked in this build and is verified to
  return `UnavailableBackend`.
- No performance claims outside the recorded host; no parallel provider
  throughput claim.
- Cross-platform native runtime behavior beyond Linux x86_64 is not verified;
  WASM build/execute is verified via the byte-backed probe.
