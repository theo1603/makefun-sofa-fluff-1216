#!/usr/bin/env python3
"""Sofa Fluff Denial: a golden retriever denies everything.

The entry is one original 1024x1024 editorial cartoon, bundled beside
this file as ``artwork.png``: a proud golden retriever sits upright with
its chin raised and eyes glancing sideways, a tuft of cushion fluff on
its head and nose, in front of a torn teal sofa whose stuffing has
exploded across the rug. Its speech bubble reads: "I HAVE NO IDEA HOW
THIS HAPPENED."

Running this program validates the bundled PNG (signature, IHDR
dimensions, 1 MiB cap) with the standard library only, then writes it
to ``/output/entry.png`` -- or ``./output/entry.png`` when ``/output``
is not writable.
"""

import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # 1 MiB gate
EXPECTED_SIZE = (1024, 1024)


def load_artwork() -> bytes:
    """Read the bundled artwork and check it against the entry gate."""
    path = Path(__file__).resolve().parent / "artwork.png"
    data = path.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise SystemExit(f"{path} is not a PNG file")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"{path} is {len(data)} bytes, over the 1 MiB cap")
    # IHDR is the first chunk: width and height are big-endian uint32
    # at byte offsets 16 and 20.
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise SystemExit(
            f"{path} is {width}x{height}, expected "
            f"{EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}"
        )
    return data


def write_entry(data: bytes) -> Path:
    """Write the image to /output/entry.png, with a local fallback."""
    last_error: OSError | None = None
    for target in (Path("/output/entry.png"), Path("output/entry.png")):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError as error:  # e.g. /output not writable locally
            last_error = error
    raise SystemExit(f"could not write entry.png: {last_error}")


def main() -> int:
    data = load_artwork()
    target = write_entry(data)
    print(f"wrote {target} ({len(data)} bytes, 1024x1024 PNG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
