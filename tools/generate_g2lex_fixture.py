#!/usr/bin/env python3
"""Regenerate G2Lex v1 test fixtures from the pinned Python reference.

Run explicitly; tests never import or execute the reference implementation.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ENTRIES = {
    "AA": {"DEFAULT": "ˈɑˌɑ", "NOUN": None},
    "NoneTag": {"None": "n"},
    "empty": "",
    "live": {"DEFAULT": "lˈIv", "VERB": "lˈɪv"},
    "unicode": "naïve",
    "variants": ["first", "second"],
    "word": "__WORD_ONLY__",
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--g2lex-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.g2lex_root))
    from g2lex import TaggedValue, WORD_ONLY
    from g2lex.format import pack_typed

    entries = {}
    for key, value in ENTRIES.items():
        if value == "__WORD_ONLY__":
            entries[key] = WORD_ONLY
        elif isinstance(value, dict):
            entries[key] = TaggedValue(tuple((tag, tuple(sel) if isinstance(sel, list) else sel) for tag, sel in value.items()))
        elif isinstance(value, list):
            entries[key] = tuple(value)
        else:
            entries[key] = value
    args.out.parent.mkdir(parents=True, exist_ok=True)
    zlib_data = pack_typed(entries, record_block_entries=2, key_block_entries=2)
    args.out.write_bytes(zlib_data)
    (args.out.parent / "basic.expected.json").write_text(
        json.dumps({"entries": ENTRIES, "sha256": hashlib.sha256(zlib_data).hexdigest()}, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    none_data = pack_typed(entries, record_block_entries=3, key_block_entries=3, compression="none")
    (args.out.parent / "basic-none.g2lex").write_bytes(none_data)
    overlay = {"AA": "overlay", "empty": "overlay", "onlysecond": "sˈɛkənd", "word": "overlay"}
    (args.out.parent / "overlay.g2lex").write_bytes(
        pack_typed(overlay, record_block_entries=2, key_block_entries=2)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
