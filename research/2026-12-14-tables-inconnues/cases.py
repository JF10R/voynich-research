"""Data split and compact witnesses. Gated on the fixed positive and toy controls."""
from proof import *
import re
sys.path.insert(0,str(HERE.parent/'2026-12-14-rotation-des-signes'))
from manuscript import parse
DST=OUT/'02-lectures'
ZOD=HERE.parent/'2026-12-14-calendrier-syllabique/resultats/03-inscriptions/labels.csv'


def collect():
    data={}
    for ed in ('ZL','IT'):
        *segments,audit=parse(ed)
        data[ed]={l.loc:l for l in segments if l.clean}
        assert len(data[ed])==audit['simple']
    agreerows=[]
    for k,l in data['ZL'].items():
        t=data['IT'].get(k)
        if t and t.words==l.words:
            assert (l.cls,l.sheet,l.page)==(t.cls,t.sheet,t.page)
            agreerows.append((l,t))
    assert len(agreerows)==917 and sum(len(l.words) for l,t in agreerows)==6740
    for group in ('all','A','B'):
        def keep(row):
            return group=='all' or row.cls==group
        joint=Counter(w for l,_ in agreerows if keep(l) for w in l.words)
        profiles={ed:Counter(w for l in rows.values() if keep(l) for w in l.words) for ed,rows in data.items()}
        for ed,full in [('lines',joint),('shared',profiles['ZL']&profiles['IT']),*profiles.items()]:
            yield group+'-'+ed,full
            yield group+'-'+ed+'-twice',Counter({w:n for w,n in full.items() if n>1})
    hands=sorted({l.hand for rows in data.values() for l in rows.values() if l.hand.isdecimal()})
    for h in hands:
        together=Counter(w for l,t in agreerows if l.hand==h==t.hand for w in l.words)
        left,right=[Counter(w for l in lines.values() if l.hand==h for w in l.words)
                    for lines in data.values()]
        for ed,full in [('lines',together),('shared',left&right)]:
            if full:
                yield 'hand'+h+'-'+ed,full
                yield 'hand'+h+'-'+ed+'-twice',Counter({w:n for w,n in full.items() if n>1})
    raw=[r['ZL'] for r in read(ZOD) if r['ZL']==r['IT'] and re.fullmatch('[a-z]+([.][a-z]+)*',r['ZL'])]
    assert len(raw)==177
    yield 'zodiac-whole',Counter(w.replace('.','') for w in raw)
    yield 'zodiac-split',Counter(w for row in raw for w in row.split('.'))


def index():
    banks=dict(collect())
    assert all(banks.values())
    assert all(re.fullmatch('[a-z]+',w) for v in banks.values() for w in v)
    save(DST/'sets.csv',(dict(sample=tag,word=w,count=n)
                          for tag,data in banks.items() for w,n in sorted(data.items())),'sample word count')
    save(DST/'profiles.csv',(dict(sample=tag,tokens=sum(v.values()),types=len(v),
         largest=max(v.values()),max_length=max(map(len,v))) for tag,v in banks.items()),
         'sample tokens types largest max_length')
    return banks


def solve(tag,bank):
    from optimize106 import optimize,GOALS
    scores=[]
    details=[]
    # For inventories fitting wholly in U there is already an explicit
    # solution. Still calculate both size bounds. For the other cases
    # compute all four loss objectives.
    goals=GOALS[:2] if len(bank)<=138 else GOALS
    for goal in goals:
        witness,vals,raw=optimize(bank,goal)
        proof=DST/'certificates'/(tag+'-'+goal+'.csv')
        write(proof,witness)
        assert check(bank,decode(proof))==vals
        scores.append(vals)
        details.append(dict(sample=tag,objective=goal,approx=raw,path=proof.relative_to(DST).as_posix(),
                            sha256=sha(proof.read_bytes()),**vals))
    r=dict(sample=tag,tokens=sum(bank.values()),types=len(bank),**stats(scores))
    print(*r.values(),flush=True)
    return r,details


def full():
    assert load(OUT/'01-temoins/checks.json')['qualified']
    banks=index()
    report=[]
    allrows=[]
    for tag,bank in banks.items():
        row,extra=solve(tag,bank)
        report.append(row)
        allrows.extend(extra)
    save(DST/'summary.csv',report,' '.join(report[0]))
    save(DST/'proofs.csv',allrows,' '.join(allrows[0]))
    verify(DST)


if __name__=='__main__':
    full()
