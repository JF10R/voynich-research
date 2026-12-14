"""Global necessary bounds on same-word copies, independent of the search engine."""
from dispatch import *


def observed():
    src={ed:{r.locus:r for r in prose(ed)} for ed in PROSE}
    core={r['tag'].split('#')[0] for r in table(HERE.parent/'2026-12-14-rotation-des-signes/resultats/02-lignes/concordance.csv')}
    repeats=[]
    details=[]
    for loc in sorted(set(src['ZL'])|set(src['IT'])):
        left=src['ZL'].get(loc)
        right=src['IT'].get(loc)
        h=left or right
        if h.group not in ('A','B'):
            continue
        if left and right:
            assert left.group==right.group
        data=[r.fields('split') if r else ((),()) for r in (left,right)]
        (v,x),(w,y)=data
        assert len(h.fields('join')[0])<=len(h.fields('split')[0])
        total=identical=0
        if len(v)==len(w):
            for p in range(len(v)-1):
                if x[p]!='.' or y[p]!='.':
                    continue
                if not (v[p] and v[p+1] and v[p:p+2]==w[p:p+2]):
                    continue
                # To prevent a comma/split or a drawing immediately adjacent to
                # the two words from affecting their own identities, also require
                # matching dot/line boundaries on their *outer* edges.
                if p and (x[p-1]!='.' or y[p-1]!='.'):
                    continue
                if p+2<len(v) and (x[p+1]!='.' or y[p+1]!='.'):
                    continue
                total+=1
                if v[p]==v[p+1]:
                    repeats.append(dict(cls=h.group,locus=loc,first=p+1,word=v[p],
                                        ZL=left.line,IT=right.line,strict=int(loc in core)))
                    identical+=1
        details.append(dict(cls=h.group,locus=loc,n_zl=len(v),n_it=len(w),upper=max(len(v),len(w)),
                            admissible=total,identical=identical,strict=int(loc in core)))
    stats={}
    for cls in 'AB':
        d=[r for r in details if r['cls']==cls]
        ans={k:sum(x[k] for x in d) for k in ('n_zl','n_it','upper','admissible','identical')}
        ans.update({'core_'+k:sum(x[k] for x in d if x['strict']) for k in ('upper','admissible','identical')})
        stats[cls]=ans
    return details,repeats,stats


def max_count(units,size):
    """Every d-identical pair at i,i+1 belongs to size-1 consecutive start windows."""
    if len(units)<size:
        return (-1,-1)
    flags=(units[1:]==units[:-1]).astype('i4')
    sums=np.empty(len(units),dtype='i4')
    sums[0]=0
    np.cumsum(flags,out=sums[1:],dtype='i4')
    v=sums[size-1:]-sums[:1-size]
    k=int(v.argmax())
    return int(v[k]),k


def check_real():
    rng=random.Random(1214104)
    cases=0
    for _ in range(1000):
        n=rng.randrange(3,255)
        letters=rng.randrange(2,32)
        plain=[rng.randrange(letters) for _ in range(n)]
        s=rng.randrange(2,n+1)
        code=anonymise([(x,rng.randrange(3)) for x in plain])
        expected=[sum(x==y for x,y in itertools.pairwise(plain[i:i+s])) for i in range(n-s+1)]
        matches,offset=max_count(np.asarray(plain),s)
        assert matches==max(expected) and offset==expected.index(matches)
        assert max_count(np.asarray(code),s)[0]<=matches
        cases+=1
    return cases


def main(work):
    out=OUT/'05-frontiere'
    cases=check_real()
    details,reps,obs=observed()
    stats=dict(checks=cases,by_class=obs)
    bank=Bank(work)
    old={x['name'] for x in table(OUT/'01-references/replication.csv')}
    summary=[]
    alltests=[]
    for cls,s in obs.items():
        for j,doc in enumerate(bank.register):
            _,a,b,_,_=bank.get(j)
            n=s['upper']
            x,p=max_count(a,n)
            y,q=max_count(b,n)
            first=doc['source'] in old and doc['bank']=='original'
            if first: group='old47'
            elif doc['bank'] in ('ita1885','latVUC'): group='scripture'
            elif doc['bank']=='Latin_Library': group='library'
            else: group='others'
            top=max(x,y)
            alltests.append(dict(cls=cls,doc=j,group=group,source=doc['source'],n=n,
                standard=x,offset=p,second=y,other=q,maximum=top,
                excluded=('short' if top<0 else int(top<s['identical'])),
                strict_excluded=('short' if top<0 else int(top<s['core_identical']))))
        for group in ('old47','scripture','library','others','all'):
            span=[r for r in alltests if r['cls']==cls and (r['group']==group or group=='all')]
            testable=[r for r in span if r['maximum']>=0]
            top=max(testable,key=lambda x:x['maximum'],default={})
            summary.append(dict(cls=cls,group=group,n=n,forced=s['identical'],strict=s['core_identical'],
                          docs=len(span),long=len(testable),excluded=sum(r['excluded'] for r in testable),
                          strict_excluded=sum(r['strict_excluded'] for r in testable),
                          maximum=top.get('maximum',''),example=top.get('doc','')))
    save(out/'loci.csv',details,'cls locus n_zl n_it upper admissible identical strict')
    save(out/'repeats.csv',reps,'cls locus first word ZL IT strict')
    save(out/'bounds.csv',alltests,'cls doc group source n standard offset second other maximum excluded strict_excluded')
    save(out/'summary.csv',summary,'cls group n forced strict docs long excluded strict_excluded maximum example')
    dump(out/'observed.json',stats)
    print(stats)


if __name__=='__main__':
    main(Path(sys.argv[1]))
