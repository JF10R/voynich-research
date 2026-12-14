"""Does the sequence of captions point to a sequence of notices? Names only in the matcher."""
from collections import Counter, defaultdict
from itertools import groupby
from bisect import bisect_left
from dataclasses import dataclass
from pathlib import Path
from random import Random
import csv
import re
import sys

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "voynich_20261028/data"


@dataclass(frozen=True)
class Slot:
    loc: str
    page: str
    parts: tuple
    number: str = ""

    @property
    def token(self):
        return self.parts[0]


def write(path, records):
    with path.open("x", encoding="utf8", newline="") as file:
        w = csv.DictWriter(file, list(records[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(records)


def read_rows(name, key):
    with (HERE / "lectures" / (name + "-" + key + ".csv")).open(encoding="utf8") as f:
        return [r for r in csv.DictReader(f) if not r["nom"].startswith("Experimentum")]


def florence(name, key):
    a, b = [read_rows(name, c) for c in (key, "b" if key == "a" else "a")]
    ranks = Counter()
    out = []
    for x, y in zip(a, b, strict=True):
        k = int(x["index"])
        assert x["index"] == y["index"]
        nums = x["numero"]
        number = nums if nums.isdigit() and nums == y["numero"] else ""
        ranks[k] += 1
        pieces = x["nom"].lower().split()
        if pieces[:1] == ["herba"]:
            pieces = pieces[1:]
        token = (pieces[0] if pieces else "").removesuffix("?")
        if not re.fullmatch(r"[a-z]+", token):
            token = ""
        out.append(Slot(f"fi-{k:04}.{ranks[k]}", str(k), (token,), number))
    return out


def parts(raw, split, capacity):
    body = re.sub(r"<![^>]*>|<@[^>]*>|<[%$]>", "", raw).strip()
    body = re.sub(r"<[~-]>", ".", body)
    body = body.replace("!", "").replace("{", "").replace("}", "")
    groups = [w for w in body.replace(",", "." if split else "").split(".") if w]
    out = [w if re.fullmatch(r"[a-z]+", w) else "" for w in groups[:capacity]]
    # Short first line: keep a wildcard in the liberal bound. No crossing of a paragraph.
    if len(out) < capacity:
        out.append("")
    return tuple(out)


def manuscript(ed, split):
    illustrations, titles = [], []
    for line in (DATA / (ed + ".txt")).read_text(encoding="latin1").splitlines():
        page = re.match(r"^<(f\w+)>\s*<!", line)
        if page:
            pg = page[1]
            code = dict(re.findall(r"\$(\w)=(\w+)", line))
        m = re.match(r"^<([^,]+),(.)(\w\w)>\s*(.*)", line)
        if not m:
            continue
        loc, marker, kind, raw = m.groups()
        if code.get("Q") in ("O", "S") and kind == "Lf":
            value = parts(raw, split, 1) if marker != "!" else ("",)
            illustrations.append(Slot(loc, pg, value))
        if code.get("Q") == "T" and code.get("I") == "S" and kind == "P0" and \
                re.sub(r"<![^>]*>", "", raw).strip().startswith("<%>"):
            titles.append(Slot(loc, pg, parts(raw, split, 3)))
    return illustrations, titles


def index(headings):
    by_token = defaultdict(list)
    for j, terms in enumerate(headings):
        for t in set(terms):
            if t:
                by_token[t].append(j)
    return by_token


def ordered(labels, headings, path=False):
    """Longest chain. Reverse j scan prevents pairing a label to two notices."""
    mapping = index(headings)
    tips, tail, nodes = [], [], []
    for i, word in enumerate(labels):
        for j in reversed(mapping.get(word, ())):
            k = bisect_left(tips, j)
            if path:
                nodes.append((i, j, tail[k-1] if k else -1))
                if k == len(tail):
                    tail.append(len(nodes)-1)
                else:
                    tail[k] = len(nodes)-1
            if k == len(tips):
                tips.append(j)
            else:
                tips[k] = j
    if not path:
        return len(tips)
    n = tail[-1] if tail else -1
    result = []
    while n >= 0:
        i, j, n = nodes[n]
        result.append((i,j))
    return result[::-1]


def predict(labels, headings):
    # Even ranks are never available here. The function receives an explicit mask.
    assert all(t is None for t in labels[1::2])
    positions = index(headings)
    for i in range(1, len(labels) - 1, 2):
        x, y = positions.get(labels[i-1], []), positions.get(labels[i+1], [])
        if len(x) == len(y) == 1 and x[0] + 2 == y[0]:
            yield i, x[0] + 1


def evaluate(tag, a, b):
    labels = [s.token for s in a]
    headings = [s.parts for s in b]
    visible = [x if i % 2 == 0 else None for i,x in enumerate(labels)]
    guesses = list(predict(visible, headings))
    scored = []
    for i,j in guesses:
        ok = bool(a[i].number and b[j].number)
        scored.append(dict(group=tag, before=a[i-1].loc, hidden=a[i].loc, after=a[i+1].loc,
                           predicted=b[j].loc, label=labels[i], heading=" ".join(headings[j]),
                           exact=int(bool(labels[i]) and labels[i] in headings[j]),
                           illustration=a[i].number, rubric=b[j].number,
                           confirmed=int(a[i].number == b[j].number) if ok else ""))
    chain = ordered(labels, headings, True)
    mapping = index(headings)
    on_chain = set(chain)
    all_links = [dict(group=tag, image=a[i].loc, word=t, entry=b[j].loc,
                      position=headings[j].index(t)+1, illustration=a[i].number,
                      rubric=b[j].number, in_one_chain=int((i,j) in on_chain))
                 for i,t in enumerate(labels) for j in mapping.get(t, ())]
    any_match = sum(bool(mapping.get(t)) for t in labels)
    groups = [[q.parts for q in w] for _,w in groupby(b, key=lambda s:s.page)]
    rng = Random(90107)
    counts = Counter()
    for _ in range(999):
        lists = rng.sample(groups, len(groups))
        counts[ordered(labels, [t for row in lists for t in row])] += 1
    unknown_i = labels.count("")
    unknown_j = sum("" in row for row in headings)
    upper = min(len(labels), len(headings), any_match + unknown_i + unknown_j)
    passing = sum(1 for t in scored if t["confirmed"] == 1)
    eligible = sum(t["confirmed"] != "" for t in scored)
    summary = dict(group=tag, labels=len(a), entries=len(b), uncertain_label=unknown_i, uncertain_entry=unknown_j,
                   any_match=any_match, liberal_bound=upper, ordered=len(chain),
                   reversed=ordered(labels, headings[::-1]), draws=sum(counts.values()),
                   as_high=sum(v for k,v in counts.items() if k >= len(chain)),
                   histogram=" ".join(f"{k}={v}" for k,v in sorted(counts.items())),
                   forecasts=len(scored), exact=sum(t["exact"] for t in scored),
                   comparable=eligible, correct=passing)
    return summary, scored, all_links


def groups():
    for u,v in (("a","b"),("b","a")):
        x,y = florence("fi",u), florence("text",v)
        yield "Florence-" + u + v,x,y
        yield "Florence-" + u + v + "-after4",x[4:],y
    for ed in ("ZL3b-n","IT2a-n"):
        for split in (False,True):
            yield ed + ("-split" if split else "-join"), *manuscript(ed,split)


def run(out, controls=False):
    out.mkdir(parents=True, exist_ok=False)
    summaries, forecasts, links = [], [], []
    for tag,a,b in groups():
        if controls != tag.startswith("Florence"):
            continue
        s,p,r = evaluate(tag,a,b)
        summaries.append(s)
        forecasts.extend(p)
        links.extend(r)
        print(*[s[t] for t in ("group","labels","entries","ordered","reversed","any_match","liberal_bound",
                               "forecasts","exact","comparable","correct","as_high")])
    write(out / "summary.csv", summaries)
    if forecasts:
        write(out / "forecasts.csv", forecasts)
    if links:
        write(out / "matches.csv", links)


if __name__ == "__main__":
    run(Path(sys.argv[1]), "--control" in sys.argv)
