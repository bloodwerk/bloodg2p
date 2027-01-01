# C ABI

Generated header: `blood build bloodg2p --emit cdylib --emit-header bloodg2p.h -o libbloodg2p.so`.

- ABI version: `bg2p_abi_version()` returns `1`.
- Handles: `uint64_t` opaque engine handles; `0` is failure. Free exactly once
  with `bg2p_engine_free`; freeing again returns `-1`. Handles are owned by the
  caller and contain no pointers into caller memory.
- Buffers: all byte buffers are explicit `(pointer, length)` pairs. The library
  writes only into caller-provided buffers. On a too-small buffer the call
  returns `-2` and writes the required byte length through the length out
  parameter; the caller allocates and calls again. No library-owned strings are
  returned and there is no exception unwinding across the boundary.
- Exports:
  - `bg2p_abi_version()`
  - `bg2p_engine_new(default_language)` -> handle or 0
  - `bg2p_engine_free(handle)` -> status
  - `bg2p_phonemize(handle, text, out, out_len)` -> status
  - `bg2p_analyze_json(handle, text, out, out_len)` -> status (UTF-8 JSON with
    unchanged text, symbols, tokens, byte spans, sources and diagnostics)
  - `bg2p_last_error_message(handle, out, out_len)` -> last error status after
    writing the diagnostic; `-2` if the buffer was too small.
- Status codes: `0` ok, `-1` invalid handle, `-2` buffer too small, `-3` unknown;
  positive codes are `1 invalid_utf8`, `2 invalid_span`,
  `3 invalid_configuration`, `4 missing_asset`, `5 corrupt_asset`,
  `6 unsupported_language`, `7 unsupported_alphabet`, `8 unsupported_symbol`,
  `9 unavailable_backend`, `10 unresolved_pronunciation`, `11 resource_limit`,
  `12 io`.
- `tools/check_bindings.sh` builds the library, compiles and runs
  `tools/c_abi_test.c`, runs Python binding tests, and builds the WASM probe.
