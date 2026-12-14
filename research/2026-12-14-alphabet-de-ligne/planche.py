"""Local evidence viewer. Embed original Yale image bytes. CSS crops do not change the originals."""
from base64 import b64encode
from csv import DictReader
from hashlib import sha256
from html import escape
from pathlib import Path
from math import sin,cos,atan2,pi,isclose
import argparse, json, os
from PIL import Image

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PAPER = BASE/"2026-12-14-quart-de-tour"/"resultats"
WHEEL = PAPER/"02-yale/degrees-00"
PAIR = BASE/"2026-12-14-roue-et-colonne"/"resultats/positions.csv"
HOLE = BASE/"2026-12-14-trous-du-parchemin"/"resultats/02-observe/decision.json"
ROOT = "https://github.com/alxbouchard/voynich-research/blob/main/research/"
D = pi / 180
CENTER = (1728,1459)
RADIUS = 925


def table(path, sep=","):
    with path.open("r", encoding="utf8", newline="") as f:
        return list(DictReader(f, delimiter=sep))


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def checked(name, manifest):
    base = Path(os.environ["PLACE_91"])
    if name.startswith("yale/"):
        path = Path(os.environ.get("YALE_91",base/"yale")) / Path(name).name
    else:
        path = base/name
    if sha256(path.read_bytes()).hexdigest() != manifest[name]["sha256"]:
        raise ValueError(f"Unexpected source {name}")
    return path


def intervals(manifest):
    raw = table(checked("f57v_prstence.tsv",manifest),"\t")
    arcs = [r for r in raw if r["prstenec"] == "2"]
    mid = []
    last = -1
    for r in arcs:
        a,b = float(r["uhel_zacatku"]),float(r["uhel_konce"])
        while a < last:
            a += 360
        while b < a:
            b += 360
        assert 0 < b-a < 12
        mid.append((a+b)/2)
        last = b
    assert len(mid)==68 and mid[-1] < mid[0]+360
    z = [mid[-1]-360] + mid + [mid[0]+360]
    return [[(z[i-1]+z[i])/2, z[i], (z[i]+z[i+1])/2] for i in range(1,69)]


def projected(angle, pivot):
    x = CENTER[0] + RADIUS*sin(angle*D) - pivot[0]
    y = CENTER[1] - RADIUS*cos(angle*D) - pivot[1]
    return angle + ((atan2(x,-y)/D - angle + 180) % 360 - 180)


def geometry(manifest):
    arcs = intervals(manifest)
    receipt = read(WHEEL/"geometry.json")
    rows = table(WHEEL/"intersections.csv")
    pivots = {}
    for key in ("flower","max_margin"):
        center = receipt["pivots"][key]["pivot"]
        readings = []
        for j in range(17):
            stations = [arcs[j+17*q] for q in range(4)]
            sectors = [[projected(a,center)-90*q for a in s] for q,s in enumerate(stations)]
            lo,hi = max(s[0] for s in sectors),min(s[2] for s in sectors)
            row, = [r for r in rows if r["pivot"]==key and int(r["station"])==j+1]
            assert isclose(lo,float(row["common_start"]),abs_tol=1e-8)
            assert isclose(hi,float(row["common_end"]),abs_tol=1e-8)
            assert isclose(hi-lo,float(row["slack"]),abs_tol=1e-8)
            assert int(row["overlap"])==int(hi>=lo)
            readings.append(dict(lo=lo,hi=hi,sectors=sectors))
        count = sum(r["hi"]>=r["lo"] for r in readings)
        assert count == (0 if key=="flower" else 17)
        pivots[key] = dict(center=center,count=count,rows=readings)
    assert min(range(17),key=lambda i:float(pivots["max_margin"]["rows"][i]["hi"]-
                                             pivots["max_margin"]["rows"][i]["lo"])) == 6
    counts=read(PAPER/"04-masque/holdout.json")
    assert [r["hits"] for r in counts["detail"]] == [7,10,7,2] and counts["total"]["hits"]==26
    assert read(PAPER/"06-espaces/status.json")["continuous"]["yes"]==66
    return dict(arcs=arcs,pivots=pivots)


def proof(manifest):
    series = table(checked("f66r_sloupce.tsv",manifest),"\t")
    marks = [r for r in series if r["druh"]=="znak"]
    assert len(marks)==34 and [int(r["poradi"]) for r in marks]==list(range(1,35))
    pairs = table(PAIR)
    assert len(pairs)==17 and [r["pair"] for r in pairs if int(r["pin"])] == ["5","12"]
    assert sum(int(r["hit_odd"]) for r in pairs if r["pin"]=="0") == 0
    assert sum(int(r["hit_either"]) for r in pairs if r["pin"]=="0") == 4
    for i,r in enumerate(pairs):
        r["region"]=[int(marks[2*i]["y_horni"])-21,int(marks[2*i+1]["y_dolni"])+21]
    hole = read(HOLE)
    assert hole["v"]["accepted"] and not hole["r"]["accepted"]
    assert [hole["v"]["full"][k] for k in ("page","x","y")]==["f106v",682,2039]
    assert round(hole["v"]["full"]["best"],5)==0.92675
    return pairs


def build(destination):
    if not __debug__:
        raise ValueError("Run without -O")
    manifest = {r["path"]:r for r in table(HERE/"SOURCES.csv")}
    settings = dict(**geometry(manifest),pairs=proof(manifest))
    pictures = []
    for oid in (1006187,1006192,1006263,1006261,1006178):
        name = ("" if oid==1006187 else "yale/")+f"{oid}.jpg"
        p = checked(name,manifest)
        with Image.open(p) as im:
            w,h = im.size
        uri = "data:image/jpeg;base64," + b64encode(p.read_bytes()).decode("ascii")
        pictures.append(f'<image id="y{oid}" width="{w}" height="{h}" href="{uri}"/>')
    fragment = (HERE/"planche.html.in").read_text(encoding="utf8")
    fragment = fragment.replace("{{MODEL}}",json.dumps(settings,ensure_ascii=False).replace("<",r"\u003c"))
    fragment = fragment.replace("{{IMAGES}}","\n".join(pictures))
    for number in (90,91,92,93,94,95,96,97,98,99,100,101):
        report, = [p for p in BASE.glob("2026-12-14-*/RAPPORT.md")
                   if p.read_text(encoding="utf-8").startswith(f"# {number} ·")]
        fragment = fragment.replace("{{"+str(number)+"}}",escape(ROOT+report.parent.name+"/"))
    assert "{{" not in fragment
    with destination.open("x",encoding="utf8") as f:
        f.write(fragment)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path,help="New local HTML file outside the repository")
    build(p.parse_args().output)
