"""Public sources and output helpers. No implicit network access."""
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
import csv
import gzip
import json
import os

import cv2
import numpy as np

cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
HOME = Path(__file__).resolve().parent
STUDIES = HOME.parent
BASE = STUDIES.parent
SOURCES = Path(os.environ.get("VOYNICH_89", BASE.parent / "sources-gestes-2026-12-14"))
REGISTER = STUDIES / "2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz"
PIN = {
    "register.json.gz": "9db9364fcbf166c7720b25fcb2d1f9fde1e8709529d7fe3dbb989f1a3d61e5ab",
    "allen-glyph-map.zip": "d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e",
    "strokes_background.zip": "c1e445d158fd74b6adf81f1387ebe051f5a23923bdb0c16f539d6e707ce056d4",
    "strokes_evaluation.zip": "17185a39049e62d6e6a26070fa5c58e5ce7dbaff826a9f78595bdd7881d2070b",
    "f8r-psc.jpg": "b2db588bffadf3202ba772835e32cf8ca101343d82824b4cdd1701f3b2c47caf",
    "f71r-psc.jpg": "37131957ed48235d8a9e7d3f62e462746b5448ab65965aaff3d1c86399c1ce6c",
    "f93r-psc.jpg": "fb60204585af78942c72e0bbf0f11aca97468be08f5309e7b56b1b94943c2435",
}


def digest(b):
    return sha256(b).hexdigest()


def checked(path, value=None):
    b = path.read_bytes()
    if digest(b) != (value or PIN[path.name]):
        raise ValueError(f"SHA-256 mismatch in {path.name}")
    return b


@lru_cache(None)
def register():
    return json.loads(gzip.decompress(checked(REGISTER)))


def fileof(page):
    return register()[0][page]["url"].split("/")[-5] + ".jpg"


@lru_cache(2)
def scan(page):
    if page.endswith("-psc"):
        data = checked(SOURCES / (page + ".jpg"))
    else:
        p = register()[0][page]
        data = checked(SOURCES / fileof(page), p["sha256"])
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)
    if not page.endswith("-psc") and img.shape != (p["height"], p["width"]):
        raise ValueError(page)
    img.setflags(write=False)
    return img


def create(path):
    path = Path(path)
    path.mkdir(exist_ok=False, parents=True)
    return path


def dump(path, obj):
    with Path(path).open("x", encoding="utf8") as f:
        json.dump(obj, f, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


def table(path, records):
    rows = list(records)
    with Path(path).open("x", encoding="utf8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def read(path):
    with Path(path).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))
