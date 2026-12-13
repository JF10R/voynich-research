"""Remove a known Project Gutenberg footer only. Material and all controls remain frozen."""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import tempfile

from channels import (BASE, REFERENCE, digest, normaliser, read_csv, reference_texts, results,
                      rows, save, mark)
from panel import files
import calibrate
import skew
import test_target
import library


def trim(src):
    books = src.copy()
    stats = []
    for name, path in sorted(files(REFERENCE).items()):
        if not re.fullmatch(r"italien:\d+", name):
            continue
        raw = path.read_text(encoding="utf8", errors="ignore")
        end = re.search(r"\*\*\* END|End of (?:the )?Project Gutenberg", raw, flags=re.I)
        assert end and raw[end.start()-1].isspace()
        prefix = [w for w in map(normaliser, raw[:end.start()].split()) if w][400:]
        key = ("original", name)
        whole = src[key]
        t = "".join(prefix)
        assert 0 < len(t) < len(whole) and whole.startswith(t)
        stats.append(dict(book=name, marker=end.group(), at=end.start(), whole=len(whole),
                          kept=len(t), removed=len(whole)-len(t), sha256=digest(t.encode())))
        books[key] = t
    assert len(stats) == 12
    return books, stats


def domains(out, folder, target, name="margins.csv"):
    graphs = {v["mask"]: int(v["packets"]) for v in read_csv(target/"graphs.csv")}
    keys = {(v["mode"],v["plan"],v["phase"],v["rule"]): v["mask"]
            for v in read_csv(target/"graphs.csv")}
    table = read_csv(folder/"minima.csv")
    selected = {v["mask"]: {} for v in table}
    tech = {"latin:celsus", "italien:59047", "italien:medieval", "latin:medieval"}
    for v in table:
        if v["book"] in tech and v["src"] == "original":
            selected[v["mask"]][v["book"]] = v
    extra = []
    for r in read_csv(folder/"bounds.csv"):
        if r["scope"] != "all" or r["phase"] not in ("all","test","separate"):
            continue
        m,p,h,q = (r[k] for k in ("mode","plan","phase","rule"))
        key = keys[m,p,h if h!="separate" else "all",q]
        n = int(r["n"])
        cap = int(r["upper"])
        breaks = graphs[key]-1
        same = list(selected[key].values())
        hits = sum(int(item.split(":")[1]) for v in same for item in v["survivors"].split()
                   if int(item.split(":")[0]) == cap)
        assert 0 < len(same) <= 4 and n-breaks-1 == int(r["steps"])
        extra.append(dict(mode=m,plan=p,phase=h,rule=q,n=n,upper=cap,breaks=breaks,
                          unbroken=int(r["min_unbroken"]),
                          any_layout=max(0,int(r["min_unbroken"])-breaks),
                          fixed_layout=int(r["min_window"]),survive=int(r["window_pass"]),
                          technical=len(same),technical_min=min(int(v["min_changes"]) for v in same),
                          technical_pass=hits,technical_windows=sum(int(v["windows"]) for v in same)))
    rows(out/name, extra)


def run(out, baseline, target, comparison):
    if not __debug__:
        raise RuntimeError("Assertions required")
    results(out)
    data, s = trim(reference_texts())
    rows(out/"prefixes.csv",s)
    source = lambda: data
    with tempfile.TemporaryDirectory() as t:
        base = Path(t)
        a, b, c, d = [base/v for v in ("calibration", "profiles", "transfer", "panel")]
        calibrate.run(a, source)
        for name in ("geometry.csv","materials.csv"):
            assert (a/name).read_bytes() == (baseline/name).read_bytes()
        skew.run(b,a,source=source)
        decisions, profiles = test_target.preflight(a,b)
        results(c)
        test_target.score_transcript(c,a,decisions,profiles,source=source)
        library.run(d,target,source)
        domains(out,d,target)
        registry = {}
        for src,names in [(a,("positives","scrambles","negatives","decisions")),
                          (b,("profiles","results")),(c,("transfer",)),(d,("bounds",))]:
            for item in names:
                x = item+".csv"
                file = src/x
                before = {a:baseline, b:baseline.parent/"frequences", c:target, d:comparison}[src]/x
                previous = read_csv(before)
                current = read_csv(file)
                assert len(previous)==len(current)
                keep = []
                for pre,post in zip(previous,current,strict=True):
                    if src == d:
                        assert all(post[v]==pre[v] for v in ("plan","phase","rule","mode","scope","upper"))
                        assert int(post["min_window"])>=int(pre["min_window"])
                        assert int(post["window_pass"])<=int(pre["window_pass"])
                        assert int(post["fixed_pass"])<=int(pre["fixed_pass"])
                        if post["scope"]=="all":
                            keep.append(post)
                    elif post["lang"]=="italien":
                        assert post.get("id")==pre.get("id")
                        if "test" in pre:
                            assert post["test"]==pre["test"]
                        keep.append(post)
                    else:
                        assert post==pre
                rows(out/x,keep)
                registry[x] = dict(saved=len(keep), total=len(current), entire_sha256=digest(file.read_bytes()))
        save(out/"replay.json",dict(files=registry,models=mark((a/"models.json").read_text()),
                                     other={str(f.relative_to(base)):digest(f.read_bytes())
                                            for f in base.rglob("*") if f.is_file()}))
        domains(out,comparison,target,"untrimmed.csv")
    print("Finished checking trimmed panel",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("--baseline",type=Path,default=BASE/"etalonnage")
    parser.add_argument("--target",type=Path,default=BASE/"manuscrit")
    parser.add_argument("--comparison",type=Path,default=BASE/"comparaison")
    run(**vars(parser.parse_args()))
