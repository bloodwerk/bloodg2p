#!/usr/bin/env python3
"""Generate embedded Blood codec tables from pinned reference definitions."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

def emit(f, name: str, mapping: dict[str, int], size: int) -> None:
    f.write(f"pub fn {name}() -> Vec<(str, u64)> {{\n")
    f.write("    let entries: Vec<(str, u64)> = Vec.new<(str, u64)>()\n")
    for symbol, idx in sorted(mapping.items(), key=lambda kv: (kv[1], kv[0])):
        f.write(f"    entries.push(({json.dumps(symbol, ensure_ascii=False)}, {idx}u64))\n")
    f.write("    entries\n}\n\n")
    f.write(f"pub fn {name}_size() -> u64 {{ {size}u64 }}\n\n")

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--kitteng2p-root", type=Path, required=True)
    p.add_argument("--g2lex-root", type=Path, required=True)
    p.add_argument("--lexphon-root", type=Path, required=True)
    p.add_argument("--inflectg2p-root", type=Path, required=True)
    p.add_argument("--espeakng-root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    sys.path.insert(0, str(a.kitteng2p_root))
    sys.path.insert(0, str(a.g2lex_root))
    sys.path.insert(0, str(a.lexphon_root))
    sys.path.insert(0, str(a.inflectg2p_root))
    sys.path.insert(0, str(a.espeakng_root))
    from kitteng2p import codec as kitten_codec
    from inflectg2p import symbols as inflect_symbols
    v1 = json.loads((a.kitteng2p_root / "kitteng2p/data/tts2/vocab_v1.json").read_text(encoding="utf-8"))
    v2 = json.loads((a.kitteng2p_root / "kitteng2p/data/tts2/vocab_v2.json").read_text(encoding="utf-8"))
    with a.out.open("w", encoding="utf-8") as f:
        f.write("namespace bloodg2p\n\n")
        f.write("// Generated from pinned Apache-2.0 reference vocabularies.\n\n")
        emit(f, "kitten_v08_vocab", kitten_codec.SYMBOL_TO_ID, kitten_codec.SYMBOL_TO_ID.__len__() and 178)
        emit(f, "kitten_tts2_vocab_v1", v1, 178)
        emit(f, "kitten_tts2_vocab_v2", v2, 178)
        emit(f, "inflect_v2_vocab", inflect_symbols.SYMBOL_TO_ID, len(inflect_symbols.SYMBOLS))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
