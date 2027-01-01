# WASM and portability

- `examples/wasm_probe.blood` is built with
  `blood build examples/wasm_probe.blood --target wasm32-wasip1 -o bloodg2p.wasm`.
- The probe decodes an embedded base64 G2Lex v1 asset, opens it with the
  byte-backed `G2LexReader.from_bytes`, resolves a dictionary key, and encodes
  Kokoro IDs. It uses no filesystem, no mmap, no network, no threads and no
  native eSpeak provider.
- WASM limitations are explicit: single thread, byte-backed assets only,
  optional eSpeak CLI/FFI unavailable, and callers must pass assets through
  linear memory (no host path access under WASI unless provided separately).
- The same example also builds natively as a portable smoke probe.
