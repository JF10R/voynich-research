"""Produce explicit contradiction trees after the bounded search. No call to extension.steps."""
from pathlib import Path
import argparse

from resources import HERE, FIXED, read_csv, results, save
from samples import extensions


def explain(words, fixed, banned):
    if set(fixed) & banned:
        return {"forbidden": min(set(fixed) & banned)}
    for x in fixed:
        for y in fixed:
            if x!=y and y.startswith(x):
                return {"collision": [x,y]}

    # For each cited word, consume existing leaves of the prefix tree. Every valid
    # completion must add one of the available initial pieces of the remaining tail.
    def proof(table):
        starts = {}
        branch = None
        for w in words:
            tail = w
            while tail:
                leaf = next((c for c in table if tail.startswith(c)), None)
                if leaf is None:
                    break
                tail = tail[len(leaf):]
            if not tail:
                continue
            starts.setdefault(tail[0], w)
            allowed = tuple(tail[:k] for k in range(1,min(3,len(tail))+1)
                            if tail[:k] not in banned and not any(c.startswith(tail[:k]) for c in table))
            if not allowed:
                return {"word": w, "children": {}}
            option = (len(allowed),len(w),w,allowed)
            if branch is None or option<branch:
                branch = option
        if len(starts)+len(table)>26:
            return {"capacity": list(starts.values())[:27-len(table)]}
        if not branch:
            raise ValueError(("found an extension", table))
        _,_,w,allowed = branch
        return {"word": w, "children": {k: proof(table+(k,)) for k in allowed}}

    return proof(fixed)


def run(out,source):
    if not __debug__:
        raise ValueError("enable assertions")
    results(out)
    evidence = {}
    populations = {plan:sorted({x.code for x in data},key=lambda w:(len(w),w)) for plan,data in extensions()}
    for row in read_csv(source/"extensions.csv"):
        if row["status"]!="no":
            continue
        plan,how,atom = (row[k] for k in ("plan","how","atom"))
        key = plan+"-"+how+("-"+atom if atom else "")
        fixed = tuple(sorted(set(FIXED)|({atom} if how=="include" else set())))
        proof = explain(populations[plan], fixed, {atom} if how=="avoid" else set())
        evidence[key]=proof
        print(key, list(proof.items())[0])
    save(out/"trees.json",evidence)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    p.add_argument("--source",type=Path,default=HERE/"manuscrit")
    run(**vars(p.parse_args()))
