#!/usr/bin/env python3
"""Generate reference-backed German rule and English heteronym golden cases."""
from __future__ import annotations
import argparse, sys
from pathlib import Path

GERMAN = [
    "hallo", "welt", "straße", "katze", "ich", "buch", "zeitung", "schön",
    "mutter", "vater", "deutsch", "spiel", "stunde", "kind", "tag", "hund",
    "wasser", "schule", "berlin", "münchen",
]
HETERONYMS = [
    ("minute", "", "later"), ("minute", "", "difference"),
    ("bow", "polite", ""), ("bow", "", "arrow"),
    ("bass", "caught", ""), ("bass", "", "guitar"),
    ("lead", "", "weight"), ("lead", "", "actor"),
    ("does", "several", ""), ("does", "", "he"),
    ("refuse", "the", ""), ("refuse", "can", ""),
    ("learned", "", "professor"), ("learned", "had", ""),
]

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--kokorog2p-root", type=Path, required=True)
    p.add_argument("--g2lex-root", type=Path, required=True)
    p.add_argument("--lexphon-root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    sys.path.insert(0, str(a.kokorog2p_root))
    sys.path.insert(0, str(a.g2lex_root))
    sys.path.insert(0, str(a.lexphon_root))
    from kokorog2p.de.g2p import GermanG2P
    from kokorog2p.en.heteronyms import resolve_english_heteronym
    obj = GermanG2P.__new__(GermanG2P)
    lines = ["# kind\tinput\tleft\tright\texpected\trule_id"]
    for word in GERMAN:
        lines.append(f"de\t{word}\t-\t-\t{obj._word_to_phonemes(word)}\tde-rules")
    for word, left, right in HETERONYMS:
        decision = resolve_english_heteronym(word, left_context=left, right_context=right)
        if decision is None:
            raise SystemExit(f"no heteronym decision for {word} {left} {right}")
        lines.append(f"heteronym\t{word}\t{left.replace(' ', '+') or '-'}\t{right.replace(' ', '+') or '-'}\t{decision.ipa}\t{decision.context_rule}")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
