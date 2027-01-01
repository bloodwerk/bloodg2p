# Limitations and explicit non-goals

## Toolchain and platform

- Developed against Blood `0.0.30` on Linux x86_64. WASM is verified by build
  and a byte-backed native probe; cross-platform runtime behavior beyond this is
  not claimed.
- `std.crypto.sha256` is used for G2Lex section verification; the compiler marks
  that module pre-alpha and unaudited.
- The local compiler source tree was a workspace checkout without Git metadata,
  so no compiler commit SHA is available; the version string is recorded in
  `docs/toolchain.md`.

## G2Lex and assets

- G2Lex support is reader-only and byte-backed: files are read into memory with
  configurable limits; mmap lazy mapping is not implemented. No writer/compiler
  is implemented.
- Manifest parsing validates required v1 identity/fields; it does not interpret
  every optional source metadata field beyond the reserved identity checks.
- Asset provisioning and catalog networking remain delegated to Lexphon. There
  is no manifest file loader for arbitrary catalog sidecars; provenance
  sidecars are reported unavailable rather than fabricated.
- `Output`/artifact provenance sidecars are not synthesized when absent.

## Languages

- German rules are a narrow port of KokoroG2P's upstream rule fallback and
  preserve its quirks (including stress-free output and simple length rules).
- English native rules are intentionally narrow; dictionary-backed resolution
  and the contextual heteronym resolver cover declared cases only. Other
  languages are not claimed.

## Codecs and providers

- Kokoro supports `kokoro-1.0` only (base 178-entry vocabulary). v1.1 Chinese,
  v1.1 German, Nabra and Wayu Thai vocabularies are not implemented.
- Kitten v0.8 and TTS 2 nano/pico/mini codecs are implemented at the codec level;
  language-specific phonemization is supplied by the caller or lexicon.
- Piper supports validated voice configs, precomputed phoneme encoding, text vs
  eSpeak mode recognition, raw blocks and sentence frames. It does not ship a
  full Piper text normalization backend; text mode callers supply phoneme
  symbols via the configured pipeline.
- Inflect v2 is a strict codec with blank framing; it does not bundle eSpeak or
  pronunciation assets.
- eSpeak NG CLI is optional and spawns a process per call; native FFI is not
  linked in this build and returns an explicit unavailable-backend error.
  Full parallel-provider benchmarking is not claimed.
- C ABI v1 wraps the native rules engine; it does not yet expose configured
  lexicon stacks or provider configuration through the C boundary.

## Performance

- Benchmarks are single-host measurements in `benchmarks/report.md`; no claims
  are made for other hardware or configurations. Allocation counts are not
  measurable with current tooling and are reported as not measured.
- Concurrency is safe for separate per-thread engines; shared engine handles are
  intentionally thread-affine. Sentence-level parallel scheduling is left to the
  caller.
