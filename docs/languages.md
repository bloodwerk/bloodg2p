# Language rules and routing

## Declared coverage

- `en-US` / `en`: dictionary-backed resolution through configured G2Lex layers,
  contextual heteronym resolution for `minute`, `bow`, `bass`, `lead`, `does`,
  `refuse` and `learned`, and a narrow native rule fallback for ASCII-letter
  words with basic English digraph, silent-e and short-vowel rules.
- `de-DE` / `de`: dictionary-backed resolution plus a port of the KokoroG2P
  German rule fallback (`kokorog2p/de/g2p.py`, Apache-2.0). Twenty golden cases
  generated from the pinned reference are checked in
  `tests/fixtures/languages/golden.tsv`.

## Uncovered behavior

The native English rule fallback is intentionally narrow and does not claim
full English coverage or reference parity. English words outside the configured
lexicon and heteronym rules should be resolved through a provisioned lexicon or
an explicitly configured provider. Other languages are not claimed.

The German port reproduces the upstream rule fallback's narrow behavior,
including its stress-free output and simple vowel-length heuristics; it is not a
general German grapheme-to-phoneme model.

## Routing and overrides

Explicit default language and hard allowlists are always applied. Automatic
routing is opt-in and only selects an allowlisted compatible candidate.
Overrides are span-based and must align to complete token spans. Sub-token
overrides are explicitly rejected with `InvalidSpan` rather than split silently.
Unresolved words are reported as partial results with diagnostics by default;
strict mode returns `UnresolvedPronunciation`.
