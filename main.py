"""Write the fixed early edition to the make.fun output directory."""

import os
from pathlib import Path
from shutil import copyfile


def main():
    edition = Path(__file__).resolve().parent / "assets" / "edition.png"
    output = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    copyfile(edition, output / "entry.png")


if __name__ == "__main__":
    main()
