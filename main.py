"""Write the final edition from the fixed, locally rendered PNG."""

from os import environ
from pathlib import Path


def main():
    edition = Path(__file__).resolve().parent / "assets" / "entry.png"
    override = environ.get("MAKEFUN_OUTPUT_DIR")
    output = Path(override) if override else Path("/output")
    output.mkdir(parents=True, exist_ok=True)
    (output / "entry.png").write_bytes(edition.read_bytes())


if __name__ == "__main__":
    main()
