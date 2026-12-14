"""After-result necessary condition. A ciphertext position maps once, with no omissions."""
from bounds104 import *
import bisect


def spectrum(lines):
    positions={}
    twins=Counter()
    for i,(a,mask) in enumerate(lines):
        for j,x in enumerate(mask):
            if x:
                positions[i,j]=a[j]
                positions[i,j+1]=a[j+1]
                if a[j]==a[j+1]:
                    twins[a[j]]+=1
    mass=Counter(positions.values())
    demand=sorted([mass[w] for w,n in twins.items() for _ in range(n)],reverse=True)
    return mass,twins,demand


def joint(cls,strict):
    details=table(OUT/'05-frontiere/loci.csv')
    selected={r['locus']:r for r in details if r['cls']==cls and (not strict or int(r['strict']))}
    data={ed:{r.locus:r.fields('split') for r in prose(ed)} for ed in PROSE}
    lines=[]
    for loc,r in selected.items():
        a,u=data['ZL'].get(loc,([],[]))
        b,v=data['IT'].get(loc,([],[]))
        if len(a)!=len(b):
            assert not int(r['admissible'])
            continue
        # A clean singleton has both outer boundaries, and the same reading.
        safe=[x and x==y and all(i<0 or i>=len(u) or u[i]==v[i]=='.' for i in [p,p-1])
              for p,(x,y) in enumerate(zip(a,b,strict=True))]
        mask=[bool(x and y) for x,y in itertools.pairwise(safe)]
        assert sum(mask)==int(r['admissible'])
        lines.append((a,mask))
    f,t,d=spectrum(lines)
    expected=Counter(r['word'] for r in table(OUT/'05-frontiere/repeats.csv') if r['locus'] in selected)
    assert t==expected and sum(t.values())==len(d)
    return f,t,d


def intervals(tokens,n):
    """All windows containing a given double and >=m copies of its value.

    For a double at k,k+1 a_window_start has to be in [k+2-n,k].
    For m copies of this value at p[i]...p[i+m-1], the corresponding
    interval is [p[i+m-1]+1-n,p[i]]. Only consecutive subsequences
    containing both double positions need to be considered.
    """
    pos=defaultdict(list)
    pairs=[]
    for i,x in enumerate(tokens):
        if i and x==tokens[i-1]:
            pairs.append((x,len(pos[x])-1))
        pos[x].append(i)
    def counts(m):
        marks=Counter({0:0})
        for x,g in pairs:
            p=pos[x]
            right=-1
            for i in range(max(0,g+2-m),min(g,len(p)-m)+1):
                a=max(0,p[i+m-1]+1-n,right+1)
                b=min(p[i],len(tokens)-n)
                if b>=a:
                    marks[a]+=1
                    marks[b+1]-=1
                    right=b
        maximum=-1
        cur=0
        best=None
        for s in sorted(marks):
            cur+=marks[s]
            if cur>maximum:
                best=s
                maximum=cur
        return maximum,best
    return counts


def certificate(tokens,n,demand):
    if len(tokens)<n:
        return []
    out=[]
    count=intervals(tokens,n)
    # Only m=2 and the frequencies in demand need to be tested.
    # Between jumps, the minimum is constant while availability decreases.
    for m in sorted(set(demand)|{2}):
        need=sum(x>=m for x in demand)
        actual,start=count(m)
        out.append(dict(m=m,need=need,maximum=actual,start=start,excluded=int(need>actual)))
        if need>actual:
            break
    return out


def controls():
    rng=random.Random(1214108)
    injected=0
    exhaustive=0
    for t in itertools.product(range(3),repeat=6):
        for key in itertools.product(range(2),repeat=3):
            clear=[key[x] for x in t]
            expected=spectrum([(t,[True]*5)])[2]
            actual=spectrum([(clear,[True]*5)])[2]
            assert len(actual)>=len(expected) and all(x>=y for x,y in zip(actual,expected))
            exhaustive+=1
    for _ in range(500):
        q=rng.randrange(1,10)
        a=[rng.randrange(q) for i in range(rng.randint(16,60))]
        n=rng.randint(3,len(a))
        pos=rng.randint(0,len(a)-n)
        demand=spectrum([([(x,rng.randrange(2)) for x in a[pos:pos+n]],
                           [rng.random()>.15 for i in range(n-1)])])[2]
        assert not certificate(a,n,demand)[-1]['excluded']
        expect=[spectrum([(a[j:j+n],[True]*(n-1))])[2] for j in range(len(a)-n+1)]
        answer=intervals(a,n)
        for m in range(2,n+1):
            v=[sum(x>=m for x in w) for w in expect]
            assert answer(m)==(max(v),v.index(max(v)))
        injected+=1
    return dict(exhaustive=exhaustive,injected=injected)


def main(work):
    summary=controls()
    bank=Bank(work)
    out=OUT/'07-frequence'
    forms=[]
    tests=[]
    for cls,strict in itertools.product('AB',[0,1]):
        mass,reps,demand=joint(cls,strict)
        flag='strict_excluded' if strict else 'excluded'
        tag=cls+str(strict)
        for w in sorted(reps):
            forms.append(dict(cls=cls,strict=strict,form=w,minimum=mass[w],doubles=reps[w]))
        survivors=set()
        total=0
        for r in table(OUT/'05-frontiere/bounds.csv'):
            if r['cls']!=cls or r[flag]!='0':
                continue
            total+=1
            for k,a in enumerate(bank.get(int(r['doc']))[1:3],1):
                if len(a)<int(r['n']):
                    continue
                z=certificate(a.tolist(),int(r['n']),demand)
                assert z[0]['maximum']==int(r['standard' if k==1 else 'second'])
                tests.extend(dict(cls=cls,strict=strict,doc=int(r['doc']),layout=k,**x) for x in z)
                if not z[-1]['excluded']:
                    survivors.add(int(r['doc']))
        summary[tag]=dict(positions=sum(mass.values()),doubles=len(demand),documents=total,
                          remaining=sorted(survivors))
    save(out/'forms.csv',forms,'cls strict form minimum doubles')
    save(out/'witness.csv',tests,'cls strict doc layout m need maximum start excluded')
    dump(out/'summary.json',summary)
    print(summary,flush=True)


if __name__=='__main__':
    main(Path(sys.argv[1]))
