"""Verify local source files, or explicitly request missing files over HTTPS."""
import argparse
import csv
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
DEFAULT = Path(os.getenv("VOYNICH_89", ROOT.parents[2] / "sources-gestes-2026-12-14"))


def rows(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def verify(path, row):
    if path.stat().st_size != int(row["bytes"]):
        raise ValueError(f"{row['file']} has a different size")
    value = sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(131072), b""):
            value.update(block)
    if value.hexdigest() != row["sha256"]:
        raise ValueError(f"{row['file']} has a different SHA-256")


def obtain(path, row):
    path.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as temp:
        tmp = Path(temp) / "received"
        subprocess.run(["curl", "-q", "--fail", "--silent", "--show-error", "--location",
                        "--proto", "=https", "--proto-redir", "=https", "--max-time", "240",
                        "--max-filesize", str(int(row["bytes"])), "--retry", "2", "--output",
                        str(tmp), "--url", row["url"]], check=True)
        verify(tmp, row)
        with tmp.open("rb") as source, path.open("xb") as dest:
            shutil.copyfileobj(source, dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=DEFAULT)
    parser.add_argument("--regions", action="store_true", help="Only check the 18 details for the local gallery")
    parser.add_argument("--stored", action="store_true", help="Skip the changing Allen ZIP for replay89.py --stored")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--download", action="store_true", help="Explicitly use curl if a file is absent")
    mode.add_argument("--check", action="store_true", help="Offline check only (default)")
    args = parser.parse_args()
    folder = args.sources / "regions" if args.regions else args.sources
    todo = rows("regions.csv" if args.regions else "sources.csv")
    ok = failed = 0
    for row in todo:
        name = row["file"]
        if args.stored and name == "allen-glyph-map.zip":
            continue
        if Path(name).name != name or name in ("", ".", ".."):
            raise ValueError(name)
        dest = folder / name
        try:
            if args.download and not dest.exists() and not dest.is_symlink():
                obtain(dest, row)
            verify(dest, row)
            ok += 1
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            print(name, exc)
            failed += 1
    print(f"{ok} verified, {failed} missing or different")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
