"""Rebuild the query register from two local, versioned sources and check bifolia."""
from collections import Counter, defaultdict
import argparse
import json
import re
from pathlib import Path
from external90 import ROOT, write, image

ZL = ROOT.parents[1] / "voynich_20261028/data/ZL3b-n.txt"
INDEX = ROOT.parents[1] / "voynich_resources/yale/image_index.json"
PREVIOUS = ROOT.parent / "2026-12-12-initiales-masquees/resultats/01-inventaire/split.json"


def build():
    pages = {}
    grouping = json.loads(PREVIOUS.read_bytes())["folio_to_sheet"]
    for line in ZL.read_text(encoding="latin1").splitlines():
        match = re.match(r"^<f(\d+)([rv])> +<! ", line)
        if not match or int(match[1]) > 56:
            continue
        codes = dict(re.findall(r"\$(\w)=(\w+)", line))
        sheet = codes["Q"] + codes["B"]
        assert grouping["f" + match[1]] == sheet
        if codes["I"] == "H":
            pages[match[1] + match[2]] = sheet, codes["H"]
    groups = defaultdict(list)
    for label, (sheet, hand) in pages.items():
        groups[sheet].append((label, hand))
    full = {s for s, a in groups.items() if len(a) == 4 and len({j[1] for j in a}) == 1}
    assert len(pages) == 109 and len(full) == 26
    rows = []
    receipt = []
    for meta in json.loads(INDEX.read_bytes()):
        i, label = meta["order"], meta["label"]
        sheet = hand = ""
        if label in pages:
            sheet, hand = pages[label]
            status = ("search" if label[-1] == "r" else "held") if sheet in full else "partial"
        elif 121 <= i <= 134:
            status = "diagram"
        elif 135 <= i <= 154:
            assert re.fullmatch(r"(?:7[5-9]|8[0-4])[rv]", label)
            status = "baths"
        else:
            continue
        item = image("yale", i)
        rows.append(dict(book="yale", item=item, order=i, catalogue=meta["url"].split("/")[5],
                         label=label, part=hand, match=sheet, status=status, url=meta["url"]))
        receipt.append(dict(item=item, sha256=meta["sha256"], bytes=meta["size_bytes"],
                            width=meta["width"], height=meta["height"]))
    assert Counter(t["status"] for t in rows) == dict(search=52, held=52, partial=5, diagram=14, baths=20)
    return rows, receipt


if __name__ == "__main__":
    import csv
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    target = p.parse_args().out
    rows, receipt = build()
    write(target / "yale.csv", rows)
    with (target / "hash-yale.csv").open("x", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, list(receipt[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(receipt)
    print(len(rows), "Yale images")
