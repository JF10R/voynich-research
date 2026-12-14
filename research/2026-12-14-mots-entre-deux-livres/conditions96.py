"""Conditional test with repeated strings. No numerical approximation to the tails."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import permutations
from math import comb,factorial
from pathlib import Path
import os,re,sys,random,unicodedata
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"2026-12-14-place-du-mot"))
from cases91 import save,load,dump
from successor import raw_data,tokens
from labels import SIGN
HELD={"A1","C2","T4"}
ED=("ZL","IT")
ROOT=Path(os.environ.get('PLACE_91','.'))
VIA=(
    ("viandier-sion.htm",13,163,"b635546f78e6b496cb0cbea3c698e1310efa944dca1f478c7c5a50b9786c277f"),
    ("vi-vat.htm",33,223,"f48877606f5635ada019d9289c84472e15c2fac3743040da7bbad816eb9843f0"),
)


def mult(a,b):
    p=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            p[i+j]+=x*y
    return p


@lru_cache(None)
def counts(n,rectangles):
    # Factorial moments E C(X,k) from nonattacking rooks on same-colour rectangles.
    r=[1]
    for u,v in rectangles:
        r=mult(r,[comb(u,k)*comb(v,k)*factorial(k) for k in range(min(u,v)+1)])
    assert len(r)<=n+1
    p=[0]*len(r)
    for k,x in enumerate(r):
        for i in range(k+1):
            p[i]+=x*factorial(n-k)*comb(k,i)*(-1)**(k-i)
    assert min(p)>=0 and sum(p)==factorial(n)
    return p


def law(a,b):
    assert len(a)==len(b)
    u,v=Counter(a),Counter(b)
    return counts(len(a),tuple(sorted((u[k],v[k])for k in u.keys()&v.keys())))


def score(a,b):
    return sum(x==y for x,y in zip(a,b,strict=True))


def tail(p,obs):
    return Fraction(sum(p[obs:]),sum(p))


def check():
    for a,b in [('ab','ab'),('aaa','aab'),('aabc','abcd'),('abc','xxx'),('aaaaabc','caabbbx')]:
        f=Counter(score(a,t) for t in permutations(b))
        assert law(a,b)==[f[i]for i in range(max(f)+1)]
    p=mult(law('ab','ab'),law('ac','ab'))
    assert p==[1,1,1,1]
    assert tail(p,2)==Fraction(1,2)


def stats(groups):
    p=[1];obs=0;n=0;fixed=const=mov=0
    for a,b in groups:
        q=law(a,b)
        x=score(a,b)
        assert q[x]>0
        if sum(i>0 for i in q)==1:
            fixed+=len(a)
            const+=x
        if len(a)>1:
            mov+=len(a)
        n+=len(a)
        p=mult(p,q)
        obs+=x
    mu=Fraction(sum(i*v for i,v in enumerate(p)),sum(p))
    return dict(n=n,hits=obs,cells=len(groups),exchangeable_slots=mov,fixed_score_slots=fixed,
                fixed_hits=const,expected=float(mu),p=float(tail(p,obs)),exact=str(tail(p,obs)),
                pmf_counts=p)


def tabulate(seq,book,row,w,cuts,meta=None):
    for i,anchor in enumerate(w):
        if not anchor:
            continue
        valid=(i+1<len(w) and i+1 not in cuts)
        nxt=w[i+1] if valid else ""
        seq[anchor].append(dict(book=book,row=row,slot=i+1,first=int(i==0 or i in cuts),word=anchor,
                             following=nxt,end=int(i+2==len(w) or i+2 in cuts),
                             **(meta or dict(sheet=row,hand="-",kind="P0",line=row))))


def viandier(body=False):
    from lxml import html
    seq=defaultdict(list)
    size=[]
    for src,(file,u,v,sig) in enumerate(VIA):
        tree=html.fromstring((ROOT/file).read_bytes()).xpath('//*[@id="parent-fieldname-text"]')[0]
        signature="\n".join(" ".join(q.text_content().split()) for q in tree)
        assert sha256(signature.encode()).hexdigest()==sig
        words=paragraphs=0
        for i in range(u,v+1):
            q=tree[i]
            if q.tag!="p":
                continue
            if not src:
                if not re.match(r"^\s*\{\d+",q.text_content()) and i!=71:
                    continue
                if len(q) and q[0].tag=="i" and re.fullmatch(r"\s*\{\d+\}\s*",q.text or ""):
                    q[0].drop_tree()
            text=re.sub(r"\{[^}]*\}|<<[^>]+>>|\[[^\]]*\]"," ",q.text_content())
            if body:
                parts=re.split(r"[.:;!?]",text,maxsplit=1)
                if len(parts)<2:
                    continue
                text=parts[1]
            text=unicodedata.normalize("NFD",text.casefold().replace("œ","oe"))
            w=re.findall("[a-z]+","".join(x for x in text if not unicodedata.combining(x)))
            if not w:
                continue
            paragraphs+=1
            words+=len(w)
            tabulate(seq,"HS"[src],i,w,())
        size.append(dict(file=file,paragraphs=paragraphs,words=words,sha256_text=sig))
    return seq,size


def vm(ed,style):
    data,pages=raw_data()
    seq=defaultdict(list)
    for loc,r in data[ed].items():
        p=pages[r['page']]
        w,cuts=tokens(r['raw'],style)
        tabulate(seq,p['I'],loc,w,cuts,dict(sheet=p['Q']+p['B'],hand=p.get('H','?'),kind=r['kind'],line=r['line']))
    return seq


def bridges(seq,french=False):
    pairs={}
    unit=list if french else SIGN.findall
    for word,occs in sorted(seq.items()):
        if len(occs)!=2 or sorted(r['book'] for r in occs)!=['H','S']:
            continue
        h,s=sorted(occs,key=lambda r:r['book'])
        a,b=[unit(r['following'])[:3] for r in (h,s)]
        parts=(h['hand'],s['hand'],unit(word)[-1])
        pos=''.join(str(r[x]) for r in (h,s) for x in ('first','end'))
        why='keep'
        if not french and {h['sheet'],s['sheet']}&HELD:
            why='exploratory'
        elif not h['kind']==s['kind']=='P0':
            why='not prose'
        elif not (h['following'] and s['following']):
            why='no following'
        elif min(len(a),len(b))<3:
            why='short'
        pairs[word]=dict(word=word,H=h['row'],i=h['slot'],S=s['row'],j=s['slot'],
                     sheet_h=h['sheet'],sheet_s=s['sheet'],stratum="-".join(parts),edges=pos,
                     x="".join(a),y="".join(b),why=why)
    return pairs


def groups(rows,restrict=False):
    d=defaultdict(list)
    for r in rows:
        if r['why']=='keep':
            d[(r['stratum'],r['edges'] if restrict else "")].append(r)
    return [([r['x'] for r in l],[r['y'] for r in l]) for l in d.values()]


def simulate(g,seed=960231):
    # Conditional on the unordered margins, draw the null first. Planted cases replace
    # a random half of recipients by a 3-unit copy. Recondition on each new histogram.
    rng=random.Random(seed)
    trials=[]
    total=sum(len(a) for a,b in g)
    for rep in range(1000):
        nul=[];positive=[]
        ins=set(rng.sample(range(total),total//2))
        i=0
        for a,b in g:
            t=rng.sample(b,len(b))
            nul.append((a,t))
            positive.append((a,[x if i+j in ins else y for j,(x,y) in enumerate(zip(a,t))]))
            i+=len(a)
        q,r=stats(nul),stats(positive)
        trials.append(dict(replicate=rep+1,imposed=len(ins),hits_null=q['hits'],p_null=q['p'],
                       hits_copied=r['hits'],p_copied=r['p']))
    return trials,{k:sum(t["p_"+k]<=.01 for t in trials)for k in ('null','copied')}


def run(out):
    check()
    out.mkdir(parents=True,exist_ok=False)
    report={}
    for body in (False,True):
        seq,sz=viandier(body)
        table=bridges(seq,True)
        g=groups(table.values())
        key="body" if body else "base"
        # No edition, recipe, phrase, word or translation in the published control data.
        matches=[dict(sion=r['H'],left_slot=r['i'],vatican=r['S'],right_slot=r['j'],
                       hit=int(r["x"]==r["y"])) for r in table.values() if r['why']=='keep']
        save(out/(key+'.csv'),matches)
        report[key]=dict(size=sz,all=len(table),stats=stats(g))
    t=bridges(vm("ZL","strict"))
    g=groups(t.values())
    trials,cal=simulate(g)
    save(out/'simulated.csv',trials)
    report['simulated']=dict(counts=Counter(x['why']for x in t.values()),n=sum(len(a) for a,b in g),
                          cells=sorted([len(a)for a,b in g]),significant=cal,
                          passed=cal['null']<=20 and cal['copied']>=800 and report['base']['stats']['p']<=.01)
    dump(out/"summary.json",report)
    for k in ('base','body'):
        print(k,{x:y for x,y in report[k]['stats'].items() if x not in ('exact','pmf_counts')})
    print(report['simulated'])


if __name__=="__main__":
    run(Path(sys.argv[1]))
