"""Check the published result trees and, optionally, local input files. No downloads."""
from argparse import ArgumentParser
from csv import DictReader
from hashlib import sha256
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "voynich_20261028/data/ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "voynich_20261028/data/IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "voynich_phase6/data/timm_generated_text.txt": "75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2",
    "research/2026-12-12-unites-de-lecture/references/allen-2026-11-22/register.json.gz":
        "9db9364fcbf166c7720b25fcb2d1f9fde1e8709529d7fe3dbb989f1a3d61e5ab",
    "research/2026-12-12-initiales-masquees/resultats/01-inventaire/split.json":
        "95ca26b3da049277cfca7414cc985ad8c755b6e26a99fd1f0bf9ec4b5c9b5f12",
}
WEIGHTS = "ae1e99fcefd534ed978cdeb8326f08030c96e28b7a81ffcbc98a857c84d14be1"


def verify(path, digest, size=None):
    if not path.is_file():
        raise FileNotFoundError(path)
    if size is not None and path.stat().st_size != int(size):
        raise ValueError(f"Unexpected size for {path}")
    h = sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024**2), b""):
            h.update(block)
    if h.hexdigest() != digest:
        raise ValueError(f"Unexpected SHA-256 for {path}")


def folder(number):
    matches = [f.parent for f in HERE.parent.glob("2026-12-14-*/RAPPORT.md")
               if f.read_text(encoding="utf-8").startswith(f"# {number} ·")]
    if len(matches) != 1:
        raise ValueError(f"No unique folder for {number}")
    return matches[0]


def tree(parent, expected):
    observed = {p.relative_to(parent).as_posix() for p in parent.rglob("*")
                if p.is_file() and not p.name.startswith(".")}
    if not expected or set(expected) != observed:
        raise ValueError(f"Different file set for {parent}: {set(expected) ^ observed}")
    for k, digest in expected.items():
        verify(parent/k, digest)
    return len(expected)


def outputs():
    earlier = folder(90)
    a = json.loads((earlier/"REPLAY.json").read_text())
    b = json.loads((HERE/"REPLAY.json").read_text())
    assert a["identical"] and all(x["identical"] for x in a["files"])
    assert [v["study"] for v in b["studies"]] == list(range(91,102))
    assert b["z3"]
    n = {90: tree(earlier/"resultats-complets", {x["file"]:x["sha256"] for x in a["files"]})}
    for v in b["studies"]:
        i = v["study"]
        assert not v["differences"] and v["passed"]
        n[i] = tree(folder(i)/"resultats", v["observed"])
    assert sum(n.values()) == 217
    return n


def rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(DictReader(f))


def check_external(images, weights, place, yale):
    cat = folder(90)/"catalogues"
    receipts = set()
    for book in ("external", "yale", "ross", "supplement"):
        urls = {x["item"]:x["url"] for x in rows(cat/(book+".csv")) if x["url"]}
        for r in rows(cat/("hash-"+book+".csv")):
            k = r["item"]
            assert k not in receipts and urls.pop(k).startswith("https://")
            receipts.add(k)
            if images is not None:
                verify(images/(k+".jpg"), r["sha256"], r["bytes"])
        assert not urls
    assert len(receipts) == 2567
    if weights is not None:
        verify(weights, WEIGHTS, 88249960)
    other = rows(HERE/"SOURCES.csv")
    by_path = {r["path"]:r for r in other}
    assert len(other) == len(by_path) == 413
    for r in rows(folder(99)/"sources.csv"):
        prefix = "yale" if r["folder"] == "YALE_91" else r["folder"]
        entry = by_path[prefix+"/"+r["file"]]
        assert all(entry[key] == r[key] for key in ("bytes", "sha256", "url"))
    tested = 0
    for r in other:
        k = Path(r["path"])
        assert not k.is_absolute() and ".." not in k.parts and r["url"].startswith("https://")
        assert len(r["sha256"]) == 64 and int(r["bytes"]) > 0
        if yale is not None and k.parts[0] == "yale":
            path = yale/k.name
        elif place is not None:
            path = place/k
        else:
            continue
        verify(path, r["sha256"], r["bytes"])
        tested += 1
    return dict(images90=len(receipts) if images is not None else 0,
                weights90=weights is not None, other_external_files=tested)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Use Python without -O")
    p = ArgumentParser(description=__doc__)
    p.add_argument("--images", type=Path, help="JPEG directory for study 90")
    p.add_argument("--weights", type=Path, help="model.safetensors file for study 90")
    p.add_argument("--place", type=Path, help="directory matching SOURCES.csv")
    p.add_argument("--yale", type=Path, help="alternate location for the yale/ subdirectory")
    a = p.parse_args()
    for k, digest in PINS.items():
        verify(ROOT/k, digest)
    counts = outputs()
    ext = check_external(a.images, a.weights, a.place, a.yale)
    print(json.dumps(dict(pinned_repository_inputs=len(PINS), outputs=counts,
                          total_outputs=sum(counts.values()), checked_external=ext), indent=2))
