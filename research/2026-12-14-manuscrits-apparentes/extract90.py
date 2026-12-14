"""Extract one feature record per image. Different invocations for search and verification."""
from acquire90 import sources
from pathlib import Path
from collections import Counter
import argparse
import os
import time


import numpy as np
from PIL import Image
import torch
from vision90 import Small

BOOKS = ("m652", "jac", "nap", "ox", "bl", "vat", "apul", "basel")
# Keep all drawing pixels in cutouts, crop narrow calibration strips on page scans.
CHOP = {"ox": (.043, .045, .960, .953), "yale": (.060, .048, .950, .950),
        "bl": (.066, .043, .919, .953), "basel": (.053, .100, .967, .919),
        "vat": (.085, .092, .903, .939), "apul": (.045, .040, .945, .968),
        "fi": (.055, .045, .955, .955)}


def pixels(path, book):
    with Image.open(path) as im:
        im.draft("RGB", (420, 420))
        rgb = im.convert("RGB")
    if book in CHOP:
        w, h = rgb.size
        box = [round(z * scale) for z, scale in zip(CHOP[book], (w, h, w, h))]
        rgb = rgb.crop(box)
    return rgb


def run(folder, cache, model, rows):
    todo = []
    for r in rows:
        path = folder / (r["item"] + ".jpg")
        out = cache / (r["item"] + ".npy")
        if path.exists() and not out.exists():
            todo.append((r, path, out))
    print(len(todo), "new images", dict(Counter(r[0]["book"] for r in todo)), flush=True)
    started = time.monotonic()
    for i in range(0, len(todo), 8):
        batch = todo[i:i + 8]
        data = model.descriptor([pixels(path, r["book"]) for r, path, _ in batch])
        assert data.shape == (len(batch), 18, 384) and np.isfinite(data).all()
        for (_, _, out), record in zip(batch, data):
            with out.open("xb") as f:
                np.save(f, record, allow_pickle=False)
        if (i + 8) % 320 == 0 or i + 8 >= len(todo):
            print(i + len(batch), round(time.monotonic() - started, 1), "s", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("weights", type=Path)
    p.add_argument("cache", type=Path)
    p.add_argument("stage", choices=("external", "search", "held", "partial", "florence"))
    p.add_argument("--books", nargs="+", choices=BOOKS)
    args = p.parse_args()
    if args.stage == "external":
        rows = [r for r in sources() if r["book"] in (args.books or BOOKS) and r["status"] == "available"]
    elif args.stage == "florence":
        rows = [r for r in sources("supplement.csv") if r["book"] == "fi" and 10 <= int(r["order"]) <= 105]
    else:
        rows = [r for r in sources("yale.csv") if r["status"] == args.stage]
    args.cache.mkdir(exist_ok=True, parents=True)
    torch.set_num_threads(2)
    run(Path(os.environ["VOYNICH_90"]), args.cache, Small(args.weights), rows)
