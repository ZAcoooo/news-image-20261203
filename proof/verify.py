"""Verify offline rendering and the grader's direct invocation on Windows."""

from hashlib import sha256
import os
from pathlib import Path
from shutil import copyfile, copytree, rmtree
from struct import unpack_from
import subprocess
import sys
from time import perf_counter
from uuid import uuid4
from zlib import crc32, decompress


EXPECTED_SHA256 = "35cdc4005ad415b847b296fe12efc7d221255732c82157325b846a34d2241da7"


OFFLINE_RUNNER = """
from pathlib import Path
import runpy
import socket
import sys

denials = []

def offline(event, args):
    if event.startswith(("socket.", "urllib.", "ctypes.", "subprocess.", "os.exec", "os.spawn",
                         "os.startfile", "os.posix_spawn", "os.fork")) or event == "os.system":
        denials.append(event)
        raise PermissionError("Offline verification blocked " + event)

sys.addaudithook(offline)
try:
    socket.socket()
except PermissionError:
    if denials != ["socket.__new__"]:
        raise RuntimeError(f"Unexpected network control result: {denials}")
else:
    raise RuntimeError("Network control did not block socket creation")
denials.clear()
print("Network control passed: socket creation blocked", flush=True)

entry = Path(sys.argv[1]).resolve()
if str(entry.parent) in sys.path:
    raise RuntimeError("The source directory is already on sys.path")
runpy.run_path(str(entry), run_name="__main__")
if denials:
    raise RuntimeError(f"Entry attempted a blocked operation: {denials}")
print("Entry made no blocked audit calls", flush=True)
"""


def check_png(data):
    if len(data) > 1024 * 1024 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Invalid PNG header or file exceeds 1 MiB")

    cursor = 8
    kinds = []
    idat = []
    while cursor < len(data):
        length, kind = unpack_from(">I4s", data, cursor)
        end = cursor + 8 + length
        payload = data[cursor + 8:end]
        actual_crc = unpack_from(">I", data, end)[0]
        if actual_crc != crc32(kind + payload):
            raise ValueError(f"Bad PNG CRC for {kind}")
        kinds.append(kind)
        cursor = end + 4
        if kind == b"IHDR":
            width, height, depth, color, comp, filt, interlace = unpack_from(">IIBBBBB", payload)
            if (width, height, depth, color, comp, filt, interlace) != (1024, 1024, 8, 2, 0, 0, 0):
                raise ValueError("Unexpected PNG dimensions or format")
        elif kind == b"IDAT":
            idat.append(payload)

    if kinds != [b"IHDR", b"sRGB", b"IDAT", b"IEND"]:
        raise ValueError(f"Unexpected PNG chunks: {kinds}")
    scanlines = decompress(b"".join(idat))
    stride = 1024 * 3 + 1
    if len(scanlines) != 1024 * stride or any(f > 4 for f in scanlines[::stride]):
        raise ValueError("Invalid PNG scanlines")


def run_clean(root, sandbox, environment, python_args):
    source = sandbox / "source"
    source.mkdir(parents=True)
    working = sandbox / "cwd"
    working.mkdir()
    for filename in ("main.py", "press.py"):
        copyfile(root / filename, source / filename)
    copytree(root / "type", source / "type")

    start = perf_counter()
    subprocess.run(
        [sys.executable, *python_args, str(source / "main.py")],
        cwd=working,
        env=environment,
        check=True,
        timeout=60,
    )
    elapsed = perf_counter() - start

    output = source / "output"
    if {path.name for path in output.iterdir()} != {"entry.png"}:
        raise ValueError("Each run must write only output/entry.png")
    data = (output / "entry.png").read_bytes()
    check_png(data)
    print(f"1024 x 1024 RGB PNG, {len(data)} bytes, {elapsed:.2f} s")
    print(f"SHA-256 {sha256(data).hexdigest()}")
    return data


def main():
    if os.name != "nt" or sys.version_info[:2] != (3, 13):
        raise SystemExit("Run this local verifier with Python 3.13 on Windows.")
    proof = Path(__file__).resolve().parent
    root = proof.parent
    environment = {key: os.environ[key] for key in ("SYSTEMROOT", "WINDIR") if key in os.environ}
    print(f"Python {sys.version.split()[0]} | independent source copies and empty working directories")
    print("Child environment omits PYTHONPATH and user site packages are disabled.")
    delivered = (root / "output" / "entry.png").read_bytes()
    if sha256(delivered).hexdigest() != EXPECTED_SHA256:
        raise SystemExit("Delivered PNG does not match the expected SHA-256")

    checks = (
        ("Audited offline", ("-I", "-B", "-c", OFFLINE_RUNNER)),
        ("Direct -P -s", ("-P", "-s")),
    )
    sandbox = proof / f".verify-{uuid4().hex}"
    sandbox.mkdir()
    try:
        for check_index, (label, python_args) in enumerate(checks, start=1):
            for run in (1, 2):
                print(f"{label} run {run}", flush=True)
                data = run_clean(root, sandbox / f"{check_index}-{run}", environment, python_args)
                if data != delivered:
                    raise SystemExit(f"{label} run {run} differs from the delivered PNG")
    finally:
        rmtree(sandbox)
    print("PASS: two audited runs, two direct runs and the delivered file are byte-identical.")


if __name__ == "__main__":
    main()
