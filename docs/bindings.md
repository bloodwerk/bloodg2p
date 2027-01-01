# Python bindings and performance guidance

- `python/bloodg2p` is a ctypes wrapper over the C ABI. It exposes `Engine`,
  `phonemize_prepared`, `Result`/`TokenResult`/`Diagnostic` records and typed
  `EngineError`.
- The ABI reports UTF-8 byte spans; Python converts them explicitly to Unicode
  scalar character offsets (`start_char`, `end_char`) without mixing byte,
  character or grapheme indices.
- Engine handles are closed explicitly and idempotently; context manager usage
  is supported.
- Parallelization guidance: independent sentences may be processed in parallel
  only when the configured lexicon reader/source and provider safety permit it.
  Each engine handle is thread-affine; use one engine per worker unless a
  future shared-safe provider is audited. Output order must be preserved by the
  caller. No parallel speed claims are made without measured evidence.
- Performance is deferred until correctness: a benchmark tool records cold
  startup, throughput, latency percentiles, peak RSS and binary size separately
  for native Blood processing and optional external providers.
