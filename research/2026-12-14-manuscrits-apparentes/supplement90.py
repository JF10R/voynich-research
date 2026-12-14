"""External controls for page-level retrieval. Exclude from the botanical target galleries."""
import argparse
import json
from pathlib import Path
from external90 import write, image


def build(inventory):
    rows = []
    for source, book, indices in (("fi","fi",range(8, 230)), ("well573","w573",range(15, 77))):
        data = json.loads((inventory / source).read_bytes())
        pages = data["sequences"][0]["canvases"]
        for i in indices:
            page = pages[i]
            service = page["images"][0]["resource"]["service"]["@id"]
            url = service + "/full/560,/0/default.jpg"
            rows.append(dict(book=book, item=image(book, i), order=i, catalogue=i, label=page["label"],
                             part="", match="", status="available", url=url))
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    write(a.out, build(a.folder))
