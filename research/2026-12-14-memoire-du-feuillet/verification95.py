"""Vérification indépendante du support de fabriquer4, en Python standard.

Usage : python3 -B verification.py chemin/du/depot [--compare]
Le calcul de base lit les deux transcriptions publiques et les deux tailles de
réserves. --compare contrôle ensuite l'égalité observée et les repères des CSV de 95.
Aucun module du dépôt n'est importé. Seules des statistiques sont imprimées.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import argparse
import csv
import json
import re

ED = {
    "ZL": ("ZL3b-n.txt", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"),
    "IT": ("IT2a-n.txt", "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5"),
}
CFG = {"A": "6_A", "B": "4b"}
CUT = set("aiin ain ar or al ol am dy s y".split())
EXAMPLES = {"shes", "qoal", "cphoal"}
SIGN = re.compile(r"c[tkpf]h|[cs]h|i{2,3}|e{2,3}|[a-z]")


def read(path, digest):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == digest
    rows = {}
    for n, whole in enumerate(data.decode("latin-1").splitlines(), 1):
        page = re.fullmatch(r"<(f\w+)>\s+<!(.+)>", whole)
        if page:
            name = page[1]
            group = dict(re.findall(r"\$(\w)=(\w+)", page[2])).get("L")
            continue
        row = re.fullmatch(r"<(f\w+\.\d+\w*),.P[^>]*>\s*(.*)", whole)
        if not row or group not in CFG:
            continue
        loc, raw = row[1], row[2].strip()
        assert name == loc.split(".")[0] and loc not in rows
        txt = re.sub(r"<![^>]*>", "", raw)
        txt = re.sub(r"<[^>]*>", " ", txt)
        txt = re.sub(r"\[([^:\]]*):[^\]]*\]", lambda m: m[1], txt)
        txt = re.sub(r"@\d+;?", "?", txt.translate(str.maketrans("", "", "{}")))
        words = tuple(w for w in re.split(r"[\s,.]+", txt.translate(str.maketrans("", "", "!%")))
                      if re.fullmatch("[a-z]+", w))
        if not words:
            continue
        # Conserver les positions des interruptions, indépendamment de leur nature.
        normalized = re.sub(r"<@[^>]*>|<%>|<\$>", "", raw)
        normalized = normalized.translate(str.maketrans("", "", "{}!"))
        normalized = re.sub(r"<[-~]>", "|", normalized)
        strict = normalized if "<!" not in raw and tuple(re.split(r"[.|]", normalized)) == words else None
        rows[loc] = (name, group, n, whole, words, strict)
    return rows


def learn(words):
    # Pour toute transition ab -> c, un préfixe en cours d'écriture peut
    # maintenant finir par ab suivi d'un fragment initial non vide de c.
    # Les deux ^ ancrent correctement les états de début. L'arrêt est libre.
    ends = set()
    next_sign = defaultdict(set)
    for w in words:
        signs = SIGN.findall(w)
        assert "".join(signs) == w
        s = ["^", "^"] + signs
        for a, b, c in zip(s, s[1:], s[2:]):
            next_sign[a, b].add(c)
            for j in range(1, len(c)+1):
                ends.add(a+b+c[:j])
    return ends, next_sign


def checker(stock):
    endings, following = learn(stock)
    depth = max(map(len, endings))
    inherited = {w[:j] for w in stock for j in range(1, len(w)+1)}

    @lru_cache(None)
    def needs(word):
        # Tout préfixe non hérité a dû apparaître pour la première fois dans
        # une transition. Les contextes successifs peuvent être incompatibles.
        # Ce relâchement favorise le programme même avec un nombre arbitraire
        # de retouches. Un blocage porte sur le préfixe entier à cette étape.
        missing = []
        for i in range(1, len(word)+1):
            p = word[:i]
            tail = "^^" + p
            if p not in inherited and not any(tail[-k:] in endings for k in range(3, min(len(tail), depth)+1)):
                missing.append(p)
        return tuple(missing)

    def certificate(context, previous, w, after, free):
        if w in CUT:
            return {}
        # Accord appliqué une fois, avant la coupe. Si l'on doit aussi
        # tester le premier morceau, le rétablir avant d'inverser l'accord.
        whole = [w]
        if len(w) >= 2 and after in CUT and len(w+after) >= 4:
            whole.append(w+after)
        precursors = set(whole)
        for v in whole:
            if v[:2] == "qo" and (free or previous[-1] == "y"):
                precursors.add(v[1:])
            if v[:1] == "o" and (free or previous[-1] in "rlns"):
                precursors.add("q"+v)
            if len(v) > 1 and (free or previous[-1] in "rl"):
                precursors.add("d"+v)
        proof = {}
        for v in sorted(precursors):
            missing = next((p for p in needs(v) if context[p] == 0), None)
            if missing is None:
                return {}
            proof[v] = missing
        return proof
    return certificate, following


def add(prefixes, w, n):
    for k in range(1, len(w)+1):
        prefixes[w[:k]] += n


def run(root, compare):
    source = root / "research/2026-12-19-fabrication"
    data = {ed: read(root/"voynich_20261028/data"/fn, sha) for ed, (fn, sha) in ED.items()}
    reserves, tied, meta = {}, {}, {}
    pages = defaultdict(Counter)
    for ed, rows in data.items():
        frequencies = defaultdict(Counter)
        for name, group, n, line, words, strict in rows.values():
            frequencies[group].update(words)
            for w in words:
                add(pages[name], w, 1)
        for g, cfg in CFG.items():
            nr = json.loads((source / ("REGLAGES"+cfg+".json")).read_text())["reserve"]
            f = frequencies[g]
            selected = f.most_common(nr)
            limit = selected[-1][1]
            reserves[g, ed] = set(dict(selected))
            tied[g, ed] = {w for w, n in f.items() if n >= limit}
            meta[g+ed] = dict(reserve=nr, minimum=limit, avec_ex_aequo=len(tied[g, ed]))
    pools = {g: set.union(*(reserves[g, ed] for ed in ED)) for g in CFG}
    pools["all"] = set.union(*reserves.values())
    pools["ties"] = set.union(*tied.values())
    check = {k: checker(v) for k, v in pools.items()}
    standard = {g: checker(reserves[g, "ZL"])[0] for g in CFG}
    pop, strict_pop, examples = {}, {}, []
    for ed, rows in data.items():
        history = defaultdict(Counter)
        for loc, (pg, g, n, line, words, strict) in rows.items():
            for i, w in enumerate(words):
                if 0 < i < len(words)-1:
                    triple = (words[i-1], w, words[i+1])
                    main = bool(standard[g](history[pg], *triple, False))
                    free = bool(standard[g](history[pg], *triple, True))
                    assert not free or main
                    pop[ed, loc, i+1] = (g, pg, n, triple, bool(strict), main, free)
                add(history[pg], w, 1)
    for loc, (pg, g, nz, line, words, strict) in data["ZL"].items():
        it = data["IT"].get(loc)
        if not strict or not it or strict != it[-1]:
            continue
        assert it[:2] == (pg, g) and it[4] == words
        for i in range(1, len(words)-1):
            w = words[i]
            if len(w) < 4:
                continue
            current = pages[pg]
            add(current, w, -2)
            assert current[w] >= 0
            triple = (words[i-1], w, words[i+1])
            both, all4, ties = [check[k][0](current, *triple, True) for k in (g, "all", "ties")]
            assert bool(ties) <= bool(all4) <= bool(both)
            strict_pop[loc, i+1] = (g, line == it[3], bool(both), bool(all4), bool(ties))
            if w in EXAMPLES:
                assert ties and line == it[3] and ties == all4 == both
                for v in ties:
                    # Le préfixe contenant le triplet interne absent suffit
                    # même si un blocage survient avant lui.
                    p = v[:v.index(w)+len(w)] if w in v else v
                    assert not current[p] and not any(x.startswith(p) for x in pools["ties"])
                examples.append(dict(g=g, locus=loc, position=i+1, ZL=nz, IT=it[2], mot=w,
                                     antecedent_et_premier_blocage=ties))
            add(current, w, 2)
    if compare:
        folder = root / "research/2026-12-14-memoire-du-feuillet/resultats/04-possibles"
        with (folder/"population.csv").open(encoding="utf8", newline="") as handle:
            seen = set()
            for r in csv.DictReader(handle):
                key = (r["edition"], r["loc"], int(r["index"]))
                assert key not in seen
                seen.add(key)
                g, pg, n, triple, clean, main, free = pop[key]
                assert (g, pg, n, clean) == (r["group"], r["page"], int(r["line"]), int(r["clean"]))
                assert triple == (r["previous"], r["word"], r["following"])
                assert main == (r["pass_main"] == "0"), key
                assert free == (r["pass_free"] == "0"), key
            assert seen == set(pop)
        with (folder/"strict.csv").open(encoding="utf8", newline="") as handle:
            seen = set()
            for r in csv.DictReader(handle):
                key = (r["loc"], int(r["index"]))
                assert key not in seen
                seen.add(key)
                g, same, both, all4, ties = strict_pop[key]
                assert g == r["group"]
                assert both == (r["both"] == "0"), key
                assert all4 == (r["all"] == "0"), key
            assert seen == set(strict_pop)
    result = dict(reserves=meta, unions={k: len(v) for k, v in pools.items()}, precedents={},
                  communs={}, exemples=examples, transitions={}, compare=compare)
    for g in CFG:
        for ed in ED:
            z = [v for (version, _, _), v in pop.items() if v[0] == g and version == ed]
            result["precedents"][g+ed] = dict(n=len(z), normal=sum(v[5] for v in z),
                                             libre=sum(v[6] for v in z))
        for raw in (False, True):
            z = [v for v in strict_pop.values() if v[0] == g and (v[1] or not raw)]
            result["communs"][g+("_brut" if raw else "_normalise")] = dict(
                n=len(z), deux=sum(v[2] for v in z), quatre=sum(v[3] for v in z),
                quatre_ex_aequo=sum(v[4] for v in z))
    for k in ("all", "ties"):
        result["transitions"][k] = {a+" "+b: sorted(check[k][1][a, b]) for a,b in
                                    (("sh", "e"), ("h", "e"), ("o", "a"))}
    return result


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Les assertions sont nécessaires. Relancer sans -O.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("depot", type=Path)
    parser.add_argument("--compare", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.depot, args.compare), ensure_ascii=False, indent=2))
