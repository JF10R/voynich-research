"""Report the transfer test and the post-selection diagnostic separately."""
from conditions96 import *
from itertools import combinations
import json


def intersection(c,d):
    must=('H','S','i','j','x','y','why')
    return [r for w,r in c.items() if w in d and all(r[k]==d[w][k] for k in must)]


def distinct(hits):
    # Physical sheets H and S cannot coincide in this bipartite graph.
    adj=defaultdict(list)
    for x in hits:
        adj[x['sheet_h']].append(x['sheet_s'])
    assert not set(adj)&set(y for v in adj.values()for y in v)
    used={}
    def visit(x,seen):
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                if y not in used or visit(used[y],seen):
                    used[y]=x
                    return True
        return False
    return sum(visit(x,set()) for x in list(adj))


def study(rows):
    t=[r for r in rows if r['why']=='keep']
    hits=[r for r in t if r["x"]==r["y"]]
    possible=Counter(r['x'] for r in t)&Counter(r['y'] for r in t)
    g=groups(t)
    st=stats(g)
    assert st["hits"]==len(hits)
    return dict(**st,excluded=Counter(r['why']for r in rows if r['why']!='keep'),
                max_hits=len(st['pmf_counts'])-1,max_rearranged=sum(possible.values()),
                independent_sheets=distinct(hits),distinct_H=len({r["sheet_h"]for r in t}),
                distinct_S=len({r["sheet_s"]for r in t}),edge_check=stats(groups(t,True)))


def collisions(seq,by_page):
    units=[];lines=defaultdict(list);strata=defaultdict(list)
    for w,rr in sorted(seq.items()):
        if len(rr)!=2 or not all(r['kind']=='P0' for r in rr):
            continue
        if sum(r['book']=='S' for r in rr)!=1:
            continue
        other,r=sorted(rr,key=lambda x:x['book']=='S')
        key=(r['row'].split('.')[0] if by_page else r['hand'],SIGN.findall(w)[-1])
        mark=int(other['book']=='H')
        units.append(dict(word=w,S=r["row"],j=r['slot'],other=other['row'],i=other['slot'],mark=mark,key=key))
        lines[r['row']].append(len(units)-1)
        strata[key].append(len(units)-1)
    n=len(units)
    gr=[([*g],sum(units[i]['mark'] for i in g)) for g in strata.values()]
    pairs=[(i,j)for a in lines.values() for i,j in combinations(a,2)]
    observed=[r['mark']for r in units]
    pairs_obs=[(i,j)for i,j in pairs if observed[i] and observed[j]]
    t=Fraction(0)
    for i,j in pairs:
        a,b=[units[u]['key'] for u in (i,j)]
        k,l=[sum(observed[u] for u in strata[w])for w in (a,b)]
        t+=Fraction(k,len(strata[a]))*Fraction(l-int(a==b),len(strata[b])-int(a==b))
    rng=random.Random(960420)
    hist=Counter()
    for z in range(19999):
        y=[0]*n
        for g,k in gr:
            for i in (g if k==len(g) else rng.sample(g,k)):
                y[i]=1
        hist[sum(y[i]*y[j] for i,j in pairs)]+=1
    obs=len(pairs_obs)
    return dict(n=n,anchors=sum(observed),possible_pairs=len(pairs),observed=obs,
             expected=float(t),exact=str(t),simulated=dict(hist),
             at_least_one=sum(v for k,v in hist.items()if k>=1)/19999,
             p=(1+sum(v for k,v in hist.items()if k>=obs))/20000,
             measured=sum(k*v for k,v in hist.items())/19999),[
                 dict(S=units[i]['S'],first=units[i]['word'],from1=units[i]['other'],
                     second=units[j]['word'],from2=units[j]['other'])for i,j in pairs_obs]


def run(out,cal):
    assert json.loads((cal/"summary.json").read_text())['simulated']['passed']
    out.mkdir(parents=True,exist_ok=False)
    results={};other={};ledger=[];summary=[];double=[];locations=[]
    for style in ('strict','separate','join'):
        pair={}
        for ed in ED:
            seq=vm(ed,style)
            pair[ed]=bridges(seq)
            for anchor in ('chcthal','cphoal'):
                for r in seq[anchor]:
                    locations.append(dict(ed=ed,style=style,**r))
            if style=='strict':
                for mode in (False,True):
                    stats_d,m=collisions(seq,mode)
                    other[ed+('_page' if mode else '_hand')]=stats_d
                    if not mode:
                        double.extend(dict(ed=ed,**x)for x in m)
                    print(ed,mode,{k:v for k,v in stats_d.items()if k not in ('simulated','exact')},flush=True)
        for ed in (*ED,'both'):
            rows=list(pair[ed].values()) if ed in ED else intersection(*pair.values())
            ledger.extend(dict(style=style,ed=ed,**r,hit=int(r["x"]==r["y"]) if r["why"]=="keep" else '') for r in rows)
            a=results[ed+'_'+style]=study(rows)
            summary.append(dict(style=style,ed=ed,**{k:a[k]for k in ("n","hits","independent_sheets","expected","max_hits","max_rearranged","p")},edge_p=a['edge_check']['p']))
            print(summary[-1],flush=True)
    save(out/'anchors.csv',ledger)
    save(out/'summary.csv',summary)
    save(out/'examples.csv',locations)
    save(out/'double.csv',double)
    dump(out/'test.json',results)
    dump(out/'collisions.json',other)


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
