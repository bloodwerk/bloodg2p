# Architecture

BloodG2P is a native Blood library whose core is model-independent. Kokoro,
Kitten, Piper and Inflect are optional codecs in a separate layer; none of them
alters linguistic lookup or silently substitutes another alphabet or backend.

## Data flow

```text
prepared UTF-8 text + options + spans + annotations + overrides
  -> validate UTF-8 and source spans
  -> deterministic lossless tokenization (byte spans)
  -> explicit language routing (default, spans, opt-in allowlisted auto routing)
  -> pronunciation resolution
       override spans -> ordered G2Lex layers -> native rules -> provider hook
  -> structured Result (unchanged text, tokens, pronunciations, diagnostics, trace)
  -> optional model codec -> model-facing symbols / IDs / sentence frames
```

## Module ownership

- `src/errors.blood`: one shared typed `Error` with stable error codes and messages.
- `src/span.blood`, `src/token.blood`, `src/phonemes.blood`: UTF-8 span validation,
  lossless tokenization, source reconstruction and lossless pronunciation records.
- `src/capabilities.blood`: static offline capability inspection; no provider
  initialization or asset I/O.
- `src/g2lex.blood`: native G2Lex Binary Lexicon v1 reader (header, TOC, section
  hashes, front-coded key index, tags, record directory, zlib/none blocks,
  bounded last-block cache, resource limits, typed value model).
- `src/assets.blood`: offline asset registry, SHA-256 verification and explicit
  declared/installed/verified/missing/corrupt states. Network provisioning is
  delegated to Lexphon and is never performed by this library.
- `src/resolution.blood`: ordered Lexicon layers, language/alphabet checks,
  first raw-key presence semantics, explicit null handling, selector resolution,
  case-alias policy, provenance and decision traces.
- `src/routing.blood`: explicit default language, allowlist, language spans,
  annotations, token-aligned overrides and rejection of sub-token splits.
- `src/languages.blood`: narrow German rule port and English heteronym resolver
  plus limited native English rules.
- `src/engine.blood`: `Request`/`Result` engine with source precedence,
  diagnostics, strict/partial unresolved handling and unchanged source text.
- `src/codecs.blood`, `src/kokoro.blood`, `src/kitten.blood`, `src/inflect.blood`,
  `src/piper.blood`: model-facing codecs; vocabularies generated from pinned
  references into `src/kokoro_vocab.blood` and `src/codec_tables.blood`.
- `src/providers.blood`: optional eSpeak NG provider lifecycle, version identity,
  CLI mode, explicit unavailable native-FFI mode and fallback diagnostics.
- `src/capi.blood`: stable C ABI v1 with opaque `u64` handles, caller buffers,
  explicit lengths, status codes and an ownership-free boundary.
- `python/bloodg2p`: ctypes bindings that convert byte spans to Unicode scalar
  character offsets explicitly.
- `examples/wasm_probe.blood`: byte-backed WASM probe (embedded G2Lex fixture,
  no filesystem/mmap/network/native provider).
- `tools/`: fixture generators, differential checks, bindings check and
  benchmark runner. Production code never calls these tools.

## Ownership and resource rules

- Text and tokens keep UTF-8 byte offsets. Python adapters expose separate
  `start_byte`/`end_byte` and `start_char`/`end_char` fields. No code mixes byte,
  Unicode scalar or grapheme indices.
- `Engine` owns its configured lexicon stack. G2Lex readers own a validated byte
  buffer; normal lookup decodes only the addressed key block and record block.
  Caches are bounded by configuration and each G2Lex open validates all required
  section hashes and layout invariants.
- `AssetStore` never downloads. Verification requires an explicit expected
  SHA-256; corrupt or missing assets are errors, not fallthrough.
- Unresolved words become explicit diagnostics in partial results by default;
  strict mode returns `UnresolvedPronunciation`.
- Codecs report dropped/missing/unrepresentable symbols in diagnostics. Inflect
  v2 rejects unknown symbols instead of dropping.
- The C ABI has no library-owned returned strings; callers supply buffers and
  lengths, and only opaque engine handles need explicit free.

## Invariants

- Original prepared text is preserved in `Result.text`; token spans reconstruct
  it exactly.
- First raw-key presence wins across ordered lexicon layers: null, null-selector
  and membership-only records never fall through.
- No automatic download, no ONNX inference, no audio synthesis, and no general
  written-to-spoken expansion.
- Configuration errors, missing/corrupt assets, unsupported languages/alphabets,
  unavailable backends, unresolved words and resource limits remain distinct.
