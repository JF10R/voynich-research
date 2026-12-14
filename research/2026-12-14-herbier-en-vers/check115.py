"""Annotations checked after the first calibration, before scoring MS 408."""
from copies import *
RESULT=OUT/'03-relecture'
VISUAL={(10,16,3):'ejus',(10,16,5):'si',(10,17,2):'et',(10,18,5):'si',(10,18,7):'ejus',
        (10,21,1):'si',(11,14,3):'si',(11,17,1):'cum',(11,17,6):'illud',(11,20,5):'cum',
        (11,21,1):'et',(11,21,4):'sic',(11,22,1):'et',(11,22,2):'sic',(11,24,7):'illo',
        (11,27,4):'et',(11,28,4):'coctum',(10,20,2):'movet',(11,16,4):'vel',(11,24,3):'si'}


def main():
    assert sha(DIR/'copies.tsv')=='e7879f85b36a16121007e3d17d04173843250a487704efcc525ca66fde173ed4'
    assert json.loads((OUT/'02-copie/gate.json').read_text())['numerical']
    ref=Poems()
    pred=[]
    evidence=[]
    null=[]
    rng=random.Random(SEED+33)
    for v,j,x in physical():
        a,_=inspect(x,ref,'loose')
        if not a['chosen']:
            continue
        y=ref.series[a['chosen']]
        if a['accepted']:
            key,conf=derive(x[:HEAD],y[:HEAD],'loose')
            assert not conf
            all_readings=predict(x[HEAD:],key)
            relevant={(i,h) for _,_,i,h,k in pairs(x[HEAD:],y[HEAD:],'loose')}
            failures=0
            for (i,h),reading in all_readings.items():
                coord=(v,j+HEAD+i,h+1)
                target=VISUAL[coord]
                failures+=int(reading!=target)
                pred.append(dict(view=v,window=j,line=coord[1],slot=h+1,observed=x[i+HEAD][h],
                      forecast=reading,scorable=int((i,h) in relevant),manual=target,correct=int(reading==target)))
            evidence.append(dict(view=v,first=j,forecast=len(all_readings),issues=failures))
        # Only the unique length-based starts can ever pass. Permute whole forms inside each line.
        b=0
        for _ in range(200):
            q=tuple(tuple(rng.sample(r,len(r))) for r in x)
            assert linesizes(q)==linesizes(x)
            key,problems=derive(q[:HEAD],y[:HEAD],'loose')
            z,_=score(q[HEAD:],y[HEAD:],'loose',key)
            b+=int(not problems and z['tail_pass'])
        null.append(dict(view=v,window=j,n=200,accepted=b))
    save(RESULT/'visual.csv',pred)
    save(RESULT/'scrambled.csv',null)
    physical_ids={(r['view'],r['line'],r['slot']) for r in pred}
    assert physical_ids==set(VISUAL)
    clean=[r for r in evidence if not r['issues']]
    verified=dict(all_accepted=len(evidence),no_extra_errors=len(clean),views=sorted({r['view'] for r in clean}),
           forecast=len(pred),scored=sum(r['scorable'] for r in pred),unique_positions=len(physical_ids),
           missed=sum(1-r['correct'] for r in pred),mixed=sum(r['n'] for r in null),
           mixed_pass=sum(r['accepted'] for r in null))
    assert len(clean)>=3 and len(verified['views'])>=2 and set(verified['views'])-{9,12}
    dump(RESULT/'verified.json',verified)
    print(verified)


if __name__=='__main__':
    main()
