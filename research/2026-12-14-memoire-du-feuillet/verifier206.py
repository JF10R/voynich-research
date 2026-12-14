"""Validation autonome du certificat 206. Python standard, aucune écriture au dépôt."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
import csv, re, json, sys

if not __debug__:
    raise RuntimeError("Relancer sans -O")
root = Path(sys.argv[1])
memoir = root / "research/2026-12-14-memoire-du-feuillet"
results = memoir / "resultats"
cfg = root / "research/2026-12-19-fabrication"
sizes = {g:json.loads((cfg/f"REGLAGES{v}.json").read_text())["reserve"] for g,v in (("A","6_A"),("B","4b"))}
pagecounts = defaultdict(Counter)
vocab, base = set(), set()
editions = {}
for src,f in [("ZL","ZL3b-n.txt"),("IT","IT2a-n.txt")]:
    counts = defaultdict(Counter)
    rows = {}
    for line_number, whole in enumerate((root/"voynich_20261028/data"/f).read_text(encoding="latin-1").splitlines(),1):
        if not whole.startswith("<f"):
            continue
        tag, _, content = whole.partition(">")
        if "." not in tag:
            page = tag[1:]
            match = re.search(r"\$L=(\w)", content)
            group = match[1] if match else None
            continue
        loc, _, kind = tag[1:].partition(",")
        if not kind[1:].startswith("P") or group not in sizes:
            continue
        assert loc.startswith(page+".") and loc not in rows
        text = re.sub("<![^>]*>", "", content)
        text = re.sub("<[^>]*>", ".", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"@\d+;?", "?", re.sub("[{}]", "", text))
        words = tuple(w for w in re.split(r"[.,\s]+", re.sub("[!%]", "", text)) if re.fullmatch("[a-z]+", w))
        counts[group].update(words)
        pagecounts[page].update(words)
        vocab.update(words)
        strict = re.sub(r"<[%$]>|<@[^>]*>", "", content.strip())
        strict = re.sub("[{}!]", "", strict)
        cleaned = "<!" not in content and tuple(re.split(r"<[~-]>|\.", strict)) == words
        rows[loc] = (page,group,whole,words,line_number,cleaned)
    editions[src] = rows
    for g,x in counts.items():
        level = sorted(x.values())[-sizes[g]]
        base.update(w for w,count in x.items() if count>=level)
pool = vocab-base

# Les contextes sont reconstruits à rebours. Toutes les analyses des deux
# dernières unités sont admises, sans vérifier les raccords plus anciens.
compound = set("cth ckh cph cfh ch sh iii ii eee ee".split())
def units(w):
    while w:
        segment = next((w[:k] for k in (3,2) if w[:k] in compound),w[0])
        yield segment
        w=w[len(segment):]
prior = defaultdict(set)
emissions = defaultdict(set)
for w in vocab:
    for i in range(1,len(w)+1):
        prior[w[:i]].add(w)
    a=b=None
    for c in units(w):
        for k in range(1,len(c)+1):
            emissions[a,b,c[:k]].add(w)
        a,b=b,c

def analyses(s):
    if not s:
        yield None, ""
    else:
        yield s[-1], s[:-1]
        for k in (2,3):
            if len(s)>=k and s[-k:] in compound:
                yield s[-k:], s[:-k]

@lru_cache(None)
def providers(p):
    words = prior[p].copy()
    for k in range(1,min(3,len(p))+1):
        for b, left in analyses(p[:-k]):
            for a, _ in analyses(left):
                words.update(emissions.get((a,b,p[-k:]),()))
    return frozenset(words)

ends = set("aiin ain ar or al ol am dy s y".split())
def options(w,after):
    # Remonter chaque branche de l'accord, réassembler le fragment éventuel.
    for tail in (("",after) if after in ends else ("",)):
        joined = w+tail
        yield joined
        yield "d"+joined
        if joined[:2]=="qo": yield joined[1:]
        if joined[0]=="o": yield "q"+joined

def rows_for(filename):
    with (results/filename).open(encoding="utf-8",newline="") as stream:
        return list(csv.DictReader(stream))

proof = rows_for("07-exact/certificate.csv")
solution = {r["supply"] for r in proof}
assert len(solution)==len(proof) and solution<=pool
sites, blocked = {}, {}
for loc, (page,group,whole,words,n,clean) in editions["ZL"].items():
    it=editions["IT"].get(loc)
    if not clean or not it or not it[-1] or it[2]!=whole:
        continue
    assert it[:4] == (page,group,whole,words)
    for k,w in enumerate(words[1:-1],1):
        if len(w)<4: continue
        ident = f"{loc}.w{k+1}"
        sites[ident] = (page,group,w,n,it[4],words[k-1],words[k+1])
        if w in ends: continue
        others=pagecounts[page].copy()
        others[w]-=2
        assert others[w]>=0
        possible = {}
        for antecedent in options(w,words[k+1]):
            unmet = {}
            for l in range(1,len(antecedent)+1):
                p=antecedent[:l]
                if not providers(p).isdisjoint(base): continue
                if any(frequency>0 and x.startswith(p) for x,frequency in others.items()): continue
                unmet[p]=providers(p)
            possible[antecedent]=unmet
        # Contrôle de la faisabilité de tous les préfixes d'au moins une branche.
        assert any(all(set(d)&solution for d in requirements.values()) for requirements in possible.values()),ident
        if all(possible.values()):
            blocked[ident]=possible

# Toutes les ressources de chaque préfixe sélectionné sont recalculées.
covered=set()
for i,r in enumerate(proof,1):
    assert int(r["number"])==i
    key=r["id"]
    assert sites[key]==(r["page"],r["group"],r["word"],int(r["ZL"]),int(r["IT"]),r["previous"],r["following"])
    terms=[a.split("=") for a in r["branch"].split()]
    assert Counter(a for a,p in terms)==Counter(list(blocked[key]))
    choices=set().union(*(blocked[key][a][p] for a,p in terms))
    assert choices==set(r["donors"].split()) and len(choices)==int(r["alternatives"])
    assert choices.isdisjoint(covered) and choices&solution=={r["supply"]}
    covered.update(choices)

# Relire les tables complémentaires seulement après les deux preuves.
allclauses=set()
unmet_table={}
for ident,branches in blocked.items():
    for pick in product(*(d.values() for d in branches.values())):
        allclauses.add(frozenset.union(*pick))
    for a,requirements in branches.items():
        for p,donors in requirements.items():
            unmet_table[ident,a,p]=donors
saved = rows_for("06-cout/constraints.csv")
assert len(saved)==len(unmet_table) and all(unmet_table[r["id"],r["precursor"],r["prefix"]]==set(r["donors"].split()) for r in saved)
witness = rows_for("07-exact/unlocked.csv")
assert {r["id"] for r in witness}==set(blocked) and len(witness)==len(blocked)
for r in witness:
    used = set(r["used"].split())
    assert used<=solution and all(used&d for d in blocked[r["id"]][r["precursor"]].values())
    assert (sites[r["id"]][2] in solution) == bool(int(r["added_word"]))
print({"base":len(base),"pool":len(pool),"sites":len(sites),"blocked":len(blocked),"constraints":len(unmet_table),
       "branches":sum(map(len,blocked.values())),"clauses":len(allclauses),
       "irreducibles":sum(not any(t<s for t in allclauses) for s in allclauses),
       "forced":sum(len(s)==1 for s in allclauses),"lower":len(proof),"upper":len(solution),
       "disjoint_total":len(covered),"lower_sites":len({r["id"] for r in proof}),
       "lower_pages":len({r["page"] for r in proof})})
