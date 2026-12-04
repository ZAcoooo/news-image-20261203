"""Independently run the official entry command twice with Python networking blocked."""

from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
from shutil import copyfile, rmtree
from subprocess import run
from uuid import uuid4
from zipfile import ZipFile

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
RUNTIME_FILES = (
    "python.exe", "python3.dll", "python313.dll", "python313.zip",
    "vcruntime140.dll", "vcruntime140_1.dll", "_socket.pyd", "select.pyd",
)
AUDIT_BOOTSTRAP = """
from pathlib import Path
import socket
import sys

if sys.version_info[:2] != (3, 13) or not sys.flags.safe_path or not sys.flags.no_user_site:
    raise RuntimeError("Expected Python 3.13 safe-path and disabled user site")

entry = Path(sys.argv[0]).resolve()
if str(entry.parent) in sys.path or str(Path.cwd()) in sys.path:
    raise RuntimeError("Unexpected source or working directory on the startup path")

denials = []

def offline(event, args):
    if event.startswith(("socket.", "urllib.", "ctypes.", "subprocess.", "os.exec",
                         "os.startfile", "os.spawn", "os.posix_spawn", "os.fork")) or event == "os.system":
        denials.append(event)
        raise PermissionError("Offline verification blocked " + event)

sys.addaudithook(offline)
try:
    socket.socket()
except PermissionError:
    if denials != ["socket.__new__"]:
        raise RuntimeError("Expected a socket creation audit event")
else:
    raise RuntimeError("Socket creation was not blocked")

print("Offline audit active: socket creation blocked", flush=True)
"""


def prepare_python(archive, folder):
    folder.mkdir()
    with ZipFile(archive) as package:
        for name in RUNTIME_FILES:
            (folder / name).write_bytes(package.read(name))
    # Load the audit hook through the temporary runtime's system site.
    (folder / "python313._pth").write_text("python313.zip\n.\nimport site\n", encoding="ascii")
    (folder / "sitecustomize.py").write_text(AUDIT_BOOTSTRAP, encoding="ascii")
    return folder / "python.exe"


def decode_png(data):
    if len(data) > 1_048_576:
        raise ValueError("PNG exceeds the 1 MiB limit")
    with Image.open(BytesIO(data)) as image:
        if image.format != "PNG" or not all(0 < side <= 1024 for side in image.size):
            raise ValueError("Unexpected output format or dimensions")
        image.verify()
    with Image.open(BytesIO(data)) as image:
        image.load()
        return f"{image.width} × {image.height} {image.mode} PNG, {len(data):,} bytes"


def clean_run(python, sandbox, environment):
    source = sandbox / "source"
    asset = source / "assets"
    asset.mkdir(parents=True)
    copyfile(ROOT / "main.py", source / "main.py")
    copyfile(ROOT / "assets" / "entry.png", asset / "entry.png")
    working = sandbox / "cwd"
    working.mkdir()
    output = sandbox / "output"
    result = run(
        [str(python), "-P", "-s", str(source / "main.py")],
        cwd=working, env={**environment, "MAKEFUN_OUTPUT_DIR": str(output)},
        capture_output=True, text=True, timeout=60,
    )
    if result.returncode or result.stderr or "Offline audit active" not in result.stdout:
        raise RuntimeError(f"Verification subprocess failed\n{result.stdout}{result.stderr}")
    print(result.stdout.strip())
    if {path.name for path in output.iterdir()} != {"entry.png"}:
        raise ValueError("The entry must write exactly one PNG")
    if any(working.iterdir()):
        raise ValueError("The launch directory should stay empty")
    data = (output / "entry.png").read_bytes()
    print(decode_png(data))
    print(f"SHA-256 {sha256(data).hexdigest()}")
    return data


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("python_archive", nargs="?", type=Path,
                        help="Official Python 3.13 Windows embeddable ZIP")
    parser.add_argument("--python", type=Path, help="Existing local Python 3.13 executable")
    args = parser.parse_args()
    if (args.python_archive is None) == (args.python is None):
        parser.error("supply an embeddable ZIP or --python")
    if os.name != "nt":
        raise SystemExit("This verifier uses a Windows Python runtime.")
    environment = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR") if key in os.environ}
    staging = ROOT / f".verify-{uuid4().hex}"
    staging.mkdir()
    try:
        if args.python is not None:
            python = args.python.resolve()
            startup = staging / "audit"
            startup.mkdir()
            (startup / "sitecustomize.py").write_text(AUDIT_BOOTSTRAP, encoding="ascii")
            environment["PYTHONPATH"] = str(startup)
            environment["PYTHONDONTWRITEBYTECODE"] = "1"
            runtime_note = "Installed local runtime. PYTHONPATH points only to the temporary audit bootstrap."
        else:
            archive = args.python_archive.resolve()
            python = prepare_python(archive, staging / "runtime")
            runtime_note = f"Embeddable runtime archive SHA-256 {sha256(archive.read_bytes()).hexdigest()}"
        version = run([str(python), "-I", "-S", "--version"], env=environment,
                      capture_output=True, text=True, check=True, cwd=staging).stdout.strip()
        print(f"{version} on Windows")
        print(runtime_note)
        print("Launch: python3 -P -s <absolute-path-to-source>/main.py")
        print("Independent source, empty cwd and output directories. User site disabled.")
        print("MAKEFUN_OUTPUT_DIR supplies the writable local target for each run.")
        delivered = (ROOT / "assets" / "entry.png").read_bytes()
        for i in (1, 2):
            print(f"Run {i}")
            data = clean_run(python, staging / str(i), environment)
            if data != delivered:
                raise ValueError(f"Run {i} differs from the included PNG")
        print("PASS: both fully decoded outputs and the included PNG are byte-identical.")
    finally:
        rmtree(staging)


if __name__ == "__main__":
    main()
