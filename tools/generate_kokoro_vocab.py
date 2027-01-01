#!/usr/bin/env python3
"""Generate embedded Blood Kokoro v1.0 vocabulary from the pinned reference config."""
from __future__ import annotations
import argparse, json
from pathlib import Path

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    config = json.loads(a.config.read_text(encoding="utf-8"))
    vocab = config["vocab"]
    n_tokens = config["n_token"]
    items = sorted(vocab.items(), key=lambda kv: kv[1])
    lines = [
        "namespace bloodg2p",
        "",
        "// Generated from pinned kokorog2p/data/kokoro_config.json (Apache-2.0).",
        "/// Kokoro v1.0 vocabulary as (symbol, token id) pairs.",
        "pub fn kokoro_v1_vocab() -> Vec<(str, u64)> {",
        "    let entries: Vec<(str, u64)> = Vec.new<(str, u64)>()",
    ]
    for symbol, idx in items:
        lines.append(f"    entries.push(({json.dumps(symbol, ensure_ascii=False)}, {idx}u64))")
    lines.extend([
        "    entries",
        "}",
        "",
        f"pub fn kokoro_v1_vocab_size() -> u64 {{ {n_tokens}u64 }}",
        "",
    ])
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text("\n".join(lines), encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
