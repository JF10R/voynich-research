"""Select the independent run of pages and nearby distractors. Zero-based indices."""
from pathlib import Path
import json
import sys
from external90 import write, image


def build(folder):
    data = json.loads((folder / "ross").read_bytes())
    pages = data["sequences"][0]["canvases"]
    rows = []
    for j, i in enumerate(range(42, 66, 2)):
        c = pages[i]
        url = c["images"][0]["resource"]["service"]["@id"] + "/full/768,/0/default.jpg"
        rows.append(dict(book="ross", item=image("ross", i), order=j, catalogue=i,
                         label=c["label"], part="", match="", status="available", url=url))
    return rows


if __name__ == "__main__":
    write(Path(sys.argv[2]), build(Path(sys.argv[1])))
