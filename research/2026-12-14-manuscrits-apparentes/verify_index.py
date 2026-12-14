#!/usr/bin/env python3
"""Independent audit of fragment labels and star-section paragraph openings.

Run from the repository root with Python 3 and no third-party packages:
    python3 path/to/verify_index.py --data voynich_20261028/data
Use --details to include locators, assignments and minimum vertex covers in JSON.

Each row is a locus, in file order. Never drop an unreadable group, promote a
later group, or add a break. Local mode enumerates both choices at each comma.
A possible edge requires only one choice per endpoint. With at most one edge
per endpoint, choices on different matched pairs cannot conflict. Making each
uncertain group a universal wildcard relaxes all restrictions on its spelling.
A matching and an equally large vertex cover certify the resulting optimum.
"""

import argparse
from bisect import bisect_left
from itertools import product
import json
from pathlib import Path
import re


def extract(path):
    """Read only the unwrapped, single-transcription IVTFF layout of these two files."""
    labels, openings = {}, {}
    quire = section = None
    for line in path.read_text(encoding="ascii").splitlines():
        if not line or line.startswith("#"):
            continue
        if not line.startswith("<"):
            raise ValueError(f"Unexpected line or continuation in {path}: {line}")
        header, text = line[1:].split(">", 1)
        text = text.strip()
        if "," not in header:
            meta = dict(re.findall(r"\$([A-Z])=(.)", text))
            quire, section = meta.get("Q"), meta.get("I")
            continue
        locus, code = header.split(",")
        if quire in ("O", "S") and code[1:] == "Lf":
            rows = labels
        elif (quire, section, code[1:]) == ("T", "S", "P0") and text.startswith("<%>"):
            rows = openings
        else:
            continue
        if locus in rows or text.endswith("/"):
            raise ValueError(f"Duplicate or wrapped locus {locus}")
        # IVTFF 2.0, Tables 8, 10, 11. Retain the exceptional !Lf as unknown.
        text = re.sub(r"<[~-]>", ".", text)
        text = re.sub(r"<[!@][^>]*>|<[%$]>", "", text)
        if "<" in text or ">" in text:
            raise ValueError(f"Unrecognized markup at {locus}")
        rows[locus] = "?" if code[0] == "!" else text
    return labels, openings


def slots(text, width, mode, extra):
    """Return the union of attainable spellings at each fixed position."""
    # Even joining every comma cannot move part of the next hard group into
    # the window. Enumerate only the commas in this sufficient prefix.
    prefix = ".".join(text.split(".")[:width])
    first, *rest = prefix.split(",")
    choices = {"join": ("",), "split": (".",), "local": ("", ".")}[mode]
    result = [set() for _ in range(width)]
    for separators in product(choices, repeat=len(rest)):
        reading = first + "".join(s + r for s, r in zip(separators, rest))
        groups = reading.split(".")[:width]
        if len(groups) != width or not all(groups):
            raise ValueError(f"Short or empty opening in {text}")
        for i, word in enumerate(groups):
            # Braces enclose a ligature. Keep its letters. A high-ASCII EVA
            # code and an apostrophe are not formal IVTFF uncertainty marks.
            word = word.replace("{", "").replace("}", "")
            if "?" in word or "[" in word or (extra and not word.isalpha()):
                word = None
            result[i].add(word)
    return result


def longest(graph):
    """Strictly increasing pairs, with at most one edge per row or column."""
    tails = []
    for neighbors in graph:
        for j in sorted(neighbors, reverse=True):
            index = bisect_left(tails, j)
            tails[index:index + 1] = [j]
    return len(tails)


def certificate(graph):
    """Find a maximum matching and prove optimality by an equal-size cover."""
    mate = {}

    def augment(i, seen):
        for j in sorted(graph[i]):
            if j in seen:
                continue
            seen.add(j)
            if j not in mate or augment(mate[j], seen):
                mate[j] = i
                return True
        return False

    for i in range(len(graph)):
        augment(i, set())

    # Reach from unmatched left vertices along alternating paths. Every
    # neighbor of a reached row must be matched, or an augmentation exists.
    left = set(range(len(graph)))
    reached = left.difference(mate.values())
    frontier = list(reached)
    right = set()
    while frontier:
        for j in graph[frontier.pop()] - right:
            right.add(j)
            if mate[j] not in reached:
                reached.add(mate[j])
                frontier.append(mate[j])
    cover = left - reached
    if (len(set(mate.values())) != len(mate)
            or any(j not in graph[i] for j, i in mate.items())
            or any(i not in cover and not row <= right for i, row in enumerate(graph))
            or len(cover) + len(right) != len(mate)):
        raise AssertionError("Invalid matching or cover")
    return mate, cover, right


def audit(labels, openings, mode, extra, details):
    x, y = list(labels), list(openings)
    a = [slots(t, 1, mode, extra)[0] for t in labels.values()]
    b = [slots(t, 3, mode, extra) for t in openings.values()]
    unknown_a = {i for i, row in enumerate(a) if None in row}
    unknown_b = {j for j, row in enumerate(b) if any(None in s for s in row)}
    known = [s - {None} for s in a]
    first = [{j for j, row in enumerate(b) if s & row[0]} for s in known]
    heads = [set.union(*row) for row in b]
    edges = [{j for j, t in enumerate(heads) if s & t} for s in known]
    relaxed = [set(range(len(y))) if i in unknown_a else row | unknown_b
               for i, row in enumerate(edges)]
    candidates = sum(map(bool, edges))
    matching, cover_a, cover_b = certificate(relaxed)
    bound = min(len(a), len(b), candidates + len(unknown_a) + len(unknown_b))
    ordered, injective = longest(edges), len(certificate(edges)[0])
    if not ordered <= injective <= len(matching) <= bound:
        raise AssertionError("Inconsistent bounds")
    report = dict(
        commas=mode, labels=len(a), openings=len(b),
        pairs=sum(map(len, edges)), candidate_labels=candidates,
        position_one_pairs=sum(map(len, first)), position_one_labels=sum(map(bool, first)),
        ordered=ordered, injective=injective,
        unknown_labels=len(unknown_a), unknown_openings=len(unknown_b),
        additive_bound=bound, wildcard_injective_bound=len(matching),
        wildcard_ordered_bound=longest(relaxed),
    )
    if details:
        report.update(
            exact_edges=[[x[i], y[j], sorted(known[i] & heads[j])]
                         for i, row in enumerate(edges) for j in sorted(row)],
            uncertain_labels=[x[i] for i in sorted(unknown_a)],
            uncertain_openings=[y[j] for j in sorted(unknown_b)],
            wildcard_matching=[[x[i], y[j]] for j, i in sorted(matching.items())],
            wildcard_cover_labels=[x[i] for i in sorted(cover_a)],
            wildcard_cover_openings=[y[j] for j in sorted(cover_b)],
        )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("voynich_20261028/data"))
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--extra-unknowns", action="store_true",
                        help="Also treat nonalphabetic groups after unbracing as unknown.")
    args = parser.parse_args()
    results = {"extra_unknowns": args.extra_unknowns}
    for edition in ("ZL3b-n", "IT2a-n"):
        labels, openings = extract(args.data / (edition + ".txt"))
        results[edition] = [audit(labels, openings, mode, args.extra_unknowns, args.details)
                            for mode in ("join", "split", "local")]
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
