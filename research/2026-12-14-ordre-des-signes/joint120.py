"""Extra test, decided after seeing local obstacles. See SUIVI.md."""
from common120 import Search
from bounds120 import BUDGETS
from data120 import *
JOINT=HOME/'resultats'/'04-communs'


def run():
    assert h.load(OUT/'joint.json')['passed']
    rows=[]
    for tr,scope,g,lines in groups():
        events=sample(lines)
        tab=Search([w for j,w in events])
        last=len(events)+1
        for b in BUDGETS:
            r=tab.optimize(tab.T*b//100)
            assert r['lower']<=last
            last=r['lower']
            rows.append(dict(script=tr,scope=scope,group=g,pct_silent=b,
                  rate=round(last/tab.n,7),excludes_1pct=int(100*last>tab.n),**r))
        print(tr,scope,g,tab.n,*[r['lower'] for r in rows[-4:]],flush=True)
    h.write(JOINT/'joint.csv',rows)


if __name__=='__main__':
    run()
