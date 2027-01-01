# Fixtures

Fixtures are committed generated artifacts; tests read them and never invoke
Python reference packages. Regenerate explicitly with `tools/generate_all_fixtures.sh`
(uses the pinned checkouts under `../../wandler` by default; set `WANDLER_ROOT`
to override). Never regenerate expected outputs merely to make a failing test
pass.

- `g2lex/basic.g2lex`, `basic-none.g2lex`, `overlay.g2lex`: G2Lex v1 produced by
  pinned `tools/generate_g2lex_fixture.py`.
- `g2lex/malformed/*.g2lex`: targeted corruptions preserving file layout and
  outer section digests, made by `tools/generate_malformed_g2lex.py`.
- `languages/golden.tsv`: German rule and English heteronym reference cases
  from `tools/generate_language_fixture.py`.
- `kokoro/golden.tsv`: Kokoro v1.0 conversion/ID cases from
  `tools/generate_kokoro_fixture.py`; vocabulary table in `src/kokoro_vocab.blood`
  from `tools/generate_kokoro_vocab.py`.
- `codecs/golden.tsv`: Kitten v0.8, Kitten TTS 2 (nano/pico/mini), Inflect v2
  and Piper cases from `tools/generate_other_codec_fixture.py`; Piper fixture
  config in `piper/voice.json`.
- Real installed Lexphon assets are never copied into this repository. The
  optional differential check `tools/check_real_asset_parity.py` reads a local
  asset when available and skips cleanly when absent.
