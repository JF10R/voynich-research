"""An elementary certificate for arbitrary reversible transitions on the agreed word units."""
from pathlib import Path
import argparse
from common import generate, results, rows
from channels import printable
from corpus import IVT, FNS, LINE, read_pin


def raw_rows(tr):
    rows = {}
    for n, s in enumerate(read_pin(IVT/FNS[tr]).decode("utf-8-sig").splitlines(), 1):
        match = LINE.match(s)
        if match and match[4] == "P0":
            loc = match[1] + "." + match[2]
            assert loc not in rows
            rows[loc] = n
    return rows


def witness(group, provenance):
    items = generate("both", group, "word")
    units = set("".join(q.code for q in items))
    known = set()
    sequence = []

    def record(q, new):
        loc, j = q.id.split("#")
        sequence.append(dict(group=group, n=len(sequence)+1, loc=loc, word=j,
                             ZL=provenance["ZL"][loc], IT=provenance["IT"][loc],
                             EVA=printable(q.code, "ZL"), code=q.code,
                             units=" ".join(printable(c, "ZL") for c in q.code),
                             fixes=" ".join(printable(c, "ZL") for c in new)))

    # r(b)=r(a) if o, r, or all go from a to b. Thus a=b by injectivity.
    # The same holds with o(b)=o(a) in the reverse direction.
    for seed in ("o", "r", "or"):
        q = next(q for q in items if q.code == seed)
        record(q, "or" if seed == "or" else "")
    known.update("or")
    ordered = sorted(items, key=lambda q: (len(q.code), q.id))
    while units - known:
        for q in ordered:
            remaining = [c for c in q.code if c not in known]
            if len(remaining) == 1:
                record(q, remaining)
                known.update(remaining)
                break
        else:
            raise ValueError("Induction incomplete")
    return sequence


def run(out):
    if not __debug__:
        raise ValueError("Assertions required")
    results(out)
    numbers = {k:raw_rows(k) for k in ("ZL", "IT")}
    for g in "AB":
        seq = witness(g, numbers)
        rows(out / (g+".csv"), seq)
        print(g, len(seq), "words,", len(seq)-1, "fixed units")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    run(**vars(cli.parse_args()))
