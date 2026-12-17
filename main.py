"""Write the entry image to /output/entry.png.

The picture is a single comic idea: a tiny flour-dusted kitchen robot
proudly holding up a lopsided sourdough loaf bigger than itself, the
crooked loaf tilting and squashing it down while one foot slips in the
flour and a checkered oven mitt flops on its raised hand.

The artwork ships in this repository as entry.png (1024x1024, under
1 MiB). This program copies it to the grader's output path using only
the standard library, so it runs in the sandbox with no network and
no packages. Before copying it validates the PNG signature and the
IHDR dimensions, and after copying it verifies that the destination
is byte-for-byte identical to the source via SHA-256, so a truncated
or corrupted copy fails loudly instead of reaching the judge.
"""

import hashlib
import os
import shutil
import struct

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1048576  # the 1 MiB gate
CHUNK_SIZE = 65536


def validate_png(path: str) -> tuple[int, int, int]:
    """Check the PNG signature, IHDR size, and file-size gate.

    Returns (width, height, file_size). Raises SystemExit with a
    specific message on any mismatch, because each of those would
    make the entry invalid anyway and a clear error beats a silent
    bad submission.
    """
    size = os.path.getsize(path)
    if size == 0:
        raise SystemExit(f"{path} is empty")
    if size > MAX_BYTES:
        raise SystemExit(f"{path} is {size} bytes, over the 1 MiB gate")

    with open(path, "rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise SystemExit(f"{path} does not start with a PNG signature")
    # Bytes 8-11 are the IHDR chunk length, 12-15 the chunk type,
    # and 16-23 the big-endian width and height.
    if header[12:16] != b"IHDR":
        raise SystemExit(f"{path} first PNG chunk is not IHDR")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise SystemExit(
            f"{path} is {width}x{height}, "
            f"expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
        )
    return width, height, size


def sha256_of(path: str) -> str:
    """Stream a file through SHA-256 without loading it all at once."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(CHUNK_SIZE)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        raise SystemExit(f"source image missing: {source}")

    width, height, size = validate_png(source)

    output_dir = "/output"
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")

    # Copy only the destination file, never clear the output
    # directory itself: in the grader it is a mount point the
    # program user cannot remove.
    if os.path.abspath(source) != os.path.abspath(destination):
        shutil.copyfile(source, destination)

    # Re-validate what actually landed and prove it matches the
    # source byte for byte; a short write on a full disk would
    # otherwise pass unnoticed until judging.
    validate_png(destination)
    source_hash = sha256_of(source)
    destination_hash = sha256_of(destination)
    if source_hash != destination_hash:
        raise SystemExit(
            f"copy mismatch: source sha256 {source_hash} "
            f"!= destination sha256 {destination_hash}"
        )

    print(
        f"wrote {destination} ({size} bytes, {width}x{height}, "
        f"sha256 {destination_hash})"
    )


if __name__ == "__main__":
    main()
