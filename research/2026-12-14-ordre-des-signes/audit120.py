"""Recompute the CD cases from scratch with common compulsory removals."""
from cross120 import *
from data120 import h,load,sample


def run():
    assert h.load(DEST/'tested.json')['passed']
    logged=h.read(BASE/'04-communs/joint.csv')
    compar=[]
    for group,events in read_cd().items():
        assert events==sample([l for l in load('CD')[0] if l.group==group])
        words=[w for j,w in events]
        for b in (0,5,10,20):
            allowance=sum(map(len,words))*b//100
            a=solve(words,allowance)
            r=next(row for row in logged if row['script']=='CD' and row['scope']=='full'
                   and row['group']==group and int(row['pct_silent'])==b)
            assert int(r['lower'])<=a['lower']
            print(group,b,a['lower'],a['partition'],flush=True)
            compar.append(dict(group=group,n=len(words),pct_silent=b,first=r['lower'],
                 **a,fraction=round(a['lower']/len(words),7)))
    h.write(DEST/'audit.csv',compar)


if __name__=='__main__':
    run()
