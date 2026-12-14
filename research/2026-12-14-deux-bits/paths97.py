"""Uniform suffix permutations at shared states of a finite-memory word model."""
from bits97 import *
from itertools import permutations,product
from math import factorial
from fractions import Fraction
from decimal import Decimal, localcontext


def scientific(q):
    with localcontext() as ctx:
        ctx.prec=16
        return format(Decimal(q.numerator)/Decimal(q.denominator),'.12E')


def convolve(a,b):
    q=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                if y:
                    q[i+j]+=x*y
    return q


def prob(p,obs):
    assert obs<len(p) and p[obs]
    return Fraction(sum(p[obs:]),sum(p))


def compact(m):
    # Alternatives that give identical results against every row are equivalent.
    bins=Counter(zip(*m))
    rows=tuple(sorted(zip(*bins)))
    return rows,tuple(bins.values())


def law(m):
    """Count labelled permutations by total edge score. Columns consumed without replacement."""
    n=len(m)
    if not n:
        return [1]
    assert all(len(r)==n for r in m)
    x,y=compact(m),compact(tuple(zip(*m)))
    if prodsize(y[1])<prodsize(x[1]):
        x=y
    rows,mults=x
    @lru_cache(None)
    def recurse(left):
        t=sum(left)
        if not t:
            return (1,)
        d=[0]*(t+1)
        for j,w in enumerate(left):
            if w:
                z=rows[n-t][j]
                q=recurse(left[:j]+(w-1,)+left[j+1:])
                for h,u in enumerate(q):
                    d[h+z]+=w*u
        return tuple(d)
    result=list(recurse(mults))
    recurse.cache_clear()
    assert sum(result)==factorial(n)
    return result


def prodsize(mults):
    n=1
    for t in mults:
        n*=t+1
    return n


def trimmed(p):
    lo=next(i for i,v in enumerate(p)if v)
    hi=len(p)-next(i for i,v in enumerate(p[::-1])if v)
    return lo,p[lo:hi]


def verify():
    rng=random.Random(97129)
    for n in range(1,9):
        for _ in range(3):
            m=[[rng.randrange(2)for j in range(n)]for i in range(n)]
            p=law(m)
            q=Counter(sum(row[i] for row,i in zip(m,y)) for y in permutations(range(n)))
            assert p==[q[i] for i in range(n+1)]
    assert law([[1,0],[0,1]])==[1,0,1]
    assert prob(convolve([1,0,1],[1,0,1]),2)==Fraction(3,4)


def positions(rows,k,mode):
    training={split(w,mode)for part,*_,words in rows if part=="fit"for w in words}
    groups=defaultdict(list)
    stream=[]
    for part,pg,loc,sheet,ab,hand,words in rows:
        if part!="test":
            continue
        index=len(stream)
        stream.append([split(w,mode)for w in words])
        for j,u in enumerate(stream[-1]):
            n=len(u)
            if n<k+2:
                continue
            t=(n-k)//2
            pivot=u[t:t+k]
            a,b=u[:t],u[t+k:]
            assert len(a) and len(b)
            role=("start"if j==0 else "in")+("-end" if j==len(words)-1 else "")
            assert all(c for c in u)
            groups[pg,sheet,ab,role,n,pivot].append((a,b,index,j,loc))
    return groups,stream,training


def result(g,original,training,k,mode,seed,trace=False):
    rng=random.Random(seed)
    trial=[t.copy()for t in original]
    coef=[1];shift=0;total=0;mu=Fraction(0)
    pages=defaultdict(Fraction);sheets=defaultdict(Fraction);ab_tot=defaultdict(Fraction)
    types=Counter()
    tab=[];examples=[]
    for (pg,sheet,ab,role,n,block),items in g.items():
        left=[r[0] for r in items]
        right=[r[1] for r in items]
        l=len(items)
        if len(set(left))==1 or len(set(right))==1:
            types['no_choice']+=l
            continue
        all_words={(a,b):a+block+b for a in set(left)for b in set(right)}
        if any(split(''.join(w),mode)!=w for w in all_words.values()):
            types['segmentation']+=l
            continue
        types['eligible']+=l
        alt=rng.sample(right,l)
        for (a,b,i,j,loc),v in zip(items,alt):
            t=all_words[a,v]
            assert len(t)==n
            assert original[i][j]==a+block+b
            trial[i][j]=t
        m=[[int(all_words[a,b]in training)for b in right]for a in left]
        obs=sum(row[i] for i,row in enumerate(m))
        ex=Fraction(sum(map(sum,m)),l)
        p=law(m)
        assert p[obs] and ex==Fraction(sum(i*x for i,x in enumerate(p)),sum(p))
        base,small=trimmed(p)
        if len(small)>1:
            coef=convolve(coef,small)
            types['variable']+=l
            pages[pg]+=obs-ex
            sheets[sheet]+=obs-ex
            ab_tot[ab]+=obs-ex
            if trace and l==2:
                (a,b,i,j,loc),(u,v,r,s,loc2)=items
                examples.append(dict(sheet=sheet,page=pg,loc1=loc,segment1=i,offset1=j+1,
                    loc2=loc2,segment2=r,offset2=s+1,first=''.join(a+block+b),other=''.join(u+block+v),
                    swap1=''.join(a+block+v),swap2=''.join(u+block+b),pivot='.'.join(block),
                    hits=obs,other_hits=m[0][1]+m[1][0]))
        shift+=base
        total+=obs;mu+=ex
        tab.append(dict(page=pg,sheet=sheet,group=ab,role=role,length=n,pivot=".".join(block),size=l,
                      hits=obs,mean=str(ex),lo=base,hi=base+len(small)-1,
                      counts=' '.join(map(str,p))))
    assert sum(sheets.values())==total-mu
    assert sum(ab_tot.values())==total-mu
    assert sum(pages.values())==total-mu
    assert coef[total-shift]
    pp=prob(coef,total-shift)
    assert mu==Fraction(sum((j+shift)*x for j,x in enumerate(coef)),sum(coef))
    # Preserve internal pairs; internal triples only if pivot has length 2.
    def grams(ss,h):
        return Counter(q[i:i+h]for line in ss for q in line for i in range(len(q)-h+1))
    assert grams(trial,2)==grams(original,2)
    if k==2:
        assert grams(trial,3)==grams(original,3)
    def allpairs(ss):
        return pairs(t for w in ss for t in parts(w,mode,'space'))
    assert allpairs(trial)==allpairs(original)
    def nknown(ss):
        return sum(w in training for line in ss for w in line)
    before,after=nknown(original),nknown(trial)
    changed=sum(x!=y for l,t in zip(original,trial,strict=True) for x,y in zip(l,t,strict=True))
    summary=dict(memory=k,units=mode,training_types=len(training),words=sum(map(len,original)),
         cells=len(tab),eligible=types['eligible'],bad_segment=types['segmentation'],
         variable_cells=sum(a['lo']!=a['hi']for a in tab),variable_slots=types['variable'],
         observed=total,expected=float(mu),gain=float(total-mu),
         rate_gain=float((total-mu)/types['eligible'])if types['eligible']else 0,
         low=shift,high=shift+len(coef)-1,p=scientific(pp),tail_ratio=str(pp),
         positive_pages=sum(x>0 for x in pages.values()),pages=len(pages),
         positive_sheets=sum(x>0 for x in sheets.values()),sheets=len(sheets),
         A=float(ab_tot['A']),B=float(ab_tot['B']),different=changed,all_hits=before,shuffled=after)
    assert changed<=summary["eligible"]
    return summary,tab,examples,[dict(sheet=s,gain=str(v))for s,v in sorted(sheets.items())]


def compute(rows,k,mode,seed=974499,trace=False):
    return result(*positions(rows,k,mode),k,mode,seed,trace)


@lru_cache(None)
def tiny(n,x,y):
    a=[1]*x+[0]*(n-x)
    b=[1]*y+[0]*(n-y)
    return law([[int(u==v)for v in b] for u in a])


def paths(k):
    # 3 cells on each of 8 sheets. A different central state for each cell.
    # 6 paths with equally likely red and blue endings after the chosen pivot.
    trials=[]
    rng=random.Random(9700+k)
    pivots=[(x,)*k for x in ('m','n','s')]
    lex={tuple([a])+v+tuple([a])for v in pivots for a in 'xy'}
    for r in range(1000):
        trial=dict(trial=r+1,memory=k)
        for same in (False,True):
            cnt=0;coef=[1]
            for page in range(8):
                for m in pivots:
                    first=rng.choices(['x','y'],k=6)
                    end=first if same else rng.choices(['x','y'],k=6)
                    cnt+=sum((a,)+m+(b,) in lex for a,b in zip(first,end))
                    coef=convolve(coef,tiny(6,first.count('x'),end.count('x')))
            trial['echo'if same else 'null']=float(prob(coef,cnt))
        trials.append(trial)
    return trials,dict(memory=k,reject_echo=sum(x["echo"]<=.005 for x in trials),
                        reject_null=sum(x["null"]<=.005 for x in trials))


def synthetic(k):
    # Reproducible content-free mechanism using the full grouping code.
    pivots=[w*k for w in 'mns']
    def row(i,j):
        return ("fit"if i==0 else "test",str(i),str(i)+"."+str(j),str(i),'-','-',
                tuple(y+x+y for x in pivots for y in ['x','y']*3))
    rows=[row(i,j)for i in range(9)for j in range(1,4)]
    return compute(rows,k,'EVA')[0]


def timm():
    path=PREV.parent/'voynich_phase6/data/timm_generated_text.txt'
    assert sha256(path.read_bytes()).hexdigest()==SPLIT['sources'][path.name]
    lines=[z.split()for z in path.read_text().splitlines()if z.strip()and not z.startswith('#')]
    assert all(re.fullmatch('[a-z]+',s)for l in lines for s in l)
    return [('fit'if (i//29)%2==0 else 'test',str(i//29),str(i+1),str(i//29),'-','-',tuple(words))
            for i,words in enumerate(lines)]


def archived(seed):
    sys.path.insert(0,str(PREV/"2026-12-14-memoire-du-feuillet"))
    from memory95 import F,design,SCRIPTS,SPECS
    rows=[]
    for ab in ("A","B"):
        spec=json.loads((SCRIPTS/("REGLAGES"+SPECS[ab]+".json")).read_text())
        layout,stock,_,marks=F.section(ab,spec["reserve"])
        F.F3.CHAINE.clear();F.F3.CHAINE.update(F.F3.apprendre(stock))
        pages=F.fabriquer(layout,stock,spec,marks,seed+int(ab=="B"))
        for it,pg in zip(design(ab),pages,strict=True):
            sheet=it['sheet']
            part='fit'if sheet in SPLIT['fit']else 'test'
            assert sheet in SPLIT[part]
            rows.extend((part,it['page'],it['page']+'.'+str(j+1),sheet,ab,it['hand'],tuple(l))
                          for j,l in enumerate(pg))
    return rows


def run(out):
    verify()
    out.mkdir(parents=True,exist_ok=False)
    cases=[];test=[];repeats=[]
    for k in (1,2):
        trials,c=paths(k)
        test.append(c);repeats+=trials
        print(c,flush=True)
        assert c["reject_null"]<=15 and c["reject_echo"]>=800
        cases.append(dict(source="Echo",**synthetic(k)))
        for key in ('English','Latin','Italian'):
            rows=list(fit_to_book(content("ZL"),ref(key)))
            cases.append(dict(source=key,**compute(rows,k,'EVA')[0]))
        for key,rows in (('Timm',timm()),('6A+4b',archived(97412))):
            cases.append(dict(source=key,**compute(rows,k,'benches')[0]))
        c["books"]=sum(Decimal(r['p'])<=Decimal('.005') for r in cases if r['memory']==k and r['source']in ('English','Latin','Italian'))
        c["passed"]=c["books"]>=2
    save(out/'tables.csv',repeats)
    save(out/'controls.csv',cases)
    dump(out/'gate.json',test)
    for r in cases:
        print(r['source'],r['memory'],r['eligible'],r['observed'],round(r['expected'],2),r['p'],r['positive_sheets'],r['sheets'])


if __name__=='__main__':
    run(Path(sys.argv[1]))
