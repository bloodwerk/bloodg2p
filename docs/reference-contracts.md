# Reference contract matrix

| Reference | Behavioral contract used | Key source paths | License |
|---|---|---|---|
| kokorog2p | Prepared-text requests, deterministic tokenization, language spans, explicit routing/overrides, model profile separation | `kokorog2p/tokenization.py`, `types.py`, `language_routing.py`, `vocab.py`, `en/`, `de/` | Apache-2.0 |
| g2lex | `G2LX` magic, schema 1, `g2lex.lexicon.v1`, big-endian header/TOC, SHA-256 sections, `FCI1` front-coded keys, `TAG1`, `RDIR` record directory, typed records, zlib/none blocks | `g2lex/format.py`, `key_index.py`, `record_store.py`, `value.py`, `docs/binary-format-v1.md` | Apache-2.0 |
| lexphon | Ordered sources, first raw-key presence, null/tagged no-fallthrough, selectors, installed vs verified assets, provenance | `lexphon/layers.py`, `resolver.py`, `store.py`, `provenance.py`, `profiles.toml` | Apache-2.0 |
| kitteng2p | v0.8 and TTS 2 profiles, folding, annotation projection, `(0, *ids, 10, 0)` framing, duplicate/dropped symbols | `kitteng2p/codec.py`, `profiles.py`, `tts2.py`, `context.py` | Apache-2.0 |
| piperg2p | Voice config mapping, text vs eSpeak phoneme types, sentence-scoped IDs, raw phoneme blocks | `piperg2p/config.py`, `frontend.py`, `codec.py`, `raw_blocks.py` | Apache-2.0 |
| inflectg2p | Inflect v2 strict inventory, prepared English text, VITS blank framing | `inflectg2p/codec.py`, `frontend.py`, `symbols.py` | Apache-2.0 |
| g2lex-data | Release manifests, asset SHA-256, provenance sidecars, licensing | `g2lex_data/` (manifests and release tooling) | Apache-2.0 |
| espeakng-runtime | Explicit lifecycle, backend selection, version reporting, diagnostics | `espeakng_runtime/` | Apache-2.0 |

Unknown or unsupported behavior is rejected with a typed diagnostic; it is not
silently substituted with another backend.
