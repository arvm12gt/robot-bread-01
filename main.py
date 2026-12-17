"""Write the entry image to /output/entry.png.

The picture is a single comic idea: a tiny flour-dusted kitchen robot
proudly holding up a lopsided sourdough loaf bigger than itself, the
crooked loaf tilting and squashing it down while one foot slips in the
flour and a checkered oven mitt flops on its raised hand. The artwork
ships in this repository as entry.png (1024x1024, under 1 MiB); this
program copies it to the grader's output path using only the standard
library, so it runs in the sandbox with no network and no packages.
"""

import os
import shutil


def main() -> None:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    output_dir = "/output"
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")
    # Clear only the destination file, never the output directory itself:
    # in the grader it is a mount point the program user cannot remove.
    if os.path.abspath(source) != os.path.abspath(destination):
        shutil.copyfile(source, destination)
    size = os.path.getsize(destination)
    if size == 0 or size > 1048576:
        raise SystemExit(f"entry.png size {size} outside the 1 MiB gate")
    print(f"wrote {destination} ({size} bytes)")


if __name__ == "__main__":
    main()
