"""Copy the news-image entry into /output after validating it.

The entry is a single 1024x1024 PNG produced for the make.fun
"news-image" bounty (broadsheet of Friday 27 November 2026 world
news). This script does one job only: read entry.png next to this
script, check that it really is the expected PNG, and copy it to
/output/entry.png.

Standard library only — no Pillow, no network, no randomness, no
timestamps — so the copy is byte-identical and reproducible.
"""

import os
import shutil
import struct
import sys

# PNG signature: the first eight bytes of every PNG file.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# The bounty requires a square 1024x1024 image.
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024

# Maximum file size accepted by the bounty (1 MiB).
MAX_BYTES = 1024 * 1024

OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"


def fail(message):
    """Print an error to stderr and return a non-zero exit code."""
    print("error: " + message, file=sys.stderr)
    return 1


def main():
    # Locate entry.png next to this script, wherever it is run from.
    script_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(script_dir, "entry.png")
    target = os.path.join(OUTPUT_DIR, OUTPUT_NAME)

    # Read the whole file as bytes.
    try:
        with open(source, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        return fail("cannot read %s: %s" % (source, exc))

    # (1) The first eight bytes must be the PNG magic.
    if data[:8] != PNG_MAGIC:
        return fail("%s is not a PNG file (bad magic)" % source)

    # (2) Parse the IHDR chunk: width and height are big-endian
    # unsigned ints at bytes 16:24 of the file.
    if len(data) < 24:
        return fail("%s is too short to hold an IHDR chunk" % source)
    width, height = struct.unpack(">II", data[16:24])
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        return fail(
            "%s is %dx%d, expected %dx%d"
            % (source, width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )

    # (3) The file must fit within the 1 MiB size limit.
    size = len(data)
    if size > MAX_BYTES:
        return fail(
            "%s is %d bytes, over the %d byte limit"
            % (source, size, MAX_BYTES)
        )

    # All checks passed: create /output and copy the file verbatim.
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(source, target)

    print(
        "wrote %s (%d bytes, %dx%d)"
        % (target, size, width, height)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
