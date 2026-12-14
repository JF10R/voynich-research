"""Temporary viewing crops. Retain only the map and readers' attributes, never the photos."""
from pathlib import Path
import random
import sys
from PIL import Image
from acquire90 import sources
from notices90 import write


def render(source, target):
    target.mkdir(exist_ok=False, parents=True)
    result = []
    for i, (name, rows) in enumerate([
        ("B", sources("ross.csv")),
        ("Y", [r for r in sources("yale.csv") if r["status"]=="baths"])]):
        random.Random(904126 + i).shuffle(rows)
        for j,r in enumerate(rows):
            key = f"{name}{j+1:02}"
            with Image.open(source / (r["item"] + ".jpg")) as inp:
                if name=="B":
                    box=(86,142,628,920)
                    pic = inp.crop(box)
                else:
                    box=(0,0,*inp.size)
                    pic=inp.copy()
                    pic.thumbnail((995,1300))
                pic.save(target / (key+".png"))
                result.append(dict(card=key, item=r["item"], label=r["label"], box=" ".join(map(str,box))))
    write(target.parent/"cards.csv", result)


if __name__=="__main__":
    render(Path(sys.argv[1]),Path(sys.argv[2]))
