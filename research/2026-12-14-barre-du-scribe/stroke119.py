"""Strength in equivalent full-density pixels at the centre of the upper stroke."""
from inventory119 import *
import numpy as np
import cv2
SECOND=OUT/'02-etalon'
THIRD=OUT/'03-pages'
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)


def measure(raw,site):
    x,y,w,h=(int(site[c]) for c in ['x','y','width','height'])
    crop=raw[y-5:y+h+5,x-5:x+w+5].astype(np.float64)
    assert crop.shape==(h+10,w+10)
    gray=cv2.GaussianBlur(crop,(5,5),.65,borderType=cv2.BORDER_REFLECT_101)
    paper=float(np.percentile(gray[1:-1,1:-1],65))
    ink=float(np.percentile(gray[5:-5,5:-5],5))
    density=np.clip(((paper-gray)/max(20,paper-ink)-.15)/.85,0,1)
    columns=np.arange(w)+.5
    line=np.arange(-5,h+5)+.5
    top=(line>=-4)&(line<.52*h)
    profile=density[top,5:-5].sum(axis=0)
    values={}
    for column,delta in (('centre',0),('left',-3),('right',3)):
        keep=(columns>=.32*w+delta)&(columns<.58*w+delta)
        values[column]=round(float(np.median(profile[keep])),6)
    border=(columns<.27*w)|(columns>=.72*w)
    body=density[5:-5,5:-5].sum(axis=0)[border]
    values.update(body=round(float(body.mean()),6),paper=round(paper,3),ink=round(ink,3))
    return values


def cmp(u,v):
    return 0.5 if abs(u-v)<.1 else float(u>v)


def planted():
    rng=np.random.default_rng(SEED+101)
    all_rows=[]
    bins=[]
    for i in range(200):
        w,h=int(rng.integers(42,76)),int(rng.integers(19,35))
        site=dict(x=12,y=12,width=w,height=h)
        y,x=np.indices((h+24,w+24),dtype=float)+.5-12
        paper=rng.uniform(160,225)+rng.normal(0,rng.uniform(2,10),x.shape)
        slope=rng.uniform(-.14,.14)
        intercept=rng.uniform(1,4)
        contrast=rng.uniform(50,133)
        ymid=intercept+(x-.5*w)*slope
        sides=np.zeros_like(x)
        for side in (.17,.88):
            r=np.hypot((x-side*w)/(.154*w),(y-ymid-.39*h)/(.39*h))
            sides=np.maximum(sides,np.clip((.29-np.abs(r-1))/.12,0,1)*(x<side*w+.024*w))
        observed={}
        for width in rng.permutation([0,2,4,6]).tolist():
            dist=np.abs(y-ymid)
            bridge=(x>=.15*w)&(x<=.88*w)
            bar=np.clip((width+1)/2-dist,0,1)*bridge if width else np.zeros_like(x)
            image=np.rint(np.clip(paper-contrast*np.maximum(sides,bar),0,255)).astype('uint8')
            v=measure(image,site)
            observed[width]=v['centre']
            all_rows.append(dict(index=i+1,width=width,**v))
        order=all(cmp(observed[j+2],observed[j])==1 for j in (0,2,4))
        bins.append((int(order),int(observed[0]<1)))
    good,empty=map(sum,zip(*bins))
    write(SECOND/'synthetic.csv',all_rows)
    return dict(n=len(bins),correct=good,empty=empty,pass_synthetic=(good>=190 and empty>=190))


def pixels(stage):
    rows=read(FIRST/'sites.csv')
    obs=[]
    for r in sorted(rows,key=lambda r:(r['photo'],r['id'])):
        if r['exclusion'] or ((r['study']=='cal')!=(stage=='C')):
            continue
        actual=measure(a.scan(r['photo']),r)
        obs.append(dict(id=r['id'],study=r['study'],**actual))
    write((SECOND if stage=='C' else THIRD)/'pixels.csv',obs)
    return {r['id']:r for r in obs}


def votes(stage):
    votes=defaultdict(dict)
    key=read(FIRST/'key.csv')
    for name in 'JKL':
        members=[m for m in key if m['stage']==stage and m['batch']==name]
        marks=''.join((HERE/'votes'/(stage+name+'.txt')).read_text().split())
        assert len(marks)==len(members) and set(marks)<=set('GD?')
        for j,(m,v) in enumerate(zip(members,marks),1):
            assert int(m['index'])==j
            side=m['left']
            if v=='D':
                side='AB'[side=='A']
            votes[m['num']][name]=side if v!='?' else '?'
    return votes


def join(stage):
    judgments=votes(stage)
    obs=pixels(stage)
    joined=[]
    for pair in read(FIRST/'pairs.csv'):
        if (pair['test']=='cal')!=(stage=='C'):
            continue
        q=judgments[pair['num']]
        assert len(q)==3
        answer='?'
        for label in 'AB':
            if list(q.values()).count(label)>=2:
                answer=label
        diffs={}
        for field in ('centre','left','right','body'):
            u,v=(obs[pair[side]][field] for side in 'AB')
            diffs['delta_'+field]=round(u-v,6)
            diffs[field]=cmp(u,v)
        joined.append(dict(**pair,**q,visual=answer,**diffs))
    write((SECOND if stage=='C' else THIRD)/'pairs.csv',joined)
    return joined


def agreement(rows):
    def score(who):
        ref={'A':1.,'B':0.}
        match=[1-abs(r['centre']-ref[r[who]]) for r in rows if r[who] in ref]
        return dict(n=len(match),matches=sum(match),agreement=round(sum(match)/len(match),6) if match else None)
    return dict(total=len(rows),unanimous=sum(len({r[q]for q in 'JKL'})==1 and r['J']!='?' for r in rows),
                **{who:score(who) for who in ('J','K','L','visual')})


if __name__=='__main__':
    trial=planted()
    print(trial)
    if sys.argv[1:]!=['synthetic']:
        scores=agreement(join('C'))
        ok=(trial['pass_synthetic'] and scores['visual']['n']>=24 and scores['visual']['agreement']>=.75)
        gate=dict(**trial,**scores,passed=ok)
        dump(SECOND/'gate.json',gate)
        print(gate)
