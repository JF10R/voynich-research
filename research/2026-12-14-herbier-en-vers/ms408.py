"""Physically consecutive P0 windows. Save counts, both directions, and all proposed readings."""
from verse import *
import sys
sys.path.insert(0,str(DIR.parent/'2026-12-14-codes-et-passages'))
from dispatch import prose
RESULT=OUT/'04-manuscrit'


def windows(ed):
    records=prose(ed)
    for i in range(len(records)-SIZE+1):
        w=records[i:i+SIZE]
        if all(b.page==a.page and b.num==a.num+1 for a,b in zip(w,w[1:])):
            yield w


def bounds(lo,hi,bank):
    assert len(lo)==len(hi)==SIZE and all(x<=y for x,y in zip(lo,hi))
    # Number of individually incompatible lines, then first possible prefix length.
    cuts=(bank<np.array(lo))|(bank>np.array(hi))
    first=np.where(cuts.any(axis=1),np.argmax(cuts,axis=1),SIZE)
    return int(first.max()),int((first>=HEAD).sum()),int((first==SIZE).sum())


def test_bounds(ref):
    rng=random.Random(SEED+13)
    for i in range(300):
        w=ref.series[rng.choice(ref.starts)]
        lo=[max(1,len(r)-rng.randrange(2)) for r in w]
        hi=[len(r)+rng.randrange(2) for r in w]
        assert bounds(lo,hi,ref.dims)[2]>0
        if i>=150:
            lo[8]=hi[8]=max(max(x) for x in ref.dims)+2
        prefix=[]
        for series in ref.series.values():
            prefix.append(next((j for j,v in enumerate(series) if not lo[j]<=len(v)<=hi[j]),SIZE))
        observed=bounds(lo,hi,ref.dims)
        assert observed==(max(prefix),sum(x>=HEAD for x in prefix),prefix.count(SIZE))
        if i>=150:
            assert observed==(8,0,0)


def run():
    assert json.loads((OUT/'01-chiffres/pass.json').read_text())['strict']
    assert json.loads((OUT/'03-relecture/verified.json').read_text())['no_extra_errors']>=3
    ref=Poems()
    test_bounds(ref)
    limits=[]
    raw=[]
    claims=[]
    for ed in ('ZL','IT'):
        for idx,rows in enumerate(windows(ed)):
            key=dict(edition=ed,start=rows[0].locus,stop=rows[-1].locus,group=rows[0].group,
                 input_start=rows[0].line,input_end=rows[-1].line)
            text={policy:tuple(row.fields(policy)[0] for row in rows) for policy in ('join','split')}
            lo,hi=map(linesizes,text.values())
            maximum,head,full=bounds(lo,hi,ref.dims)
            limits.append(dict(**key,lo=' '.join(map(str,lo)),hi=' '.join(map(str,hi)),
                      longest=maximum,first12=head,all18=full))
            for policy,unit in text.items():
                for direction,m in (('direct',1),('reverse',-1)):
                    x=tuple(r[::m] for r in unit)
                    q=masks(x,SEED+idx)
                    exact=exact_placements(q,ref)
                    assert len(exact)<=full
                    for mode in ('strict','loose'):
                        a,details=inspect(q,ref,mode)
                        coords=dict(**key,policy=policy,direction=direction)
                        raw.append(dict(**coords,complete=len(exact) if mode=='strict' else '',**a))
                        if a['chosen']:
                            y=ref.series[a['chosen']]
                            keymap,_=derive(q[:HEAD],y[:HEAD],mode)
                            forecast=predict(q[HEAD:],keymap)
                            compared={(r['line']-1,r['slot']-1):r for r in details}
                            for (i,j),word in forecast.items():
                                t=i+HEAD
                                g=compared.get((i,j))
                                letter=x[t][j]
                                evidence=next((h+1,z+1 if m==1 else len(x[h])-z) for h,rr in enumerate(q[:HEAD])
                                              for z,code in enumerate(rr) if code==q[t][j])
                                claims.append(dict(**coords,mode=mode,chosen=a['chosen'],accepted=a['accepted'],
                                   learned_on=rows[evidence[0]-1].locus,learned_slot=evidence[1],
                                   locus=rows[t].locus,slot=j+1 if m==1 else len(x[t])-j,graph=letter,
                                   prediction=word,predicted_line=a['chosen']+t,matched_slot=g['reference_slot'] if g else '',
                                   actual=g['reference'] if g else '',correct=g['correct'] if g else ''))
                            assert len(compared)==a['predicted'] and len(forecast)==a['announced']
    save(RESULT/'bounds.csv',limits)
    save(RESULT/'cases.csv',raw)
    if claims:
        save(RESULT/'forecasts.csv',claims)
    summary=[]
    for ed,policy,direction,mode in itertools.product(('ZL','IT'),('join','split'),('direct','reverse'),('strict','loose')):
        cases=[r for r in raw if (ed,policy,direction,mode)==(r['edition'],r['policy'],r['direction'],r['mode'])]
        summary.append(dict(edition=ed,policy=policy,direction=direction,mode=mode,n=len(cases),
                possible=sum(bool(r['possible']) for r in cases),chosen=sum(bool(r['chosen']) for r in cases),
                coherent=sum(r['conflict']==0 for r in cases),sufficient=sum(r['enough'] for r in cases),
                predictions=sum(r['predicted'] for r in cases),correct=sum(r['correct'] for r in cases),
                pass6=sum(r['tail_pass'] for r in cases),accepted=sum(r['accepted'] for r in cases),
                complete=sum(r['complete'] for r in cases) if mode=='strict' else ''))
    save(RESULT/'summary.csv',summary)
    findings=[]
    for ed in ('ZL','IT'):
        rows=[r for r in limits if r['edition']==ed]
        findings.append(dict(edition=ed,windows=len(rows),pages=len(set(r['start'].split('.')[0] for r in rows)),
            starts=len(ref.starts),pairs=len(rows)*len(ref.starts),longest=max(r['longest'] for r in rows),
            first12=sum(r['first12'] for r in rows),all18=sum(r['all18'] for r in rows)))
    save(RESULT/'limits.csv',findings)
    print(findings,'accepted',sum(r['accepted'] for r in raw))


if __name__=='__main__':
    run()
