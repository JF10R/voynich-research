"""Create the metadata-only roster, paired sites and repeat-acquisition controls."""
from collections import Counter, defaultdict
from io import BytesIO, TextIOWrapper
import csv
import re
import sys
import zipfile
from data89 import (STUDIES, SOURCES, create, register, fileof, checked, dump, table)

sys.path.insert(0, str(STUDIES / "2026-12-13-signes-aux-espaces"))
from channels import plans

EXAMPLES = {"A1", "G4"}
REPEAT = {"f8r", "f93r", "f71r"}
PAT = re.compile("c[kt]h|[kt]ch")
OUT = "02-inventaire"


def boxes():
    out = {}
    index = register()[1]
    with zipfile.ZipFile(BytesIO(checked(SOURCES / "allen-glyph-map.zip"))) as z:
        with TextIOWrapper(z.open("glyph-map/letters.tsv"), encoding="utf8") as inp:
            for r in csv.DictReader(inp, delimiter="\t"):
                wid = r["word_id"]
                w = index[wid]["eva"]
                if not PAT.search(w) or len(re.findall("[ktpf]", w)) != 1 or r["eva"] not in ("t", "k"):
                    continue
                assert w[int(r["letter"])-1] == r["eva"] and wid not in out
                out[wid] = tuple(map(int, (r["x0"], r["y0"], r["x1"], r["y1"])))
    return out


def meta(wid, bounds, partition, line, w, i, agree, length):
    rec = register()[1][wid]
    a, b, c, d = rec["ink"]
    x, y, u, v = bounds[wid]
    found = PAT.search(w)
    s = found[0]
    return dict(id=wid, page=line.page if line else rec["image"], image=rec["image"],
                sheet=line.sheet if line else "", hand=line.hand if line else "",
                partition=partition, section=line.section if line else "",
                first=int(i==0), paragraph=int(line.role=="P") if line else "",
                pos=i+1, total=length, eva=w, it_same_position=agree, trust=rec["trust"],
                type=re.search("[kt]",s)[0], inserted=int(s[0]=="c"),
                prefix=w[:found.start()], suffix=w[found.end():], x0=a, y0=b, x1=c, y1=d,
                gx0=x, gy0=y, gx1=u, gy1=v)


def roster(bounds):
    it = {l.loc: l for ls in plans("IT-char") for l in ls}
    reg = register()[1]
    summary = Counter()
    words = {}
    for part, lines in zip(("fit","test"), plans("ZL-char")):
        for l in lines:
            for i,w in enumerate(l.words):
                if not w or not PAT.search(w):
                    continue
                summary["visible_pattern_strict_field"] += 1
                if len(re.findall("[ktpf]",w)) != 1:
                    summary["additional_tall_letter"] += 1
                    continue
                k = f"{l.loc}.w{i+1}"
                if k not in reg or reg[k]["eva"] != w:
                    summary["no_identical_pointer"] += 1
                    continue
                if k not in bounds:
                    summary["no_hint"] += 1
                    continue
                t = it.get(l.loc)
                agree = int(bool(t and len(t.words)==len(l.words) and t.words[i]==w))
                tag = "pilot" if l.sheet in EXAMPLES else "rephoto" if l.sheet=="Q1" else part
                summary[tag] += 1
                words[k] = meta(k,bounds,tag,l,w,i,agree,len(l.words))
    extra = {}
    for k in sorted(bounds):
        if reg[k]["image"] in REPEAT and k not in words:
            extra[k] = meta(k,bounds,"external",None,reg[k]["eva"],int(k.rsplit("w",1)[1])-1,"","")
    return words, extra, dict(summary)


def matching(words):
    pools = defaultdict(list)
    for k,w in words.items():
        if w["partition"] not in ("fit","test"):
            continue
        group = tuple(w[key] for key in ("page","hand","type","prefix","first"))
        pools[group].append(w)
    links = []
    for pool in sorted(pools.values(),key=lambda p:p[0]["id"]):
        def cost(a,b):
            # Word position in the line and proximity on the same page. No glyph dimension.
            pos = lambda x:(x["pos"]-1)/max(1,x["total"]-1)
            delta = (abs(pos(a)-pos(b)) + .25 * (a["paragraph"] != b["paragraph"])
                     + abs(a["y1"]-b["y1"])/4000)
            return round(delta,8), a["id"], b["id"]
        edges = sorted(cost(a,b) for a in pool if a["inserted"] for b in pool if not b["inserted"])
        used = set()
        for cost0,a,b in edges:
            if a in used or b in used:
                continue
            used.update((a,b))
            w = words[a]
            links.append(dict(pair=f"P{len(links)+1:03}", left=a, right=b, cost=cost0,
                              sheet=w["sheet"], page=w["page"], hand=w["hand"], type=w["type"],
                              first=w["first"], prefix=w["prefix"], partition=w["partition"],
                              both_it=w["it_same_position"] * words[b]["it_same_position"]))
        assert len(used)==2*min(sum(x["inserted"]==i for x in pool) for i in (0,1))
    return links


def main(out):
    words, extra, summary = roster(boxes())
    links = matching(words)
    labels = {p[n]:p["pair"] for p in links for n in ("left","right")}
    assert len(labels)==2*len(links)
    cases = []
    for k,w in sorted((words | extra).items()):
        purpose = []
        if k in labels:
            purpose.append("pair")
        if w["partition"]=="pilot":
            purpose.append("pilot")
        if w["image"] in REPEAT:
            purpose.append("rephoto")
        if purpose:
            cases.append(dict(**w, purpose="+".join(purpose), pair=labels.get(k,"")))
    table(out/"eligible.csv", (words[k] for k in sorted(words)))
    table(out/"pairs.csv",links)
    table(out/"sites.csv",cases)
    pages = sorted({w["image"] for w in cases} | {"f68r"})
    table(out/"pages.csv",(dict(page=p, file=fileof(p), **register()[0][p])for p in pages))
    for p in pages:
        checked(SOURCES/fileof(p), register()[0][p]["sha256"])
    result = dict(raw=summary, sites=len(cases), main_pairs=len(links),
                  main_pages=len(set(p["page"] for p in links)),
                  main_sheets=len(set(p["sheet"] for p in links)),
                  main_by_hand=dict(Counter(p["hand"] for p in links)),
                  main_BY_TYPE=dict(Counter(p["type"]for p in links)),
                  old_partition=dict(Counter(p["partition"] for p in links)),
                  IT_both=sum(p["both_it"] for p in links),
                  pilot_sites=sum("pilot"in w["purpose"] for w in cases),
                  repeat_sites=dict(Counter(w["image"] for w in cases if "rephoto"in w["purpose"])),
                  yale_files=len(pages))
    dump(out/"counts.json",result)
    print(result)


if __name__ == "__main__":
    main(create(sys.argv[1]))
