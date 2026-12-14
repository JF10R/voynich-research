"""Run exact positive and destroyed-position controls before opening the target."""
from verse import *
RESULT=OUT/'01-chiffres'


def destroy(x,y):
    pre=set(itertools.chain(*x[:HEAD]))
    for i in range(HEAD,SIZE):
        for j,u in enumerate(x[i]):
            if u not in pre:
                continue
            for k,v in enumerate(x[i]):
                if y[i][j]!=y[i][k]:
                    row=list(x[i])
                    row[j],row[k]=row[k],row[j]
                    return x[:i]+(tuple(row),)+x[i+1:],f'{i+1}.{j+1}>{k+1}'
    return (),''


def checks():
    ref=Poems()
    rng=random.Random(SEED)
    data=[]
    forecasts=[]
    for start in ref.starts:
        y=ref.series[start]
        q=masks(y,SEED+start)
        matches=exact_placements(q,ref)
        assert start in matches
        known=set(itertools.chain(*y[:HEAD]))
        possible=[w for r in y[HEAD:] for w in r if w in known]
        informative=len(possible)>=3 and len(set(possible))>=2
        shuffled=tuple(tuple(rng.sample(r,len(r))) for r in q)
        assert shuffled!=q and linesizes(q)==linesizes(shuffled)
        broken,where=destroy(q,y)
        if informative:
            assert broken
        for condition,question in (('encoded',q),('scrambled',shuffled),('swapped',broken)):
            if not question:
                continue
            a,details=inspect(question,ref,'strict')
            data.append(dict(start=start,role=condition,eligible=int(informative),
                 placements=len(matches) if condition=='encoded' else '',
                 swap=where if condition=='swapped' else '',**a))
            if condition=='encoded':
                if a['chosen']:
                    assert a['chosen']==start
                    assert a['correct']==a['predicted']==len(possible)
                    assert bool(a['accepted'])==informative
                forecasts.extend(dict(start=start,**r) for r in details)
    save(RESULT/'cases.csv',data)
    save(RESULT/'predictions.csv',forecasts)
    summary=[]
    for role in ('encoded','scrambled','swapped'):
        selected=[a for a in data if a['role']==role]
        summary.append(dict(role=role,n=len(selected),unique=sum(bool(a['chosen']) for a in selected),
             eligible_on_original=sum(r['eligible'] for r in selected),
             accepted=sum(a['accepted'] for a in selected),
             accepted_if_eligible=sum(a['accepted']*a['eligible'] for a in selected),
             wrong_start=sum(bool(a['chosen'] and a['chosen']!=a['start']) for a in selected),
             trials=sum(a['predicted'] for a in selected),hits=sum(a['correct'] for a in selected)))
    save(RESULT/'summary.csv',summary)
    print('starts',len(ref.starts),'patterns',len(ref.index),summary)
    pos,perm,swap=summary
    assert pos['n']==len(ref.starts) and pos['accepted']>=.95*pos['eligible_on_original']>0 and pos['wrong_start']==0
    assert perm['accepted']<.01*perm['n'] and swap['accepted']==0
    dump(RESULT/'pass.json',dict(n=pos['n'],distinct_sizes=len(ref.index),
               covered=sum(a['placements']>=1 for a in data if a['role']=='encoded'),
               full_unique=sum(a['placements']==1 for a in data if a['role']=='encoded'),
               strict=True))


if __name__=='__main__':
    checks()
