# Blood toolchain

## Identified toolchain

- Compiler: `blood 0.0.30 (#b47e811c, store vintage #0a10e4f8)`
- Installed executable: `/nix/store/hl0b3fc12knkypbpvag7ixm0i98kd3qa-blood-0.0.30/bin/blood`
- Local source tree available at `/home/nahrstaedt/src/blood` (workspace, not a Git checkout; no commit SHA available).
- Project language package: Blood, version pinned to `0.0.30` in `package.blood`.
- Build/check/test commands: `blood check`, `blood lint`, `blood test`, `blood build ENTRY -o OUT`.
- The package itself is MIT licensed. Reference repositories are Apache-2.0.

## Probe results

A temporary library and executable were created with `blood new /tmp/blood-probe --lib`
and compiled with the installed compiler. The program validated and wrote UTF-8 text,
and a sibling test passed (`listed=0 picked=1 executed=1 passed=1 failed=0`).

| Capability | Status | Evidence |
|---|---|---|
| UTF-8 validation and text | supported | `std.bytes.validate_utf8`, `std.text.decode_char`, `std.text.char_indices`, `std.text.Chars`; probe built and ran with German, emoji, and Korean text |
| Slices and byte views | supported | `str.byte`, `str.is_char_boundary`, `Bytes.view_of`, slice indexing with checked boundaries |
| Error handling | supported | typed `fails { ... }`, `?`, `catch`, `??`; probe handled `std.Malformed` |
| Allocation and containers | supported | `Vec`, `Bytes`, `Map`, `Set`, `OrderedMap`; no GC required |
| File I/O | supported | `std.sys.Fs` under `std.sys.Host`; `need { std.sys.Fs }` |
| Integer arithmetic | supported | checked default plus `@overflow(wrap)` where explicitly needed |
| Modules and namespaces | supported | one namespace per package, `namespace` in standalone scripts |
| Tests | supported | `blood test`, sibling `*_tests.blood`, inline tests, property/fuzz flags |
| FFI and C ABI | supported by compiler | `extern service`, `@export`, `@repr(C)`, `@derive(abi.C)`, `provide { std.os.Libc }` with FFI permission; not exercised in a runtime probe |
| mmap | available, untested | `std.os.mmap_ro`, `std.os.mmap_ro_fd`; byte-backed reading chosen first |
| Compression | supported | `std.compress.deflate.inflate_zlib` and `deflate_zlib_level` available for G2Lex zlib blocks |
| Compile-time constants | supported | `const` declarations and array lengths; no arbitrary compile-time evaluator assumed |
| Threads and tasks | available, untested | `std.tasks` with cancellation; thread safety checked per provider; WASM is single-threaded |
| WASM | supported | `blood build /tmp/blood-probe/main.blood --target wasm32-wasip1 -o main.wasm` produced a 13831-byte module |
| SHA-256 | supported, pre-alpha | `std.crypto.sha256` is used for G2Lex section verification; the compiler marks this module unaudited |

## Build and test commands

```sh
blood check
blood lint
blood test
blood build bloodg2p.cli -o /tmp/bloodg2p
```

Offline operation is the default for all tests. Fixture generation is a separate
tooling step and is never invoked by library tests.
