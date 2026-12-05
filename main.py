"""Funniest Screenshot On Your Phone — make.fun entry (program/v1).

The entry is the image shipped beside this file, entry.png: a family
group chat in which Dad asks who ate his birthday cake, Mum and I deny
it, and 8-year-old Adi cheerfully confesses — "It was delicious 😋
Thank you Dad!" The program copies it to the output directory as
entry.png.

Deterministic: the same file, byte for byte, on every run. No
randomness, no network, no clock, no input files, no secrets.

Run locally with:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
The grader runs it with /output as the output directory.
"""

import os
import shutil
import struct
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"

MAX_BYTES = 1_048_576
MAX_DIM = 1024


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from a PNG IHDR chunk (no image library needed)."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("entry.png is not a PNG file")
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> None:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    shutil.copyfile(SOURCE, dest)
    data = dest.read_bytes()
    width, height = png_dimensions(data)
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB cap")
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError(f"entry.png is {width}x{height}, over the 1024x1024 cap")
    # CRC-check the PNG so a truncated copy can never pass as valid.
    if zlib.crc32(data[12:16] + data[16:29]) != struct.unpack(
        ">I", data[29:33]
    )[0]:
        raise ValueError("entry.png IHDR checksum failed")
    # A whole PNG ends with the IEND chunk; a cut-off file does not.
    if data[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82":
        raise ValueError("entry.png is truncated (no IEND trailer)")


if __name__ == "__main__":
    main()
