"""Fit only the charge allocations. Reuse already certified IT profiles when byte-for-byte identical."""
from sample import *
from optimize106 import optimize
PROOF=OUT/'03-certificats'
EARLIER=STUDY.parent/'2026-12-14-tables-inconnues/resultats/02-lectures'


def best():
    old=defaultdict(dict)
    for row in read(EARLIER/'sets.csv'):
        old[row['sample']][row['word']]=int(row['count'])
    evidence=[]
    for tag,(_,_,_,known) in load_data().items():
        for label,goal in [('fixed','outside_tokens'),('free','free_tokens')]:
            if tag.startswith('IT-'):
                alias={'IT-AB':'all-IT','IT-A':'A-IT','IT-B':'B-IT'}[tag]
                assert known==old[alias]
                source='106'
                cert=decode(EARLIER/'certificates'/(alias+'-'+goal+'.csv'))
            else:
                source='108'
                cert,_,_=optimize(known,goal)
            f=PROOF/(tag+'-'+label+'.csv')
            write(f,cert)
            assert decode(f)==cert
            result=check(known,cert)
            evidence.append(dict(tag=tag,mode=label,source=source,file=f.name,digest=sha(f.read_bytes()),
                                  bound=result[goal],**result))
            print(tag,label,result[goal],flush=True)
    save(PROOF/'allocations.csv',evidence,' '.join(evidence[0]))


if __name__=='__main__':
    assert load(OUT/'01-temoins/checks.json')['qualified']
    best()
