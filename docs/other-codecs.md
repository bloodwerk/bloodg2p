# Other codecs and optional providers

- Kitten v0.8: pinned compatibility inventory (last-index duplicate semantics),
  direct symbol encoding, dropped-symbol diagnostics, `(0, *ids, 10, 0)` framing.
- Kitten TTS 2: separate `nano`/`pico` (v1 vocabulary/folding) and `mini` (v2
  vocabulary/folding plus extra mappings), explicit supported-language sets,
  identical `(0, *ids, 10, 0)` framing.
- Piper: parsed voice configuration (`audio.sample_rate`, `num_symbols`,
  `num_speakers`, `phoneme_type`, `espeak.voice`, source `language`,
  `phoneme_id_map`), strict control symbols `^`, `_`, `$`, ordinary framing
  `BOS + PAD + (phoneme + PAD)* + EOS`, explicit missing-symbol policies
  (`error`, `warn`, `ignore`), sentence-scoped frames, `text` vs `espeak`
  recognition, and `[[raw phoneme]]` block parsing. Source language and
  configured eSpeak voice remain distinct fields.
- Inflect v2: strict inventory (unknown or empty symbol fails), VITS blank
  framing `[0, id1, 0, id2, 0, ...]`.
- eSpeak NG: optional provider with explicit lifecycle (`close` is idempotent),
  version probing, CLI mode, explicit unavailable native-FFI mode, thread-safety
  diagnostic (`true` for per-call CLI processes, `false` for native FFI), and
  explicit fallback diagnostics when a fallback is deliberately supplied.

Golden cases in `tests/fixtures/codecs/golden.tsv` are generated from the pinned
Python references by `tools/generate_other_codec_fixture.py`. The optional eSpeak
test uses the locally installed `espeak-ng` CLI and never downloads assets.
