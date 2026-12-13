"""Transcript extraction after calibration. All reading scores are diagnostics, never translations."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from itertools import product
import json
from pathlib import Path
import tempfile
import time

from channels import (
    AUTHORS, BASE, PLANS, V_RULES, counts_v, errors, mark, packets, plans, read_csv, results,
    rows, reference_texts, rule_id, save, select, statistics, symbols
)
from cuts import certificate
from verify import verify
from reader import choose, matrix, prepare, trial


def preflight(base, freq):
    for file in ("materials.csv", "geometry.csv", "inputs.json"):
        assert (base/file).read_bytes() == (freq/file).read_bytes()
    assert len(read_csv(base/"certificates.csv")) == 240
    assert len(read_csv(freq/"profiles.csv")) == 32
    return read_csv(base/"decisions.csv"), read_csv(freq/"results.csv")


def proof(path, seq, data, tag, keep=True):
    cert = certificate(seq)
    verify(seq, cert)
    if keep:
        save(path/(tag+".json"), dict(sequences=seq, certificate=cert,
                                      locus=[x[0] for x in data], scope=tag))
    return cert


def summary(name, phase, src, seq, mode, rule, cert, saved):
    info = statistics(seq)
    assert cert["edges"] == info["transitions"]
    sizes = [len(q) for q in seq if q]
    assert sum(sizes) == info["n"]
    alt = dict(mode=mode, plan=name, phase=phase, rule=rule, proof=saved,
               hands="".join(sorted({q[1] for q, s in zip(src,seq) if s})),
               mask=mark(sizes), **info, loops=cert["loops"], lower=cert["changes"],
               upper=cert["upper"], gap=cert["upper"]-cert["changes"],
               upper_rate=cert["upper"]/cert["edges"] if cert["edges"] else "")
    return alt


def by_hand(src, seq, mode, label):
    hands = sorted({x[1] for x in src})
    groups = []
    for hand in hands:
        q = [s for x, s in zip(src, seq, strict=True) if x[1]==hand and s]
        if not q:
            continue
        h = Counter(x for w in q for x in w)
        if mode == "J":
            yield dict(tag=label, hand=hand, n=h.total(), types=len(h), bad22="", bad26="")
        else:
            v = counts_v(q)
            yield dict(tag=label, hand=hand, n=h.total(), types=len(h),
                       bad22=errors(v), bad26=errors(v, 26))


def targets(out):
    bundles = results(out/"proofs")
    subset = []
    histograms = []
    proofs = []
    annotations = []
    templates = {}
    j_modes = ("ZL","IT","ZL-char","IT-char")
    for tr in j_modes:
        parsed = plans(tr)
        for g in "AB":
            name = f"{tr}-{g}"
            phases = select(g, parsed)
            modes = ("J", "V", "R") if tr in ("ZL","IT") else ("J",)
            for m in modes:
                st = time.monotonic()
                left, right = [packets(lines, m) for lines in phases]
                for rule in ([None] if m == "J" else V_RULES):
                    rid = "J" if rule is None else rule_id(rule)
                    where = [("all",left+right),("test",right),("fit",left)]
                    if m == "J":
                        by = sorted({row[1] for row in left+right})
                        where += [("hand"+h,[row for row in left+right if row[1]==h]) for h in by]
                    for phase, src in where:
                        seq = symbols(src, rule)
                        tag = "-".join((m, name, phase, rid))
                        if m != "J":
                            v = counts_v(seq)
                            histograms.append(dict(tag=tag, plan=name, mode=m, phase=phase, rule=rid,
                                n=sum(v), types=sum(y>0 for y in v), bad22=errors(v),
                                bad26=errors(v,26), **{f"code{i:02d}": y for i,y in enumerate(v)}))
                        if phase=="all":
                            annotations.extend(by_hand(src, seq, m, tag))
                        if phase=="fit" and m != "J":
                            continue
                        saved = m == "J" or phase == "all"
                        cert = proof(bundles, seq, src, tag, keep=saved)
                        item = summary(name,phase,src,seq,m,rid,cert,tag if saved else "")
                        if m != "J":
                            assert item["n"] == sum(v)
                        subset.append(item)
                        templates[item["mask"]] = [len(q) for q in seq if q]
                        if phase != "all":
                            continue
                        for (loc, hand, _), row in zip(src,seq,strict=True):
                            if m == "J" and row:
                                proofs.append(dict(plan=name, locus=loc, hand=hand, n=len(row),
                                    edges=len(row)-1, units=" ".join(row)))
                print(m, name, "done", round(time.monotonic()-st, 2), flush=True)
    rows(out/"graphs.csv", subset)
    rows(out/"histograms.csv", histograms)
    rows(out/"hands.csv", annotations)
    rows(out/"positions.csv", proofs)
    save(out/"layouts.json", templates)


def score_transcript(out, baseline, checked, sensitivity, source=reference_texts):
    records, detail = [], {}
    with tempfile.TemporaryDirectory() as tmp:
        models = prepare(tmp, matrix(source()))
        assert {k:v[3] for k,v in models.items()} == json.loads((baseline/"models.json").read_text())
        for tr in ("ZL", "IT"):
            raw = plans(tr)
            for g, mode in product("AB", ("J","R")):
                p = tr+"-"+g
                for lang in AUTHORS:
                    passed = [r for r in checked if (r["plan"],r["mode"],r["lang"])==(p,mode,lang)
                              and int(r["passed"])]
                    if not passed:
                        continue
                    skew, = [r for r in sensitivity if (r["plan"],r["mode"],r["lang"])==(p,mode,lang)]
                    label = f"{mode}-{p}-{lang}"
                    stream, choice = choose(mode,[packets(phase,mode) for phase in select(g,raw)])
                    s, meta, key = trial(stream, models[lang])
                    detail[label] = dict(**meta, assignments=key)
                    records.append(dict(id=label, plan=p, mode=mode, lang=lang, choice=choice,
                                        tested_widths="+".join(r["width"] for r in passed),
                                        skew_pass=skew["passed"], skew_n=skew["n"],
                                        skew_complete=int(skew["passed"]==skew["n"]), **s))
                    print(label, "gate", s["calls"], flush=True)
    save(out/"fits.json", detail)
    rows(out/"transfer.csv", records)


def run(out, baseline, skew):
    if not __debug__:
        raise RuntimeError("Assertions required")
    gates, profiles = preflight(baseline, skew)
    results(out)
    targets(out)
    score_transcript(out, baseline, gates, profiles)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--baseline", type=Path, default=BASE/"etalonnage")
    p.add_argument("--skew", type=Path, default=BASE/"frequences")
    run(**vars(p.parse_args()))
