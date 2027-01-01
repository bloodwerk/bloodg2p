#!/usr/bin/env python3
"""Generate Kitten, Inflect and Piper golden cases from pinned references."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--kitteng2p-root", type=Path, required=True)
    p.add_argument("--g2lex-root", type=Path, required=True)
    p.add_argument("--lexphon-root", type=Path, required=True)
    p.add_argument("--inflectg2p-root", type=Path, required=True)
    p.add_argument("--espeakng-root", type=Path, required=True)
    p.add_argument("--piperg2p-root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    for root in (a.kitteng2p_root, a.g2lex_root, a.lexphon_root, a.inflectg2p_root, a.espeakng_root, a.piperg2p_root):
        sys.path.insert(0, str(root))
    from kitteng2p.codec import encode_phonemes, frame_token_ids
    from kitteng2p.profiles import load_tts2_profile
    from kitteng2p.tts2 import KittenTTS2G2P
    from inflectg2p.codec import phoneme_ids as inflect_ids
    from piperg2p.config import VoiceConfig
    from piperg2p.codec import encode_phonemes as piper_encode
    lines = ["# profile\tinput\tfolded\tids\tmissing"]
    for text in ["hɛˈloʊ!", "hɛloʊ§", "x§y"]:
        ids, missing = encode_phonemes(text)
        framed = frame_token_ids(ids)
        lines.append(f"kitten-v0.8\t{text}\t{text}\t{','.join(map(str, framed))}\t{','.join(missing)}")
    for family in ["nano", "pico", "mini"]:
        prof = load_tts2_profile(family, "en")
        obj = KittenTTS2G2P.__new__(KittenTTS2G2P)
        obj.profile = prof
        for text in ["hɛˈloʊ!", "hɛloʊ§", "hɭɛɵ!"]:
            folded = obj._fold(text, text)
            dropped = tuple(dict.fromkeys(s for s in folded if s not in prof.vocabulary))
            phonemes = "".join(s for s in folded if s in prof.vocabulary)
            ids = tuple(prof.vocabulary[s] for s in phonemes)
            framed = (prof.frame_prefix_id, *ids, *prof.frame_suffix_ids)
            lines.append(f"kitten-tts2-{family}\t{text}\t{phonemes}\t{','.join(map(str, framed))}\t{','.join(dropped)}")
    for text in ["hɛˈloʊ!", "æb"]:
        framed = inflect_ids(text)
        lines.append(f"inflect-v2\t{text}\t{text}\t{','.join(map(str, framed))}\t")
    cfg = VoiceConfig.from_json(Path("tests/fixtures/piper/voice.json"))
    id_map = cfg.phoneme_id_map
    for text in ["hɛloʊ!", "hɛ§o!"]:
        res = piper_encode(text, id_map)
        lines.append(f"piper\t{text}\t{text}\t{','.join(map(str, res.ids))}\t{','.join(res.missing_phonemes)}")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
