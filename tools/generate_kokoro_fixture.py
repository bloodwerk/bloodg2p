#!/usr/bin/env python3
"""Generate Kokoro v1.0 codec golden cases from the pinned Python reference."""
from __future__ import annotations
import argparse, sys
from pathlib import Path

IPA_CASES = [
    ("hɛˈloʊ wɝld", False),
    ("tʃɪp ʃɪp", False),
    ("ˈkæt", False),
    ("dʒʌmp", False),
    ("aɪ eɪ aʊ ɔɪ oʊ", False),
    ("ɝ ɚ", False),
    ("əʊ", True),
    ("ɡoʊ", False),
    ("ɹɛd", False),
    ("tɹiː", False),
    ("kæt vɛlt", False),
    ("hɛllɑ", False),
]
KOKORO_CASES = ["hˈɛlO wˈɜɹld!", "x§y", "ˈkæt", "hˈɛlO,wˈɜɹld."]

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
    from kokorog2p.en.phoneme_codec import ipa_to_kokoro
    from kokorog2p.vocab import phonemes_to_ids
    lines = ["# alphabet\tbritish\tinput\tfolded\tids"]
    for text, british in IPA_CASES:
        folded = ipa_to_kokoro(text, british=british)
        ids = phonemes_to_ids(folded)
        lines.append(f"ipa\t{str(british).lower()}\t{text}\t{folded}\t{','.join(map(str, ids))}")
    for text in KOKORO_CASES:
        folded = text
        ids = phonemes_to_ids(folded)
        lines.append(f"kokoro-ipa\tfalse\t{text}\t{folded}\t{','.join(map(str, ids))}")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
