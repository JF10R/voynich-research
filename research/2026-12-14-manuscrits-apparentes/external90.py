"""Construct image URLs, locations and inventory order from public descriptive records."""
from pathlib import Path
from urllib.parse import unquote
import argparse
import csv
import json
import re
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
WORKS = {"jac": "JAC", "nap": "NAP", "m652": "M.652"}
PAGES = {"ox": range(166), "bl": range(8, 226), "vat": range(6, 222),
         "apul": range(4, 148), "basel": range(8, 81), "ott": range(40, 101, 4),
         "astro": [11, 13, 15, 17], "pal": range(299, 314)}
FIELDS = ["book", "item", "order", "catalogue", "label", "part", "match", "status", "url"]


def write(path, data):
    with path.open("x", encoding="utf-8", newline="") as f:
        dest = csv.DictWriter(f, FIELDS, lineterminator="\n")
        dest.writeheader()
        dest.writerows(data)


def image(book, i):
    return f"{book}-{i:04}"


def dioscorides(inventory, book):
    from lxml.html import parse
    articles = parse(str(inventory / book)).xpath("//article")
    out = []
    seen = set()
    position = {"": 0, "L top": 1, "L": 1, "L bottom": 2, "LC": 3, "C": 4, "RC": 5, "R": 6,
                "left": 1, "right": 2, "top": 1, "bottom": 2,
                "multiple images???": 0, "Not Chervil": 0}
    for i, card in enumerate(articles):
        s = " ".join(card.text_content().split())
        ref = re.search(r"Set (\d+)", s)[1]
        fol, side = re.search(r"Folio(?: (\d+[rv]?))? Page Position(.*?) Comment", s).groups()
        src = card.xpath(".//img/@src")
        assert len(src) <= 1 and (bool(src) == (ref != "999")), (book, i)
        if not fol:
            assert not src
            continue
        side = side.strip()
        order = (int(fol.rstrip("rv")), int(fol.endswith("v")), position[side], i)
        flag = "available" if src else "missing"
        url = ""
        if src:
            file = unquote(src[0]).strip().removeprefix("./data/images/")
            assert re.fullmatch(book + r"_[a-z0-9-]+\.jpg", file) and file not in seen, file
            seen.add(file)
            url = "https://tulip.hort.purdue.edu/herbalimages/data/images/" + file
        if book == "m652" and fol in ("110r", "22r"):
            flag = "uncertain"
        row = dict(book=book, item=image(book, i), catalogue=i, label=fol,
                   part=side, match=ref if src else "", status=flag, url=url)
        out.append((order, row))
    for rank, (_, r) in enumerate(sorted(out)):
        yield dict(r, order=rank)


def manifest(inventory, book):
    data = json.loads((inventory / book).read_bytes())
    a = data.get("items") or data["sequences"][0]["canvases"]
    for j in PAGES[book]:
        c = a[j]
        if book == "bl":
            label = c["label"]["en"][0].removeprefix("f. ")
            url = c["items"][0]["items"][0]["body"]["id"]
        else:
            label = c["label"].removeprefix("fol. ")
            url = c["images"][0]["resource"]["service"]["@id"]
            width = 768 if book in ("ott", "pal", "astro") else 512
            url += f"/full/{width},/0/default.jpg"
        if book == "ox" and j in (21, 22):
            status = "repeated-label"
        elif book == "basel" and j == 74:
            status = "unnumbered"
        else:
            status = "available"
        yield dict(book=book, item=image(book, j), catalogue=j, order=PAGES[book].index(j),
                   label=label, part="", match="", status=status, url=url)


def valencia():
    for i in range(3, 38):
        root = "https://weblioteca.uv.es/cgi-bin/iipsrv.fcgi"
        file = f"uv_ms_0838_{2*i+3:04}_f{i}r.jp2"
        u = root + "?FIF=/bdigital/europeana/servicio/ms/0838/" + file + "&WID=768&CVT=jpeg"
        yield dict(book="val", item=image("val", i), catalogue=2*i+3, order=i-3, label=f"{i}r",
                   part="", match="", status="available", url=u)


def build(folder):
    rows = []
    for book in WORKS:
        rows.extend(dioscorides(folder, book))
    for book in PAGES:
        rows.extend(manifest(folder, book))
    rows.extend(valencia())
    assert len(set(x["item"] for x in rows)) == len(rows)
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    rows = build(a.folder)
    write(a.out, rows)
    ct = defaultdict(int)
    for r in rows:
        ct[r["book"]] += int(bool(r["url"]))
    print(len(rows), dict(ct))
