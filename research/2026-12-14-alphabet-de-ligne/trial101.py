"""Matched exposures, anonymous alphabets and new recovery trials."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import pairwise,permutations
from hashlib import sha256
from functools import lru_cache
import json,sys,subprocess,random,os,csv,statistics
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"2026-12-13-retour-au-repere"))
from common import source
from channels import results,save,rows,printable,to_units,read_pin,ROOT
sys.path.insert(0,str(HERE.parent/"2026-12-14-deux-bits"))
from bits97 import ref

def corpus(tr):
    return source(tr)

@lru_cache(maxsize=4)
def inputs(tr):
    return tuple(tuple(l for l in part if l.role=="L" and l.page!="f49v" and len(l.words)>=4)
                 for part in corpus(tr))

def pairs(tr="IT",hand="1",marks="dy",mode="units"):
    def text(l):
        if mode=="units":
            return "".join(l.words[2:])
        return "".join(printable(w,tr) for w in l.words[2:])
    out=[]
    for i,part in enumerate(inputs(tr)):
        sides=defaultdict(lambda:[[],[]])
        for l in part:
            on=l.first[0]
            if l.hand==hand and on in marks:
                sides[l.page][marks.index(on)].append(l)
        matched=[]
        for k in sorted(sides):
            for u,v in zip(*(sorted(t,key=lambda l:(-len(text(l)),l.loc)) for t in sides[k])):
                assert (u.sheet,u.group,u.hand)==(v.sheet,v.group,v.hand)
                a,b=text(u),text(v)
                n=min(len(a),len(b))
                assert n>=2
                matched.append(dict(part=i,hand=hand,sheet=u.sheet,page=k,group=u.group,
                    loc_a=u.loc,loc_b=v.loc,left=a[:n],right=b[:n],n=n))
        out.append(matched)
    assert not set(r["sheet"] for r in out[0])&set(r["sheet"] for r in out[1])
    return out

def tally(strings,alphabet):
    n=len(alphabet)
    d={x:i for i,x in enumerate(alphabet)}
    data=[[0]*n for _ in range(n)]
    for t in strings:
        for x,y in pairwise(t):
            data[d[x]][d[y]]+=1
    return data

def score(a,b,p):
    return sum(x*b[p[i]][p[j]] for i,row in enumerate(a) for j,x in enumerate(row) if x)

class Engine:
    def __init__(self,binary):
        self.proc=subprocess.Popen([str(Path(binary).resolve())],stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE,text=True,bufsize=1)
    def __enter__(self):
        return self
    def __exit__(self,*args):
        self.proc.stdin.close()
        self.proc.stdout.close()
        assert self.proc.wait(timeout=15)==0
    def compute(self,a,b,mode=1,seed=10111):
        n=len(a)
        assert n==len(b) and all(len(x)==n for x in a+b)
        self.proc.stdin.write(f"{n} {mode} {seed} "+" ".join(str(x) for row in a+b for x in row)+"\n")
        res=json.loads(self.proc.stdout.readline())
        assert res["identity"]==score(a,b,range(n))
        for name in ("free","moved"):
            if name in res:
                p=res[name]
                assert sorted(p)==list(range(n)) and (name=="free" or all(i!=v for i,v in enumerate(p)))
        return res

def check(e):
    rng=random.Random(101032)
    raw=[]
    for k in range(3,9):
        for trial in range(4):
            a,b=([[rng.randrange(7) for _ in range(k)] for _ in range(k)] for _ in range(2))
            z=e.compute(a,b,3)
            best=max(score(a,b,p) for p in permutations(range(k)) if all(i!=x for i,x in enumerate(p)))
            approx=score(a,b,z["moved"])
            assert approx<=best<=z["upper"]
            raw.append(dict(n=k,test=trial,candidate=approx,best=best,maximum_bound=z["upper"]))
    return raw

def materials():
    t=read_pin(ROOT/"voynich_phase6/data/timm_generated_text.txt").decode("utf8")
    timm="".join(to_units(w,"ZL") for row in t.splitlines() if row.strip() and not row.startswith("#")
                 for w in row.split())
    out={s:"".join(ref(s)) for s in ["Latin","Italian"]}
    out={k:v[len(v)//2:] for k,v in out.items()}
    out["Timm"]=timm
    return out

def anonymous(p,q,names,kind,rng):
    # The same hidden maps apply to train and evaluation. Decode A to B position by position.
    k=len(names)
    codes=list(range(k))
    rng.shuffle(codes)
    truth=codes.copy()
    if kind in ("move","other_move"):
        step=rng.randrange(1,k)
        truth=truth[step:]+truth[:step]
    elif kind=="partial":
        a,b=[names.index(x) for x,_ in Counter(p).most_common(2)]
        truth[a],truth[b]=truth[b],truth[a]
    else:
        assert kind in ("same","other_same")
    key=[truth[codes.index(i)] for i in range(k)]
    left=[codes[names.index(x)] for x in p]
    right=[truth[names.index(x)] for x in q]
    return left,right,key

def chunks(t,lengths):
    k=0
    out=[]
    for n in lengths:
        out.append(t[k:k+n])
        k+=n
    assert k==len(t)
    return out

def trial(e,mats,lang,other,j,sizes,kind,rng):
    n=sum(sizes[0])+sum(sizes[1])
    a=mats[lang][2*j*n:2*j*n+n]
    b=mats[other][2*j*n+n:2*(j+1)*n]
    assert len(a)==len(b)==n
    names=sorted(set(mats[lang])|set(mats[other]))
    rng.shuffle(names)
    left,right,key=anonymous(a,b,names,kind,rng)
    m=sum(sizes[0])
    codes=list(range(len(names)))
    n0=len(codes)
    alphabet=codes+[-2,-1]
    x,y=map(lambda t:tally(chunks(t,sizes[0]+sizes[1]),alphabet),(left,right))
    z=e.compute(x,y)
    a1,b1=map(lambda t:tally(chunks(t[:m],sizes[0]),codes),(left,right))
    a2,b2=map(lambda t:tally(chunks(t[m:],sizes[1]),codes),(left,right))
    train=e.compute(a1,b1,2,rng.randrange(1,1000000000))
    answer=dict(language=lang,other=other,id=j,kind=kind,letters=n0,n_train=m,n_test=n-m,
         raw=z["identity"],ceiling=z["upper"],strict=int(z["identity"]>z["upper"]),
         eval_id=score(a2,b2,codes),correct_possible=sum(bool(sum(a1[c])+sum(row[c] for row in a1))
                                                           for c in left[m:]))
    for label in ["moved","free"]:
        pred=train[label]
        right_n=sum(pred[i]==key[i] for i in left[m:])
        hits=score(a2,b2,pred)
        answer[label+"_count"]=right_n
        answer[label+"_score"]=hits
        answer[label+"_advantage"]=int(hits>answer["eval_id"])
        answer[label+"_recovered"]=int(5*right_n>=4*(n-m) and hits>answer["eval_id"])
    return answer

def control(dest,binary):
    out=results(dest)
    sizes=[[q["n"] for q in p]for p in pairs()]
    total=sum(map(sum,sizes))
    assert list(map(sum,sizes))==[553,803] and list(map(len,sizes))==[27,44]
    mats=materials()
    save(out/"streams.json",{k:dict(length=len(t),sha256=sha256(t.encode()).hexdigest()) for k,t in mats.items()})
    rng=random.Random(101126)
    work=[]
    with Engine(binary) as e:
        rows(out/"small.csv",check(e))
        for lang in mats:
            count=40 if lang!="Timm" else len(mats[lang])//(2*total)
            for j in range(count):
                for kind in ["same","move","partial"]:
                    work.append(trial(e,mats,lang,lang,j,sizes,kind,rng))
                if lang=="Latin":
                    for kind in ["other_same","other_move"]:
                        work.append(trial(e,mats,lang,"Italian",j,sizes,kind,rng))
    rows(out/"trials.csv",work)
    table=[]
    for lang,kind in sorted(set((w["language"],w["kind"])for w in work)):
        data=[w for w in work if w["language"]==lang and w["kind"]==kind]
        keys=["strict","moved_recovered","moved_advantage","free_recovered","free_advantage"]
        t=dict(language=lang,case=kind,n=len(data),**{k:sum(w[k]for w in data)for k in keys},
             moved_median=statistics.median(w["moved_count"]/w["n_test"] for w in data),
             free_median=statistics.median(w["free_count"]/w["n_test"] for w in data))
        table.append(t)
        print(*list(t.values())[:8],round(t["moved_median"],3),round(t["free_median"],3))
    rows(out/"control.csv",table)
    n={(w["language"],w["case"]):w for w in table}
    keys=("Latin","Italian")
    pass_test={"strict":all(n[k,"same"]["strict"]>=32 and n[k,"move"]["strict"]<=2 for k in keys)}
    for r in ("free","moved"):
        pass_test[r]=all(n[k,"same"][r+"_advantage"]<=2 and n[k,"move"][r+"_recovered"]>=32
                         for k in keys)
    save(out/"gates.json",pass_test)
    print(pass_test)

if __name__=="__main__":
    control(*sys.argv[1:])
