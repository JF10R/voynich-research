"""The reader receives only the training symbols. The judge applies its frozen table."""
from __future__ import annotations

import subprocess
from collections import Counter
from pathlib import Path

from channels import LETTRES, PLANS, PRIOR, check_pin, mark, recover_rule, rule_id, symbols
from constraints import build
from search import lm_build, logscore, SETTINGS, SOLVER_SEED


def matrix(inputs):
    return {lang: {k: [v] for (family, k), v in inputs.items()
                   if family == "original" and k.startswith(lang + ":")
                   and k.split(":")[-1] not in {"celsus", "medieval", "59047"}}
            for lang in ("latin", "italien")}


def prepare(tmp, refs):
    check_pin(PRIOR/"src/key_search.cpp")
    exe = build(tmp, "key_search")
    models = {}
    for lang, ref in refs.items():
        path = Path(tmp)/lang
        lp, h = lm_build(ref, path)
        models[lang] = exe, path, lp, h
    return models


def fit(train, model):
    exe, path, lp, _ = model
    ids = {}
    for seq in train:
        for k in seq:
            ids.setdefault(k, len(ids))
    data = "\n".join(" ".join(str(ids[k]) for k in row) for row in train)+"\n"
    if len(ids) >= 1024 or len(ids) < 2:
        raise ValueError("No admissible training alphabet")
    cmd = [str(exe), str(path), str(SOLVER_SEED), str(SETTINGS["starts"]),
           str(SETTINGS["penalty"]), *map(str, SETTINGS["sweeps"])]
    procs = subprocess.check_output(cmd, input=data, text=True)
    starts = []
    keys = []
    for row in procs.splitlines():
        r, n, score, obj, *code = row.split()
        assert len(code) == len(ids) and len(starts) == int(r)
        key = {symbol: LETTRES[int(code[number])] for symbol, number in ids.items()}
        test = logscore(apply(train, key), lp)
        assert test["n"] == int(n) and abs(test["raw"]-float(score)) < 1e-5
        starts.append((float(obj), test["bits"], mark(key)))
        keys.append(key)
    assert len(starts) == SETTINGS["starts"]
    chosen = max(range(len(starts)), key=lambda i: starts[i][0])
    return keys[chosen], dict(training=mark(train), starts=starts, chosen=chosen)


def apply(seq, key):
    return ["".join(key.get(x, "?") for x in q) for q in seq]


def score(test, key, lp):
    # Local import avoided here: no need for a truth-bearing simulator.
    from random import Random
    text = apply(test, key)
    total = sum(map(len, text))
    score_ = logscore(text, lp)
    mixes = []
    for seed in range(895400, 895405):
        rng = Random(seed)
        s = ["".join(rng.sample(q, len(q))) for q in text]
        mixes.append(logscore(s, lp)["bits"])
    bits = score_["bits"]
    advantage = sum(mixes)/len(mixes)-bits
    return dict(bits=bits, gain=advantage, fifths=score_["n"], total=total,
                missed_fifths=score_["missing"], missing=sum(q.count("?") for q in text),
                calls=int(bits <= 3.60 and advantage >= 2), pred=mark(text), test=mark(test))


def choose(mode, packets_):
    rule = None if mode == "J" else recover_rule(packets_[0])
    return [symbols(part, rule) for part in packets_], rule_id(rule) if rule else "J"


def trial(data, model):
    train, test = data
    if any(sum(max(0, len(r)-4) for r in part) < n
           for part, n in zip(data, (250, 200), strict=True)):
        raise ValueError("Insufficient windows")
    k, meta = fit(train, model)
    metric = score(test, k, model[2])
    counts = Counter(x for q in train for x in q)
    return dict(nfit=counts.total(), types=len(counts), top=max(counts.values()),
                train5=sum(max(0, len(r)-4) for r in train),
                key_hash=mark(k), **metric), meta, k


def compare(test, key, truth):
    actual = apply(test, key)
    assert len(actual) == len(truth)
    correct = exact = all_rows = 0
    for a, b in zip(actual, truth):
        # A wrong phase can be too short or too long. Penalize at the packet level,
        # do not realign a row after seeing the reference.
        correct += sum(x == y for x, y in zip(a, b))
        exact += int(a == b and bool(b))
        all_rows += max(len(a), len(b))
    return dict(correct=correct, at_risk=all_rows, accuracy=correct/all_rows,
                intact_rows=exact, whole=int(actual == truth))
