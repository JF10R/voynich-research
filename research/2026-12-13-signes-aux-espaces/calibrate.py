"""Calibrate extraction, mathematical certificates, and actual hidden-key transfer before target."""
from __future__ import annotations

import argparse
import json
import random
import tempfile
from collections import defaultdict
from itertools import chain, product
from pathlib import Path

from channels import (
    AUTHORS, PLANS, PIN, VOWELS, check_pin, control_texts, counts_v, eligible, errors,
    imitation, mark, packets, plans, reference_texts, results, rows, save, select,
    statistics, timm
)
from cuts import certificate, cut_count, toy_checks
from verify import verify
from fixtures import allocate, availability, fixed_tests, masks, randomize_variants, shuffle
from reader import choose, compare, matrix, prepare, trial


def cert_test(seq, truth, width, mode, rule):
    c = certificate(seq)
    upper = verify(seq, c)
    changes = cut_count(truth, VOWELS)
    assert changes <= upper
    if mode == "R":
        assert errors(counts_v(seq), width) == 0
    return dict(true_cut=changes, feasible=c["changes"], cap=upper, edges=c["edges"],
                entries=len(c["vertices"]), graph=mark(c))


def save_material(out, source=reference_texts):
    for path in PIN:
        check_pin(path)
    data = masks()
    refs = matrix(source())
    assert sum(map(len, refs.values())) == 47
    docs = control_texts()
    plain, materials = allocate(data, docs, {k: {b: words[0] for b, words in v.items()}
                                            for k, v in refs.items()})
    rows(out/"geometry.csv", availability(data))
    rows(out/"materials.csv", materials)
    save(out/"inputs.json", dict(control={k: dict(length=len(t), digest=mark(t))
                                          for k, t in docs.items()},
                                 training={k: {tag: mark(t) for tag, t in v.items()}
                                           for k, v in refs.items()},
                                 files={p.name: h for p, h in PIN.items()}))
    return data, refs, plain


def synthetic(data, plain, models, out):
    controls, certificates, negatives = [], [], []
    work = {}
    for meta, rule, fixture in fixed_tests(plain, data):
        written, truth, oracle, solution, extra = fixture
        lang, mode, width = meta["lang"], meta["mode"], meta["width"]
        cipher, chosen = choose(mode, written)
        s, h, k = trial(cipher, models[lang])
        matched = compare(cipher[1], k, truth[1])
        controls.append(dict(**meta, **s, **matched, rule=extra["true_rule"], picked=chosen,
                             recovered_rule=int(chosen == extra["true_rule"]), seed=extra["seed"],
                             longer=extra["longer"], carrier_hash=extra["carrier"]))
        work[meta["id"]] = dict(**h, oracle=extra)
        # A shuffling decoy is derived from the true extracted symbols. Identity of the
        # true rule is given to this decoy only. All weights are re-fitted.
        noisy = [shuffle(p, extra["seed"]+2+j) for j, p in enumerate(oracle)]
        f, info, _ = trial(noisy, models[lang])
        negid = meta["id"] + "-shuffle"
        negatives.append(dict(id=negid, mode=mode, plan=meta["plan"], lang=lang,
                              source="shuffle", rule=extra["true_rule"], **f))
        work[negid] = info
        for part, seq, target in zip(("fit", "test", "all"), (*oracle, oracle[0]+oracle[1]),
                                     (*truth, truth[0]+truth[1]), strict=True):
            checked = cert_test(seq, target, width, mode, rule)
            certificates.append(dict(id=meta["id"], side=part, **checked))
        print(meta["id"], "hits", matched["correct"], matched["at_risk"],
              "gate", s["calls"], "decoy", f["calls"], flush=True)
    assert len(controls) == 80 and len(negatives) == 80 and len(certificates) == 240
    rows(out/"positives.csv", controls)
    rows(out/"certificates.csv", certificates)
    rows(out/"scrambles.csv", negatives)
    save(out/"hidden.json", work)
    return controls, negatives


def decoy_data(data):
    for tr in ("ZL", "IT"):
        fakes = imitation(plans(tr), 342973 + int(tr == "IT"))
        for g in "AB":
            p = f"{tr}-{g}"
            for m in ("J", "R"):
                raw = data[m, p]
                if not eligible((m, raw)):
                    continue
                fake = [packets(phase, m) for phase in select(g, fakes)]
                if eligible((m, fake)):
                    stream, r = choose(m, fake)
                    yield m, p, "copy", r, stream, None
                else:
                    yield m, p, "copy-short", "-", None, None
                if m == "J":
                    stream, r = choose(m, raw)
                    yield m, p, "joints", r, [shuffle(q, 129876+j)
                                                  for j, q in enumerate(stream)], None
                else:
                    rng = random.Random(214368)
                    parts = [randomize_variants(q, rng) for q in raw]
                    stream, r = choose(m, [item[0] for item in parts])
                    yield m, p, "variants", r, stream, [item[1] for item in parts]
    for m in ("J", "R"):
        short = [packets(phase, m) for phase in timm()]
        if eligible((m, short)):
            stream, r = choose(m, short)
            yield m, "*", "timm", r, stream, None
        else:
            yield m, "*", "timm-short", "-", None, None


def negative_controls(data, models, out):
    table = []
    logs = {}
    for m, p, source, r, seq, changed in decoy_data(data):
        if not seq:
            logs[f"{m}-{p}-{source}"] = dict(skipped="short")
            continue
        whole = seq[0]+seq[1]
        cert = certificate(whole)
        verify(whole, cert)
        for lang in AUTHORS:
            rec, info, _ = trial(seq, models[lang])
            ident = f"{m}-{p}-{source}-{lang}"
            logs[ident] = dict(**info, moves=changed, upper=cert["upper"],
                               edges=cert["edges"], cert_digest=mark(cert))
            table.append(dict(id=ident, mode=m, plan=p, lang=lang, source=source,
                              rule=r, **rec))
            print(ident, "gate", rec["calls"], flush=True)
    rows(out/"negatives.csv", table)
    save(out/"decoys.json", logs)
    return table


def decide(positives, negatives, unavailable):
    result = []
    for mode, p, lang in product(("J", "R"), PLANS, AUTHORS):
        decoys = [x for x in negatives if x["plan"] in ("*", p) and x["lang"] == lang and x["mode"] == mode]
        for w in ((22, 48, 96) if mode == "J" else (22, 32)):
            a = [x for x in positives if (mode, p, lang, w) == (x["mode"], x["plan"], x["lang"], int(x["width"]))]
            if not a:
                continue
            assert len(a) == (2 if mode == "J" else 4)
            passing = sum(int(x["calls"]) and float(x["accuracy"]) >= .90 for x in a)
            alarms = sum(int(x["calls"]) for x in decoys)
            short = int(any(f"{mode}-{q}-{z}-short" in unavailable for q, z in ((p,"copy"),("*","timm"))))
            result.append(dict(mode=mode, plan=p, lang=lang, width=w, tested=len(a),
                               successes=passing, min_acc=min(float(x["accuracy"]) for x in a),
                               decoys=len(decoys), alerts=alarms, short=short,
                               passed=int(passing == len(a) and not alarms and not short)))
    return result


def run(out, source=reference_texts):
    if not __debug__:
        raise RuntimeError("Assertions required")
    results(out)
    save(out/"tests.json", toy_checks())
    data, refs, plain = save_material(out, source)
    with tempfile.TemporaryDirectory() as tmp:
        models = prepare(tmp, refs)
        save(out/"models.json", {k: v[3] for k, v in models.items()})
        pos, scr = synthetic(data, plain, models, out)
        extra = negative_controls(data, models, out)
    gates = decide(pos, scr+extra, json.loads((out/"decoys.json").read_text()))
    rows(out/"decisions.csv", gates)
    print("Reader conditions passed", sum(x["passed"] for x in gates), len(gates))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
