"""Ablate the four pivots together. No new photo or decipherment assumptions."""
from consistency import *
D14=OUT/'14-retrait'
PIVOTS=('f88r.27','f96r.7','f108v.52','f75r.38')


def variants(core):
    manifest={r['path']:r for r in table(HERE.parent/'2026-12-14-alphabet-de-ligne/SOURCES.csv')}
    labels={}
    for ed in ['ZL3b','IT2a','FG2a','GC2a','CD2a']:
        name=ed+'-n.txt'
        path=(SOURCE if ed[:2] in ('ZL','IT') else Path(os.environ['PLACE_91']))/name
        if ed[:2] not in ('ZL','IT'):
            assert digest(path.read_bytes())==manifest[name]['sha256']
        labels[ed]={}
        for n,row in enumerate(path.read_text(encoding='latin1').splitlines(),1):
            if not (m:=re.match(r'<(f\w+\.\d+),.P0>\s*(.*)',row)):
                continue
            at=m[1]
            if at in core:
                assert at not in labels[ed]
                labels[ed][at]=(n,m[2])
    out=[]
    diffs=[]
    for k,l in core.items():
        a,b=(labels[e][k][1] for e in ['ZL3b','IT2a'])
        if a!=b:
            diffs.append(k)
        if k not in PIVOTS:
            continue
        for ed,rows in labels.items():
            n,x=rows.get(k,('',''))
            groups=re.sub(r'<[^>]+>','',x).split('.') if x else []
            expected=layout(l.words)
            matches=(int(len(groups)==expected[0] and all(groups[i]==groups[j] for i,j in expected[1]))
                     if x else '')
            if ed[:2] in ('ZL','IT'):
                assert tuple(groups)==l.words and matches
            out.append(dict(locus=k,file=ed+'-n.txt',number=n,length=len(groups),
                            equalities=textline(expected),match=matches))
    assert len(out)==20
    save(D14/'variants.csv',out,' '.join(out[0]))
    print(len(diffs),'raw differences',flush=True)
    return diffs


def capacity(freq,doubles,seq):
    total=Counter(seq)
    paired=Counter(x for x,y in zip(seq,seq[1:]) if x==y)
    for k in sorted(set(doubles.values())):
        for n in sorted({freq[x] for x,v in doubles.items() if v>=k}):
            demand=sum(freq[x] for x,v in doubles.items() if v>=k and freq[x]>=n)
            available=sum(total[x] for x,t in paired.items() if t>=k and total[x]>=n)
            if available<demand:
                return k,n,demand,available
    return None


def tally(lines):
    return (Counter(x for row in lines for x in row),
            Counter(x for row in lines for x,y in zip(row,row[1:]) if x==y))


def calibrate14():
    assert capacity(*tally(['aabb']),[1,1,3,4])==(1,2,4,2)
    gen=random.Random(1041424)
    cases=0
    for t in range(1500):
        seq=[gen.randrange(1+t%12) for _ in range(gen.randrange(50,200))]
        code=[(x,gen.randrange(1+t%4)) for x in seq]
        rows=[code[j:j+9] for j in range(0,len(seq),10)]
        gen.shuffle(rows)
        rows=rows[2:]
        assert not capacity(*tally(rows),seq)
        cases+=1
    dump(D14/'controls.json',dict(qualified=True,capacity_check=cases,artificial_failure=1))


def main(work):
    assert load(D14/'controls.json')['qualified']
    core=agreements()
    assert len(core)==917
    diffs=variants(core)
    bank=Bank(Path(work))
    report=dict(different_markup=diffs)
    result=[]
    for group in 'AB':
        subset=[l for k,l in core.items() if k not in PIVOTS and l.cls==group]
        lines={l.loc:l.words for l in subset}
        freq,doubles=tally(lines.values())
        costs,shape,loc,volume=class_data(subset)
        check=Counter()
        remaining=[]
        for doc,r in enumerate(bank.register):
            for choice,s in enumerate(bank.get(doc)[1:3],1):
                if not len(s):
                    continue
                data=dict(cls=group,doc=doc,layout=choice,units=len(s),needed=volume,state='',example='',
                          minimum='',available='',motif='')
                if len(s)<volume:
                    data['state']='length'
                elif (cap:=capacity(freq,doubles,s.tolist())):
                    k,n,a,b=cap
                    data.update(state='pool',minimum=a,available=b,motif=f'pairs>={k} freq>={n}')
                else:
                    conflicts,failures=prove(s,costs,shape)
                    if failures:
                        _,p,k,n=failures[0]
                        data.update(state='line',example=loc[p][0],minimum=k,available=n,motif=textline(p))
                    elif conflicts:
                        _,_,word,slopes,k,n=conflicts[0]
                        detail=' | '.join(format_d(d)+' * '+str(costs[word][d]) for d in slopes)
                        data.update(state='word',example=word,minimum=k,available=n,motif=detail)
                    else:
                        obstruction,_,_=filter_starts(s,lines)
                        if obstruction:
                            data.update(state=obstruction[0],example=' '.join(obstruction[1:]))
                        else:
                            data.update(state='open')
                            remaining.append((doc,choice))
                result.append(data)
                check[data['state']]+=1
        assert sum(check.values())==3975
        report[group]=dict(states=check,lines=len(lines),positions=volume,open=remaining)
        print(group,report[group],flush=True)
    save(D14/'layouts.csv',result,' '.join(result[0]))
    dump(D14/'summary.json',report)


if __name__=='__main__':
    if len(sys.argv)==1:
        calibrate14()
    else:
        main(sys.argv[1])
