"""Lower certificate by disjoint donor sets. Complementary upper witness for prefix conditions."""
from possible95 import *
from verification95 import learn,read,ED,checker,add
from itertools import chain
from operator import itemgetter
import random


def allowed(w,after):
    if w in CUT:
        return [""]
    return list(inverse(w,"o",after,True))


def context(p):
    return ("^^"+p)[-9:]


def features(w):
    return {"P"+p for p in prefixes(w)[1:]}|{"T"+x for x in learn([w])[0]}


def demand(p):
    return ["P"+p]+["T"+context(p)[-j:] for j in range(3,len(context(p))+1)]


def bank(stockset,extra):
    fixed=set().union(*(features(w) for w in sorted(stockset)))
    choices=defaultdict(set)
    for w in sorted(extra):
        for k in features(w)-fixed:
            choices[k].add(w)
    return fixed,choices


def formulas(pairs,fixed,donors,prior):
    trace={}
    for alt in pairs:
        needs={}
        for p in prefixes(alt)[1:]:
            if p in prior:
                continue
            any_of=demand(p)
            if not fixed.isdisjoint(any_of):
                continue
            needs[p]=frozenset().union(*(donors.get(f,()) for f in any_of))
        if not needs:
            return {}
        trace[alt]=needs
    return trace


def union_rule(row):
    # Select one blocker per possible precursor. The union is a necessary condition.
    choice={a:min(c,key=lambda k:(len(c[k]),k)) for a,c in row.items()}
    candidates=frozenset().union(*(row[k][v] for k,v in choice.items()))
    return choice,candidates


def meets(row,chosen):
    return any(all(not opt.isdisjoint(chosen) for opt in d.values()) for d in row.values())


def disjoint(demand_by_id):
    have=set()
    proof=[]
    for i,s in sorted(demand_by_id.items(),key=lambda x:(len(x[1]),x[0])):
        if s and s.isdisjoint(have):
            have.update(s)
            proof.append(i)
    return proof


def upper(rows,words):
    # Start with one direct witness per site, replace or remove redundant additions.
    selected=set(words.values())
    assert all(meets(row,selected) for row in rows.values())
    unpicked=set(rows)
    cover=defaultdict(set)
    needs=defaultdict(set)
    for i,row in rows.items():
        for opt in row.values():
            for s in opt.values():
                for word in s:
                    needs[word].add(i)
        for w in set().union(*(s for d in row.values() for s in d.values())):
            if meets(row,{w}):
                cover[w].add(i)
    proposal=set()
    while unpicked:
        best=min(cover,key=lambda w:(-len(cover[w]&unpicked),w))
        assert cover[best]&unpicked
        unpicked-=cover[best]
        proposal.add(best)
    for w in sorted(proposal):
        if all(meets(rows[i],proposal-{w}) for i in needs[w]):
            proposal.remove(w)
    assert all(meets(row,proposal) for row in rows.values())
    return proposal


def unit():
    f,c=bank({"qoa","cphoa","dai"},{"qoal","cphoal","dail"})
    cases={"a":formulas(["qoal"],f,c,set()),"b":formulas(["cphoal"],f,c,set()),
           "c":formulas(["dail"],f,c,set())}
    assert all(cases.values())
    req={k:union_rule(v)[1] for k,v in cases.items()}
    assert req["a"]==req["b"]=={"qoal","cphoal"} and req["c"]=={"dail"}
    assert len(disjoint(req))==2
    assert len(upper(cases,dict(a="qoal",b="cphoal",c="dail")))==2
    row=formulas(["dail"],*bank({"dai"},set()),set())
    assert not union_rule(row)[1] and not meets(row,set())
    none=formulas(["qot","ot"],*bank({"ot"},set()),set())
    assert none=={}


def controls(dest):
    unit()
    dest.mkdir(parents=True,exist_ok=False)
    vocab=sorted(set(stock("A")+stock("B")))
    distract=sorted({w for g in "AB" for q in design(g,"IT") for line in q["data"] for w in line}-set(vocab))
    rng=random.Random(9511902)
    table=[]
    for n in [5,15,50]:
        for j in range(30):
            hidden=set(rng.sample(vocab,n))
            pool=set(vocab)-hidden
            extra=hidden|set(rng.sample(distract,500))
            f,c=bank(pool,extra)
            rows={w:formulas([w],f,c,set()) for w in sorted(hidden)}
            blocked={w:r for w,r in rows.items() if r}
            assert all(meets(row,hidden) for row in blocked.values())
            low=len(disjoint({k:union_rule(row)[1] for k,row in blocked.items()}))
            assert low<=len(hidden)
            high=len(upper(blocked,{k:k for k in blocked})) if blocked else 0
            assert low<=high<=len(hidden)
            table.append(dict(n=n,trial=j+1,blocked=len(blocked),lower=low,upper=high,
                         restored=len(hidden),distractors=500))
    save(dest/"held.csv",table)
    print("checked",len(table),"trials",sum(w["blocked"] for w in table),"blocked")


def common():
    data={ed:read(ROOT/"voynich_20261028/data"/name,digest) for ed,(name,digest) in ED.items()}
    base=set()
    vocab=set()
    pages=defaultdict(Counter)
    for v,r in data.items():
        c={g:Counter() for g in SPECS}
        for page,g,n,raw,line,s in r.values():
            c[g].update(line)
            for word in line:
                add(pages[page],word,1)
                vocab.add(word)
        for g in SPECS:
            lim=c[g].most_common(len(stock(g)))[-1][-1]
            base.update(w for w,n in c[g].items() if n>=lim)
    assert len(base)==1308
    f,c=bank(base,vocab-base)
    known=checker(base)[0]
    rows={}
    info={}
    total=0
    for loc,(pg,g,n,raw,line,s) in data["ZL"].items():
        y=data["IT"].get(loc)
        if not s or not y or y[3]!=raw or y[-1]!=s:
            continue
        assert y[4]==line
        r=pages[pg]
        for j,w in enumerate(line[1:-1],1):
            if len(w)<4:
                continue
            total+=1
            add(r,w,-2)
            prior={k for k,v in r.items() if v}
            options=allowed(w,line[j+1])
            row=formulas(options,f,c,prior)
            exact=known(r,line[j-1],w,line[j+1],True)
            assert bool(row)==bool(exact)
            if row:
                k=loc+".w"+str(j+1)
                assert all(w in vocab for w in (w,))
                assert meets(row,{w})
                rows[k]=row
                info[k]=dict(id=k,group=g,page=pg,word=w,previous=line[j-1],following=line[j+1],
                             ZL=n,IT=y[2])
            add(r,w,2)
    assert total==5005 and len(rows)==353
    return base,vocab,rows,info


def observe(dest):
    base,vocab,rows,info=common()
    rules={k:union_rule(row) for k,row in rows.items()}
    needs={k:v for k,(alt,v) in rules.items()}
    low=disjoint(needs)
    high=upper(rows,{k:x["word"] for k,x in info.items()})
    assert len(low)<=len(high)
    out=[]
    full=[]
    for k,row in rows.items():
        req,opts=rules[k]
        out.append(dict(**info[k],obstruction=" ".join(w+"="+p for w,p in req.items()),
                donors=" ".join(sorted(opts)),n=len(opts),disjoint=int(k in low),
                used=" ".join(sorted(high&opts))))
        for alt,clauses in row.items():
            for p,d in clauses.items():
                full.append(dict(id=k,precursor=alt,prefix=p,donors=" ".join(sorted(d))))
    dest.mkdir(exist_ok=False,parents=True)
    save(dest/"constraints.csv",full)
    save(dest/"lower.csv",out)
    save(dest/"stock.csv",[dict(word=w,initial=int(w in base),added=int(w in high)) for w in sorted(vocab)])
    dump(dest/"summary.json",dict(base=len(base),pool=len(vocab-base),total=5005,blocked=len(rows),
         required=len(low),upper=len(high),obligatory=len(set(next(iter(x)) for x in needs.values() if len(x)==1)),
         single_sites=sum(len(x)==1 for x in needs.values()),claimed_exact=len(low)==len(high)))
    print((dest/"summary.json").read_text())


if __name__=="__main__":
    {"controls":controls,"observe":observe}[sys.argv[1]](Path(sys.argv[2]))
