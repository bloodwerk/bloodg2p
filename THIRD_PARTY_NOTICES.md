# Third-party notices

BloodG2P original code is licensed under the repository MIT license.
The following reference projects were inspected for behavioral compatibility;
their code, data, and assets remain under their upstream licenses.

| Project | Pinned commit | License | Scope inspected |
|---|---|---|---|
| kokorog2p | 2eea9732903f9bbd06720b3524dd27ed016da70c | Apache-2.0 | prepared text, tokenization, routing, overrides, Kokoro profiles |
| g2lex | e80952dcc35c8fd96414f89c9611beb3a0921a90 | Apache-2.0 | Binary Lexicon v1 container, key index, records, value model |
| lexphon | 1e9cbb1588e11a35db0c236551f5b889c49ba217 | Apache-2.0 | source precedence, IPA selectors, installed assets, provenance |
| kitteng2p | a4ded3de729af118d6ff6026d5c0684e793917e2 | Apache-2.0 | v0.8 and TTS 2 profiles, folding, framing |
| piperg2p | 15c13b7a2fe395e2bf6e1c6171b5dc9631fe90ec | Apache-2.0 | voice config, text and phoneme modes, sentence IDs |
| inflectg2p | f61cb4209eaab5257e4de489162e57e428734fb1 | Apache-2.0 | v2 inventory, strict validation, VITS framing |
| g2lex-data | cb367ee11f0c47334de59ade6f722c27d7c71285 | Apache-2.0 | manifests, releases, hashes, provenance sidecars |
| espeakng-runtime | 96be60546cda1983e4ff0e4672c1ef88241a85fc | Apache-2.0 | runtime lifecycle, backend selection, diagnostics |

No upstream assets are copied into this repository. Runtime assets are expected
to be provisioned separately with verified manifests.
