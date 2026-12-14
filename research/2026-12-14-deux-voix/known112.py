"""Controls from alternating speakers and two recurring scholastic functions."""
from contrast import *
import unicodedata
from dataclasses import replace
SRC=EXTERNAL/'latin-library.zip'
LATIN='bb2005dab0381196a44609e2ac70e323d9c2e89ec84614f8be7ea5323c37a32c'
DST=OUT/'01-temoins'


def four(s):
    s=re.sub(r'\[\d+\]',' ',s)
    norm=''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
    return tuple(re.findall('[a-z]+',norm)[:4])


def latin():
    assert sha(SRC)==LATIN
    z=zipfile.ZipFile(SRC)
    directory=z.namelist()[0]
    dialogue=z.read(directory+'alcuin/rhetorica.txt').decode('utf8')
    speeches=list(re.finditer(r'\b([AK])\. ',dialogue))
    assert len(speeches)==254
    texts=[]
    for n,m in enumerate(speeches):
        assert m[1]=='AK'[n%2]
        ch=int(re.findall(r'\[(\d+)\]',dialogue[:m.start()])[-1])
        assert 1<=ch<=46
        piece=dialogue[m.end():speeches[n+1].start() if n+1<len(speeches) else None]
        texts.append((ch,m[1],four(piece)))
    alcuin=[]
    names=[]
    for n in range(1,len(texts)-1,2):
        ch,_,first=texts[n]
        _,_,second=texts[n+1]
        key=f'chapter_{ch}_turn_{n+1}'
        names.append(dict(key=key,first=len(first),second=len(second),accept=int(len(first)==len(second)==4)))
        if min(len(first),len(second))==4:
            alcuin.append((key,(ch-1)*6//46+1,first,second))
    files=sorted((int(m[1]),p) for p in z.namelist() if (m:=re.search(r'/aquinas/q1\.(\d+)\.txt$',p)))
    assert len(files)==80
    aq=[]
    easy=[]
    for j,(number,name) in enumerate(files):
        block=j*6//len(files)+1
        text=z.read(name).decode('utf8')
        parts=re.split(r'(?im)^\s*articulus\b',text)[1:]
        for k,part in enumerate(parts,1):
            lines=[s.strip() for s in part.splitlines() if s.strip()]
            a=[i for i,s in enumerate(lines) if re.match(r'(?i)sed contra\b',s)]
            b=[i for i,s in enumerate(lines) if re.match(r'(?i)respondeo dicendum quod\b',s)]
            if len(a)!=1 or len(b)!=1 or a[0]>=b[0]:
                continue
            key=f'q1.{number}_block_{k}'
            first=lines[a[0]]
            second=lines[b[0]]
            c=four(re.sub(r'(?i)^sed contra\b',' ',first))
            d=four(re.sub(r'(?i)^respondeo dicendum quod\b',' ',second))
            names.append(dict(key=key,first=len(c),second=len(d),accept=int(len(c)==len(d)==4)))
            if len(c)==len(d)==4:
                aq.append((key,block,c,d))
                easy.append((key,block,four(first),four(second)))
    assert len(aq)==len(easy)==363
    def assign(data):
        return [Pair(k,b,a,c,1) if i%2==0 else Pair(k,b,c,a,-1) for i,(k,b,a,c) in enumerate(data)]
    small=[(k,i//20+1,a,c) for i,(k,_,a,c) in enumerate(aq[:120])]
    return dict(alcuin=assign(alcuin),formulas=assign(easy),stripped=assign(aq),
                stripped120=assign(small)),names


def benchmark():
    data,names=latin()
    save(DST/'inventory.csv',names)
    results=[]
    disturbed=[]
    for name,items in data.items():
        trial=Trial(items)
        print(name,trial.sizes,trial.div,flush=True)
        dup=Trial(opaque(items))
        assert np.array_equal(trial.k,dup.k)
        r=trial.observed(name,DST)
        print(r,flush=True)
        results.append(r)
        seed=random.Random(f'two-roles-112-{name}')
        for level in (.1,.25,.5):
            for run in range(100):
                changes=vector([-1 if seed.random()<level else 1 for _ in items])
                y=changes*trial.labels
                assert abs(y.sum())!=len(items)
                u,_,_=trial.evaluate(y)
                disturbed.append(dict(sample=name,probability=level,run=run,changed=int((changes<0).sum()),**u))
    save(DST/'clean.csv',results)
    save(DST/'noise.csv',disturbed)
    counts=[]
    for name,prob in itertools.product(data,(.1,.25,.5)):
        cases=[s for s in disturbed if s['sample']==name and s['probability']==prob]
        assert len(cases)==100
        counts.append(dict(sample=name,noise=prob,runs=100,passes=sum(s['passes'] for s in cases),
                          mean_accuracy=round(sum(s['accuracy'] for s in cases)/len(cases),6)))
    save(DST/'summary.csv',counts)


if __name__=='__main__':
    benchmark()
