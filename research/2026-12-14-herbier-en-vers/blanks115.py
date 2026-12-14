"""Post-result sensitivity check. Enumerate all comma decisions independently."""
from ms408 import *
from dispatch import Row
EXTRA=OUT/'05-espaces'


def resolve(parts,choice):
    arr=[]
    for words,seps in parts:
        line=[words[0]]
        for sep,word in zip(seps,words[1:],strict=True):
            if sep!=',' or next(choice):
                line.append(word)
            else:
                line[-1]=line[-1]+word if line[-1] and word else None
        arr.append(tuple(line))
    assert next(choice,None) is None
    return tuple(arr)


def candidates(rows):
    parts=[r.fields('split') for r in rows]
    total=sum(s.count(',') for _,s in parts)
    for bits in itertools.product((0,1),repeat=total):
        yield ''.join(map(str,bits)),resolve(parts,iter(bits))


def plant_controls(ref):
    rng=random.Random(SEED+177)
    checked=0
    for i,(s,w) in enumerate(ref.series.items()):
        inword=set(rng.sample([(j,k) for j,line in enumerate(w)
                    for k,t in enumerate(line) if len(t)>1],4))
        between=set(rng.sample([(j,k) for j,line in enumerate(w)
                    for k in range(len(line)-1)],4))
        rows=[]
        secret=[]
        for j,line in enumerate(w):
            raw=''
            for k,t in enumerate(line):
                if (j,k) in inword:
                    cut=rng.randrange(1,len(t))
                    raw+=t[:cut]+','+t[cut:]
                    secret.append(0)
                else:
                    raw+=t
                if (j,k) in between:
                    raw+=','
                    secret.append(1)
                elif k+1<len(line):
                    raw+='.'
            rows.append(Row('T','T','T.'+str(j+1),j+1,j+1,raw))
        assert len(secret)==8 and sum(secret)==4
        versions=[b for b,x in candidates(rows) if x==w]
        assert versions==[''.join(map(str,secret))]
        checked+=1
    return checked


def deficits(lo,hi,ref):
    distance=np.maximum(0,lo-ref.dims)+np.maximum(0,ref.dims-hi)
    pre=distance[:,:HEAD].sum(axis=1)
    end=distance[:,HEAD:].sum(axis=1)
    return int((pre+end).min()),np.flatnonzero((pre<=4)&(end<=2)),np.flatnonzero((distance[:,:10]==0).all(axis=1))


def witness(rows,ref,s):
    # One counterexample on just ONE equally long, comma-free line of the prefix,
    # with the same pair contradicting each orientation separately.
    for n,(row,y) in enumerate(zip(rows[:HEAD],ref.series[s])):
        x,seps=row.fields('split')
        if len(x)!=len(y) or ',' in seps:
            continue
        for a,b in itertools.combinations(range(len(x)),2):
            if x[a] and x[a]==x[b] and y[a]!=y[b] and y[-a-1]!=y[-b-1]:
                return dict(locus=row.locus,raw=row.raw,one=a+1,two=b+1,repeat=x[a],
                     verse=s+n,latin=' '.join(y),direct1=y[a],direct2=y[b],reverse1=y[-a-1],reverse2=y[-b-1])
    return {}


def run():
    ref=Poems()
    checked=plant_controls(ref)
    matches=[]
    prefix=[]
    allversions=[]
    summary=[]
    for ed in ('ZL','IT'):
        total=0
        best=999
        n_cases=0
        for rows in windows(ed):
            total+=1
            parts=[r.fields('split') for r in rows]
            lo=tuple(r.fields('join')[0] for r in rows)
            hi=tuple(x for x,_ in parts)
            nc=sum(seps.count(',') for _,seps in parts)
            for bit,expected in ((0,lo),(1,hi)):
                assert resolve(parts,iter([bit]*nc))==expected
            d,good,ten=deficits(linesizes(lo),linesizes(hi),ref)
            best=min(best,d)
            def info(s):
                return dict(edition=ed,start=rows[0].locus,stop=rows[-1].locus,rank=s,title=ref.title[s])
            for i in ten:
                s=ref.starts[i]
                for n,(row,a,b,y) in enumerate(zip(rows,lo,hi,ref.series[s],strict=True)):
                    prefix.append(dict(**info(s),locus=row.locus,min=len(a),max=len(b),target=len(y),verse=s+n,
                                       possible=int(len(a)<=len(y)<=len(b)),raw=row.raw,latin=' '.join(y)))
            for i in good:
                s=ref.starts[i]
                y=ref.series[s]
                n_cases+=1
                passed=0
                coherent=0
                accepted=0
                trials=0
                counter=witness(rows,ref,s)
                assert counter
                for code,x in candidates(rows):
                    trials+=1
                    loss=[abs(len(a)-len(b)) for a,b in zip(x,y,strict=True)]
                    u,v=sum(loss[:HEAD]),sum(loss[HEAD:])
                    ok=u<=4 and v<=2
                    passed+=int(ok)
                    for direction,step in [('direct',1),('reverse',-1)]:
                        z=tuple(line[::step] for line in x)
                        key,conflicts=derive(z[:HEAD],y[:HEAD],'loose')
                        assert counter['repeat'] in conflicts
                        coherent+=int(ok and not conflicts)
                        scores,_=score(z[HEAD:],y[HEAD:],'loose',key)
                        accepted+=int(ok and not conflicts and scores['tail_pass'])
                        allversions.append(dict(**info(s),decisions='b'+code,direction=direction,
                               cost12=u,cost6=v,inside=int(ok),conflict=len(conflicts),**scores))
                assert trials==2**nc and passed>=1
                matches.append(dict(**info(s),spaces=nc,variants=trials,in_budget=passed,
                         coherent_oriented=coherent,accepted_oriented=accepted,**counter))
        summary.append(dict(edition=ed,windows=total,paired=total*len(ref.starts),min_total=best,
                        count_pairs=n_cases,ten_pairs=sum(r['edition']==ed and r['locus']==r['start'] for r in prefix)))
    save(EXTRA/'extremes.csv',summary)
    save(EXTRA/'ten.csv',prefix)
    save(EXTRA/'witness.csv',matches)
    save(EXTRA/'versions.csv',allversions)
    dump(EXTRA/'controls.json',dict(cases=checked,options_per_case=256,proper=checked))
    print(checked,summary,[(m['start'],m['rank'],m['in_budget'],m['locus']) for m in matches])


if __name__=='__main__':
    run()
