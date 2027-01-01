#!/usr/bin/env python3
"""Differential check against a licensed installed G2Lex asset and pinned Python reader."""
from __future__ import annotations
import argparse, subprocess, sys
from pathlib import Path

WORDS = ["hello", "world", "cat", "the", "pronunciation", "hello world", "Nothing", "water"]
DEFAULT_ASSET = Path("/home/nahrstaedt/.local/share/lexphon/assets/en-us__lexhint/2026.09.12/g2lex-en-us-lexhint.g2lex")

def normalize(value):
    from g2lex import WORD_ONLY, TaggedValue
    if value is None:
        return None
    if value is WORD_ONLY:
        return "<word-only>"
    if isinstance(value, str):
        return value
    if isinstance(value, tuple):
        return value[0] if value else "<null>"
    if isinstance(value, TaggedValue):
        for tag, selector in value.items:
            if tag == "DEFAULT":
                return first_selector(selector)
        return first_selector(value.items[0][1]) if value.items else "<null>"
    return "<other>"

def first_selector(selector):
    if selector is None:
        return "<null>"
    if isinstance(selector, str):
        return selector
    if isinstance(selector, tuple):
        return selector[0] if selector else "<null>"
    return str(selector)

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--probe", type=Path, required=True)
    p.add_argument("--g2lex-root", type=Path, required=True)
    p.add_argument("--asset", type=Path, default=DEFAULT_ASSET)
    a = p.parse_args()
    if not a.asset.exists():
        print(f"real asset unavailable, skipped: {a.asset}")
        return 0
    sys.path.insert(0, str(a.g2lex_root))
    import g2lex
    out = subprocess.run([str(a.probe), str(a.asset), *WORDS], check=True, capture_output=True, text=True).stdout
    lines = out.splitlines()
    assert len(lines) == len(WORDS), (len(lines), len(WORDS))
    checked = 0
    with g2lex.open(a.asset) as lexicon:
        for word, line in zip(WORDS, lines):
            key, sep, got = line.partition("\t")
            assert sep == "\t" and key == word
            raw = lexicon.get(word)
            expected = "<missing>" if raw is None else normalize(raw)
            assert got == expected, (word, got, expected)
            checked += 1
    print(f"real asset differential OK: {checked} keys matched ({a.asset.name})")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
