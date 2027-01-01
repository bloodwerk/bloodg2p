#!/usr/bin/env python3
"""Generate targeted G2Lex v1 malformed fixtures by mutating the pinned fixture.

Tests never run this script. Mutations preserve overall file layout; section
digests are recomputed where needed so the targeted record-level check is what
fails (not merely the outer section hash).
"""
from __future__ import annotations
import argparse, hashlib, struct
from pathlib import Path

HEADER = struct.Struct(">4sIIIIQQ")
TOC_PREFIX = struct.Struct(">I")
TOC_ENTRY = struct.Struct(">QQQIB3x32s")

def parse(data: bytearray):
    magic, schema, count, flags, reserved, toc_offset, file_size = HEADER.unpack_from(data, 0)
    assert magic == b"G2LX" and schema == 1
    position = toc_offset + 4
    sections = {}
    for _ in range(count):
        (name_len,) = struct.unpack_from(">H", data, position)
        position += 2
        name = bytes(data[position:position + name_len]).decode("utf-8")
        position += name_len
        entry_pos = position
        offset, stored, raw, alignment, codec, digest = TOC_ENTRY.unpack_from(data, entry_pos)
        position += TOC_ENTRY.size
        sections[name] = (entry_pos, offset, stored)
    return sections

def rehash(data: bytearray, entry_pos: int, offset: int, size: int):
    digest = hashlib.sha256(data[offset:offset + size]).digest()
    struct.pack_into(">32s", data, entry_pos + 32, digest)

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    a = p.parse_args()
    original = bytearray(a.input.read_bytes())
    a.out_dir.mkdir(parents=True, exist_ok=True)

    data = bytearray(original)
    sections = parse(data)
    entry_pos, offset, size = sections["records.dir"]
    crc_pos = offset + 16 + 28
    data[crc_pos] ^= 0xFF
    rehash(data, entry_pos, offset, size)
    (a.out_dir / "bad-record-crc.g2lex").write_bytes(data)

    data = bytearray(original)
    sections = parse(data)
    entry_pos, offset, size = sections["records.blocks"]
    data[offset + 2] ^= 0xFF
    rehash(data, entry_pos, offset, size)
    (a.out_dir / "bad-zlib.g2lex").write_bytes(data)

    data = bytearray(original)
    sections = parse(data)
    entry_pos, offset, size = sections["keys.fci"]
    # FCI header: 16 bytes then first body offset. Set an offset past the section.
    struct.pack_into(">I", data, offset + 16, 0xFFFF0000)
    rehash(data, entry_pos, offset, size)
    (a.out_dir / "bad-key-offset.g2lex").write_bytes(data)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
