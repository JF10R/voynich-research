"""Development and reserved retrieval controls. Selection is independent of visual scores."""
from pathlib import Path
import argparse
from collections import Counter
import numpy as np
import csv
from match90 import PLANTS, read, galleries, predict, documented, keys, Gallery, series


def apply_readings(rows, book):
    assert book in ("fi", "ox")
    readings = []
    for key in ("a", "b"):
        dest = Path(__file__).resolve().parent / "lectures" / (book + "-" + key + ".csv")
        with dest.open(encoding="utf8", newline="") as f:
            readings.append({int(r["index"]): r["numero"] for r in csv.DictReader(f)})
    for r in rows:
        a, b = [table.get(int(r["catalogue"]), "") for table in readings]
        r["match"] = a if a == b and a.isdigit() else ""
    nums = [r["match"] for r in rows if r["match"]]
    assert len(nums) == len(set(nums))


def save(path, rows):
    with path.open("x", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def grade(query, witnesses, distractors, cache, method, null_draws=999):
    qrows, qvecs = read(query, cache)
    if query == "fi":
        apply_readings(qrows, query)
    tables = {}
    for b in witnesses:
        r, _ = read(b, cache)
        if query == "fi":
            apply_readings(r, b)
        tables[b] = Gallery(r, series(r), None)
    cases = documented(qrows, tables)
    if query == "fi":
        # Remove known references before forming the first disjoint quartet.
        for r in qrows:
            if r["match"] and (int(r["match"]) <= 4 or 70 <= int(r["match"]) <= 74):
                r["match"] = ""
        cases = documented(qrows, tables)
    assert cases
    a = np.array([j for i, _ in cases for j in [i, i+2]])
    g = galleries(qvecs[a], witnesses + distractors, cache, method)
    guesses = [predict(g, 2*k, 2*k+1) for k in range(len(cases))]
    h = galleries(qvecs[a+1], witnesses + distractors, cache, method)
    report, accept = [], []
    swaps = []
    for k, ((i, targets), (b, j)) in enumerate(zip(cases, guesses)):
        n = len(g[b].rows)
        r = [g[b].ranks[2*k, j], h[b].ranks[2*k, j+1], g[b].ranks[2*k+1, j+2],
             h[b].ranks[2*k+1, j+3]]
        match = (b, j) in targets
        passed = bool(10*max(r) <= n)
        # Counterfactuals keep the queried pair of hidden positions together.
        gate = (10*max(r[0], r[2]) <= n)
        swaps.append(gate & (10*h[b].ranks[::2, j+1] <= n) & (10*h[b].ranks[1::2, j+3] <= n))
        accept.append(int(match and passed))
        report.append(dict(method=method, query=qrows[i]["item"], sequence=" ".join(keys(qrows, i)),
                           expected=" ".join(g[t].rows[s]["item"] for t, s in targets), chosen=g[b].rows[j]["item"],
                           predicted=" ".join(g[b].rows[j+offset]["item"] for offset in (1,3)),
                           observed=" ".join(qrows[i+offset]["item"] for offset in (1,3)),
                           count=n, rank1=r[0], rank2=r[1], rank3=r[2], rank4=r[3],
                           exact=int(match), passes=int(passed), qualified=int(match and passed)))
    matrix = np.array(swaps)
    assert sum(t["passes"] for t in report) == int(np.trace(matrix))
    rng = np.random.default_rng(90103)
    sims = []
    for _ in range(null_draws):
        j = rng.permutation(len(cases))
        sims.append(int(matrix[np.arange(len(cases)), j].sum()))
    successes = int(matrix.trace())
    false = int(matrix.sum()) - successes
    summary = dict(query=query, method=method, series=len(cases), found=sum(t["exact"] for t in report),
                   passes=successes, qualified=sum(accept), wrong_successors=false,
                   wrong_total=len(cases)*(len(cases)-1), draws=null_draws,
                   shuffled_at_least=sum(t >= successes for t in sims), shuffled_max=max(sims),
                   shuffled_hist=" ".join(f"{k}={v}" for k, v in sorted(Counter(sims).items())))
    return report, summary


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cache", type=Path)
    p.add_argument("path", type=Path)
    p.add_argument("mode", choices=("pilot","reserved","transfer"))
    p.add_argument("--method", choices=("cls","patch","grid","object","mix"))
    args = p.parse_args()
    args.path.mkdir(parents=True, exist_ok=True)
    reports, summaries = [], []
    if args.mode == "pilot":
        query, witnesses, distractions = "jac", ("m652",), ("ox","bl","basel")
        methods = ("cls","patch","grid","object","mix")
    else:
        if not args.method:
            p.error("Specify the method frozen after development.")
        query, witnesses = ("nap", ("m652","jac")) if args.mode == "reserved" else ("fi", ("ox",))
        distractions = tuple(b for b in PLANTS if b not in witnesses + (query,))
        methods = (args.method,)
    for method in methods:
        data, summary = grade(query, witnesses, distractions, args.cache, method)
        reports.extend(data)
        summaries.append(summary)
        print(method, summary["qualified"], "qualified of", len(data), "found", summary["found"],
              "wrong pairs", summary["wrong_successors"], flush=True)
    save(args.path / (args.mode + ".csv"), reports)
    save(args.path / (args.mode + "-summary.csv"), summaries)
