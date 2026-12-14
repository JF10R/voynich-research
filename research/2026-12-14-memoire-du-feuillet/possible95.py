"""Over-approximate printed output before testing necessity. Never assign a meaning."""
from memory95 import *
from random import Random
from itertools import product
from collections import namedtuple
from cases91 import register

CUT=set(F.F1.COUPES)
UNITS=tuple(F.SIGNES.pattern.split("|")[:-1])+tuple("abcdefghijklmnopqrstuvwxyz")
assert set(UNITS)==set(["cth","ckh","cph","cfh","ch","sh","iii","ii","eee","ee"]+list("abcdefghijklmnopqrstuvwxyz"))
assert CUT==set("aiin ain ar or al ol am dy s y".split())
assert F.F3.SIGNES.pattern==F.SIGNES.pattern


def prefixes(w):
    return [w[:i] for i in range(len(w)+1)]


@lru_cache(None)
def endings(prefix):
    # Every individual letter is also an atomic unit in the permissive language.
    if not prefix:
        return (("^","^"),)
    last=[v for v in UNITS if prefix.endswith(v)]
    pairs=[]
    for b in last:
        p=prefix[:-len(b)]
        if not p:
            pairs.append(("^",b))
        else:
            pairs.extend((a,b) for a in UNITS if p.endswith(a))
    return tuple(pairs)


class Permissive:
    def __init__(self,words):
        self.words=tuple(dict.fromkeys(words))
        self.known={p for w in self.words for p in prefixes(w)}
        self.signs=set(s for w in self.words for s in F.SIGNES.findall(w))
        self.steps={k:tuple(sorted(u for u in v if u!="$")) for k,v in
                    F.F3.apprendre([(w,1) for w in self.words]).items()}
        self.letters=set("".join(self.words))

    @lru_cache(None)
    def need(self,target):
        """Minimum length of a character prefix that must be present in some source."""
        for i in range(len(target)):
            left=target[:i]
            for a,b in endings(left):
                if self.can(target,i,a,b,True):
                    return left
        return target

    @lru_cache(None)
    def can(self,target,i,a,b,again):
        if i==len(target):
            return True
        for token in self.steps.get((a,b),()):
            if target.startswith(token,i):
                if self.can(target,i+len(token),b,token,again):
                    return True
            elif token.startswith(target[i:]):
                return True
            if again:
                # Retain any nonempty beginning, even part of a compound token.
                for j in range(i+1,min(i+len(token),len(target))+1):
                    if target[i:j]!=token[:j-i]:
                        break
                    if any(self.can(target,j,c,d,False) for c,d in endings(target[:j])):
                        return True
        return False

    def accepts(self,target,source):
        return self.need(target) in source

    def reasons(self,w,previous,following,free=False):
        return [(v,self.need(v)) for v in inverse(w,previous,following,free)]


@lru_cache(800000)
def inverse(w,previous,following,free=False):
    # Interior group. Either the second half of an allowed cut, the first or unsplit.
    if w in CUT:
        return ("",)
    variants={w}
    if following in CUT and len(w)>=2 and len(w+following)>=4:
        variants.add(w+following)
    out=variants.copy()
    for v in variants:
        if v.startswith("qo") and (free or previous.endswith("y")):
            out.add(v[1:])
        if v.startswith("o") and (free or previous[-1] in "rlns"):
            out.add("q"+v)
        if len(v)>1 and (free or previous[-1] in "rl"):
            out.add("d"+v)
    return tuple(sorted(out))


def setup(group):
    spec=json.loads((SCRIPTS/("REGLAGES"+SPECS[group]+".json")).read_text())
    mep,res,V,marks=F.section(group,spec["reserve"])
    F.F3.CHAINE.clear()
    F.F3.CHAINE.update(F.F3.apprendre(res))
    return spec,mep,res,marks


@lru_cache(None)
def stock(group,edition="ZL"):
    spec,_,res,_=setup(group)
    c=Counter(w for m in design(group,edition) for line in m["data"] for w in line)
    v=c.most_common(spec["reserve"])
    if edition=="ZL":
        assert v==res
    return tuple(w for w,n in v)


def events(page,reader):
    cache=reader.known.copy()
    for i,line in enumerate(page):
        for j,w in enumerate(line):
            if 0<j<len(line)-1:
                a,b=line[j-1],line[j+1]
                options=reader.reasons(w,a,b)
                yield (i,j,w,a,b,cache,options,any(p in cache for v,p in options))
            cache.update(prefixes(w))


def unit():
    q=Permissive(["cha","aac","toy","oe","am"])
    for w in q.words:
        assert q.accepts(w,q.known)
    assert not q.accepts("ababab",q.known)
    assert q.accepts("chat",{"","c","ch","cha","chat"})
    assert q.accepts("aaa",q.known) is False
    # 'c' is the first character of ch. It can be retained before an early stop.
    assert q.need("c")=="" and ("^","c") in endings("c")
    # 'ch' can function as a unit or as two separate signs at a restart.
    assert set(endings("ch"))=={("^","ch"),("c","h")}
    assert "ol" in inverse("qol","dy","ar")
    assert "qot" in inverse("ot","ar","al")
    assert "daiin" in inverse("aiin","ar","dy") or "aiin" in CUT
    assert "dach" in inverse("ach","ol","po")
    assert "achdy" in inverse("ach","ol","dy")
    assert inverse("dy","p","t")==("",)
    assert not q.accepts("ott",q.known)
    # A two-step example from a canonical c + h context, after reanalysis.
    d=Permissive(["cha","ci","iie","iia"])
    assert d.accepts("ci",d.known) and d.accepts("c",d.known)
    assert not d.accepts("chchch",d.known)
    return True


def calibrate(dest,count=30):
    unit()
    dest.mkdir(exist_ok=False,parents=True)
    report=[]
    for group in "AB":
        reader=Permissive(stock(group))
        spec,layout,res,marks=setup(group)
        pfx=set(reader.letters)
        assert len(pfx)>10
        banned=sorted(c*12 for c in pfx if reader.need(c*12) not in reader.known)
        assert banned
        prog=Counter()
        for n in range(count):
            seed=955000+n+(500 if group=="B" else 0)
            rng=Random(seed+4400)
            pg=F.fabriquer(layout,res,spec,marks,seed)
            c=Counter()
            for page in pg:
                opportunities=0
                for i,j,w,a,b,cache,options,ok in events(page,reader):
                    assert ok,(group,seed,i,j,w,a,b,options)
                    c["interior"]+=1
                    if len(w)>=4 and opportunities<30:
                        fake=rng.choice(banned)
                        letters=list(w[1:-1])
                        rng.shuffle(letters)
                        permuted=w[0]+"".join(letters)+w[-1]
                        novel="".join(rng.choices(sorted(reader.letters),k=len(w)))
                        for kind,word in (("run",fake),("permute",permuted),("random",novel)):
                            if word==w:
                                continue
                            c[kind]+=1
                            c[kind+"_fail"]+=int(not any(p in cache for _,p in reader.reasons(word,a,b)))
                        opportunities+=1
            assert c["interior"]==sum(max(0,k-2) for q in layout for k,_ in q)
            prog.update(c)
            report.append(dict(group=group,seed=seed,**{k:c[k] for k in
                ("interior","run","run_fail","random","random_fail","permute","permute_fail")}))
        print(group,dict(prog),flush=True)
    save(dest/"runs.csv",report)


if __name__=="__main__":
    calibrate(Path(sys.argv[1]))
