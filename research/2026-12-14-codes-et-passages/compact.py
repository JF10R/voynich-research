"""Shorter counting obstructions. Preserve the difference between structural and statistical tests."""
from line_check import *
DOZ=OUT/'12-preuve'


def pairs(lines):
    freq=Counter(x for line in lines for x in line)
    double=Counter(x for l in lines for x,y in itertools.pairwise(l) if x==y)
    return freq,double


def rectangle(f,d,m,k):
    # k>=1 permits scanning the usually much smaller repeated-word list.
    ys=[(f[x],v) for x,v in d.items() if f[x]>=m and v>=k]
    return sum(t[0] for t in ys),sum(t[1] for t in ys)


def levels(f,d):
    return [(m,k,*rectangle(f,d,m,k)) for k in sorted(set(d.values())|{1})
            for m in sorted({2}|{f[x] for x,v in d.items() if v>=k})]


def check(freq,rep,tests):
    for m,k,want,adj in tests:
        n,v=rectangle(freq,rep,m,k)
        if n<want or v<adj:
            return m,k,want,adj,n,v
    return None


def verify():
    rng=random.Random(1242104)
    n_cases=0
    for n in range(1,9):
        for string in itertools.product([0,1,2],repeat=n):
            wordcount,twice=pairs([string])
            for shifted in [[x//2 for x in string],[0]*n]:
                assert not check(*pairs([shifted]),levels(wordcount,twice))
                n_cases+=1
    for i in range(2000):
        vocab=rng.randrange(1,55)
        n=rng.randrange(10,2000)
        plain=[rng.randrange(vocab) for j in range(n)]
        keys=[(x,rng.randrange(4)) for x in plain]
        lines=[]
        j=0
        while j<n:
            z=rng.randrange(1,20)
            lines.append(keys[j:j+z])
            j+=z+rng.randrange(4)
        rng.shuffle(lines)
        assert not check(*pairs([plain]),levels(*pairs(lines)))
    false=['ááááa','bbbx','ccc']
    cand=['zzzzzzzzzz']
    a,b=pairs(false)
    assert sum(b.values())<=9 and sum(a[x] for x in b)>0
    # 3+2+1 doubles from three graphies. A single long string z
    # can fit their demands separately, yet not their joint frequency.
    wrong=['zzzzzzz','t','t','t','t','t']
    assert check(*pairs(wrong),levels(a,b))
    dump(DOZ/'checks.json',dict(qualified=True,short=n_cases,generated=2000,negative=1))
    print(n_cases)


def main(work):
    assert load(DOZ/'checks.json')['qualified']
    refs=Bank(Path(work))
    core=agreements()
    results=[]
    details=[]
    needed={}
    for cls in 'AB':
        lines=[l.words for l in core.values() if l.cls==cls]
        f,d=pairs(lines)
        for x,z in sorted(d.items()):
            details.append(dict(cls=cls,word=x,frequency=f[x],pairs=z))
        needed[cls]=(levels(f,d),sum(f.values()))
    for j in range(len(refs.register)):
        for r,seq in enumerate(refs.get(j)[1:3],1):
            if not len(seq):
                continue
            f=Counter(seq.tolist())
            d=Counter(seq[:-1][seq[:-1]==seq[1:]].tolist())
            for cls,(tests,volume) in needed.items():
                row=dict(cls=cls,doc=j,layout=r,units=len(seq),forced=volume,
                         m='',k='',demanded='',required_pairs='',available='',pairs='')
                proof=check(f,d,tests)
                if len(seq)<volume:
                    decision='length'
                elif proof is None:
                    decision='open'
                else:
                    m,k,n,p,s,t=proof
                    row.update(m=m,k=k,demanded=n,required_pairs=p,available=s,pairs=t)
                    decision='capacity' if s<n else 'pairs'
                results.append(dict(**row,state=decision))
    report={}
    for cls in 'AB':
        rows=[r for r in results if r['cls']==cls]
        report[cls]=dict(decisions=Counter(r['state'] for r in rows),
             open_docs=sorted({r['doc'] for r in rows if r['state']=='open'}))
        print(cls,report[cls]['decisions'],len(report[cls]['open_docs']))
    dump(DOZ/'summary.json',report)
    save(DOZ/'forms.csv',details,' '.join(details[0]))
    save(DOZ/'all.csv',results,' '.join(results[0]))


if __name__=='__main__':
    if len(sys.argv)==1:
        verify()
    else:
        main(sys.argv[1])
