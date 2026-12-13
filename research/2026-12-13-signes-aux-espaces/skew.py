"""Profile-matched hidden controls. No fitting to a manuscript test partition."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
import tempfile

from calibrate import cert_test, save_material
from channels import (
    AUTHORS, BASE, LETTRES, PLANS, control_texts, lengths, mark, read_csv, results,
    rows, save, statistics, symbols, take
)
from fixtures import carry_bits, carry_joint, shuffle
from reader import choose, compare, prepare, trial


def allocate_types(frequencies, training, m):
    reference = Counter(training)
    remaining = reference.copy()
    if m == "J":
        all_symbols = set(frequencies)
        for x in "yklnrdmoaq":
            for y in "qkdtaopsly":
                if len(all_symbols) < len(frequencies) + 22:
                    all_symbols.add(x+"|"+y)
    else:
        all_symbols = set(range(32))
    # Empty codes at the tail allow transfer-only letters even for restricted alphabets.
    mapping = {c: [] for c in LETTRES}
    uncovered = set(LETTRES)
    candidates = sorted(all_symbols, key=lambda k: (-frequencies[k], k))
    for i, x in enumerate(candidates):
        absent = [c for c in LETTRES if c in uncovered]
        must_cover = len(candidates)-i == len(absent)
        if not frequencies[x] and not absent:
            break
        pool = absent if must_cover or not frequencies[x] else LETTRES
        c = max(pool, key=lambda k: remaining[k])
        mapping[c].append(x)
        remaining[c] -= frequencies[x]
        uncovered.discard(c)
    assert not uncovered
    return mapping


def encipher(plain, mapping, counts, rng):
    symbols_ = {}
    for letter, k in Counter(plain).items():
        types = mapping[letter]
        weights = [counts[v] for v in types]
        if not sum(weights):
            weights = [1]*len(types)
        mass = sum(weights)
        quota = [k * w // mass for w in weights]
        order = sorted(range(len(types)), key=lambda i: -(k * weights[i] % mass))
        for i in order[:k-sum(quota)]:
            quota[i] += 1
        pool = [x for x, n in zip(types, quota, strict=True) for _ in range(n)]
        assert len(pool) == k
        rng.shuffle(pool)
        symbols_[letter] = pool
    return [symbols_[c].pop() for c in plain]


def matched(parts, texts, mode, rule, seed):
    rng = Random(seed)
    # The test phase is never read to choose a distribution.
    counts = Counter(x for line in symbols(parts[0], rule) for x in line)
    mapping = allocate_types(counts, texts[0][:counts.total()], mode)
    inverse = {x: c for c in mapping for x in mapping[c]}
    assert len(inverse) == sum(map(len, mapping.values()))
    carriers, original, encoded = [], [], []
    moves = 0
    for part, text in zip(parts, texts, strict=True):
        widths = lengths(part, rule)
        t = text[:sum(widths)]
        stream = encipher(t, mapping, counts, rng)
        groups = []
        seq = []
        for (loc, hand, ws), v in zip(part, take(stream, widths), strict=True):
            w, changed = carry_joint(ws, v) if mode == "J" else carry_bits(ws, v, rule)
            groups.append((loc, hand, w))
            moves += changed
            seq.append(tuple(v))
        assert symbols(groups, rule) == seq
        assert "".join(inverse[x] for a in seq for x in a) == t
        carriers.append(groups)
        original.append(take(t, widths))
        encoded.append(seq)
    made = Counter(x for line in encoded[0] for x in line)
    assert made.total() == counts.total()
    other = sum(abs(counts[q]-made[q]) for q in (set(counts) | set(made))) / (2*counts.total())
    return (carriers, original, encoded,
            dict(ref_types=len(counts), ref_top=max(counts.values()), true_types=len(made),
                 true_top=max(made.values()), tv=other, table=mark(inverse), enlarged=moves,
                 lost=len(counts.keys()-made.keys()), correct_specification=mark(encoded)))


def run(out, baseline, **options):
    results(out)
    data, refs, plain = save_material(out, **options)
    assert (out/"materials.csv").read_bytes() == (baseline/"materials.csv").read_bytes()
    earlier = read_csv(baseline/"positives.csv")
    log = {}
    records = []
    with tempfile.TemporaryDirectory() as tmp:
        models = prepare(tmp, refs)
        assert json.loads((baseline/"models.json").read_text()) == {k: v[3] for k, v in models.items()}
        for i, info in enumerate(earlier):
            lang, name = info["lang"], info["source"]
            m, p = info["mode"], info["plan"]
            if info["width"] != ("96" if m == "J" else "32"):
                continue
            label = info["id"] + "-profile"
            fields = info["rule"]
            rule = None if m == "J" else (int(fields[0]), fields[1], int(fields[2]))
            seed = 877002+i
            written, truth, enc, report = matched(data[m,p], plain[lang,name,m,p], m, rule, seed)
            symbol_sides, chosen = choose(m, written)
            s, meta, key = trial(symbol_sides, models[lang])
            matched_ = compare(symbol_sides[1], key, truth[1])
            scrambled = [shuffle(seq, seed+31+j) for j, seq in enumerate(enc)]
            f, noise, _ = trial(scrambled, models[lang])
            proof = cert_test(enc[0]+enc[1], truth[0]+truth[1], 32 if m == "R" else None, m, rule)
            log[label] = dict(**meta, decoy=noise, proof=proof, noisy_scores=f)
            records.append(dict(id=label, lang=lang, mode=m, plan=p, book=name, seed=seed, rule=fields,
                                picked=chosen, **report, **s, **matched_, false_call=f["calls"],
                                pass_case=int(s["calls"] and matched_["accuracy"]>=.9 and not f["calls"])))
            print(label, "case", records[-1]["pass_case"], "wrong calls", f["calls"], flush=True)
    assert len(records) == 32
    rows(out/"profiles.csv", records)
    save(out/"checks.json", log)
    by_plan = []
    for p in PLANS:
        for m in ("J","R"):
            for lang in AUTHORS:
                cases = [r for r in records if (r["mode"],r["plan"],r["lang"]) == (m,p,lang)]
                if not cases:
                    continue
                assert len(cases) == (2 if m == "J" else 4)
                by_plan.append(dict(plan=p, mode=m, lang=lang, n=len(cases),
                                      passed=sum(r["pass_case"] for r in cases),
                                      worst_tv=max(r["tv"] for r in cases),
                                      worst_acc=min(r["accuracy"] for r in cases)))
    rows(out/"results.csv", by_plan)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--baseline", type=Path, default=BASE/"etalonnage")
    run(**vars(p.parse_args()))
