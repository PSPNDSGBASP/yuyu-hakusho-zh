#!/usr/bin/env python3
"""IPS patch applier for 《バトルドッジボールII》(Battle Dodgeball II / SD 英雄躲避球 2) Chinese patches.

Record layout (standard IPS):
    3 bytes offset (24-bit big-endian, ABSOLUTE address in the target ROM)
    2 bytes length
    N bytes data
    length == 0 means an RLE record: 2 bytes count + 1 byte value
    file starts with "PATCH" and ends with "EOF"

IMPORTANT -- the patch does NOT apply to the clean cartridge image as-is.
The translation adds Chinese font tiles and helper code to HiROM banks that
the original cartridge does not have, so the ROM has to be expanded (zero
padding) BEFORE the patch is applied:

    clean JP ROM (1.5 MB)  ->  + zero padding  ->  IPS  ->  expanded ROM

The required output size is derived from the patch itself (highest offset
touched), so this tool works no matter how far the patch reaches.

The offsets in these patches are absolute file offsets, not deltas from the
previous record.

No third-party dependencies -- python3 only.

Usage:
    python3 ips_tool.py apply  <base.sfc> <patch.ips> <out.sfc>
    python3 ips_tool.py info   <patch.ips>
    python3 ips_tool.py verify <rom.sfc>
"""
import hashlib
import os
import sys
import zlib

# Clean Japanese cartridge image size (Battle Dodgeball II).
BASE_SIZE = 1572864  # 1.5 MB, 24 x 64KB


def parse_ips(path):
    d = open(path, "rb").read()
    if d[:5] != b"PATCH":
        raise ValueError("not an IPS file: missing PATCH magic")
    recs = []
    i = 5
    while i < len(d):
        if d[i:i + 3] == b"EOF":
            break
        off = int.from_bytes(d[i:i + 3], "big")
        size = int.from_bytes(d[i + 3:i + 5], "big")
        i += 5
        if size == 0:
            cnt = int.from_bytes(d[i:i + 2], "big")
            val = d[i + 2]
            i += 3
            recs.append((off, cnt, val, True))
        else:
            data = d[i:i + size]
            i += size
            recs.append((off, size, data, False))
    return d, recs


def patch_target_size(recs):
    """Highest byte offset touched by the patch."""
    return max((r[0] + (1 if r[3] else r[1])) for r in recs)


def round_up_pow2(n):
    """Round up to the next power of two (min 1 byte).

    A patch whose last touched byte is at e.g. 0x3FFFE1 must still be
    applied to a full 4 MB ROM -- the font banks live at the tail of the
    last megabyte, so truncating the output to the exact last touched
    byte would cut them off.  Rounding up to a power of two matches how
    these ROMs are normally expanded (1 MB -> 2 MB -> 4 MB).
    """
    if n <= 1:
        return 1
    return 1 << (n - 1).bit_length()


def cmd_info(path):
    d, recs = parse_ips(path)
    rle = sum(1 for r in recs if r[3])
    written = sum(r[1] for r in recs)
    maxoff = patch_target_size(recs)
    print(f"file        : {os.path.basename(path)}")
    print(f"size        : {len(d)} bytes")
    print(f"sha256      : {hashlib.sha256(d).hexdigest()}")
    print(f"records     : {len(recs)} ({rle} RLE)")
    print(f"bytes written: {written}")
    print(f"max offset  : 0x{maxoff:X}  -> output ROM size {maxoff} bytes ({maxoff / 1048576:.2f} MB)")
    print()
    print("offset      len   kind")
    for off, ln, val, is_rle in recs:
        print(f"0x{off:06X}   {ln:5d}  {'RLE' if is_rle else 'data'}")


def cmd_apply(base_path, patch_path, out_path):
    base = open(base_path, "rb").read()
    _, recs = parse_ips(patch_path)
    need = round_up_pow2(patch_target_size(recs))
    if len(base) > need:
        raise SystemExit(
            f"base ROM is larger than the patch target size ({len(base)} > {need})")
    rom = bytearray(base + b"\x00" * (need - len(base)))
    for off, ln, val, is_rle in recs:
        if is_rle:
            rom[off:off + ln] = bytes([val]) * ln
        else:
            rom[off:off + ln] = val
    rom = bytes(rom)
    with open(out_path, "wb") as f:
        f.write(rom)
    print(f"wrote {out_path}")
    print(f"  size   : {len(rom)}")
    print(f"  crc32  : {zlib.crc32(rom) & 0xFFFFFFFF:08x}")
    print(f"  sha256 : {hashlib.sha256(rom).hexdigest()}")


def cmd_verify(rom_path):
    rom = open(rom_path, "rb").read()
    print(f"file    : {os.path.basename(rom_path)}")
    print(f"size    : {len(rom)}")
    print(f"crc32   : {zlib.crc32(rom) & 0xFFFFFFFF:08x}")
    print(f"sha256  : {hashlib.sha256(rom).hexdigest()}")


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 1
    cmd = argv[1]
    if cmd == "info":
        cmd_info(argv[2])
    elif cmd == "apply" and len(argv) == 5:
        cmd_apply(argv[2], argv[3], argv[4])
    elif cmd == "verify":
        cmd_verify(argv[2])
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
