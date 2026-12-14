"""Use the same strict P0 readers as the preceding studies, extending to CD."""
from collections import Counter,defaultdict
from pathlib import Path
from functools import lru_cache
import sys,os,hashlib,re
from constraints120 import Table,MODES
from controls120 import HOME,h,OUT
sys.path.insert(0,str(HOME.parent/'2026-12-12-initiales-masquees/src'))
import corpus as iv

DATA=HOME/'resultats'/'02-corpus'
PLACE=Path(os.environ['PLACE_91'])
TRS=('CD','ZL','IT','GC','ZL-char','IT-char')


@lru_cache(None)
def load(tr):
    if tr=='CD':
        # GC and CD accept alphanumeric characters as single units.
        name='CD2a-n.txt'
        iv.PINS[name]=h.PINS[name]
        iv.FNS[tr]=name
        iv.IVT=PLACE
        convert=iv.to_units
        iv.to_units=lambda w,t:convert(w,'GC' if t=='CD' else t)
        try:
            return iv.read_ivt(tr,PLACE)
        finally:
            iv.IVT=iv.ROOT/'voynich_20261028'/'data'
            iv.to_units=convert
    return iv.read_ivt(tr,PLACE)


def sample(lines):
    return [(f'{l.loc}.w{i}',w) for l in lines
            for i,w in enumerate(l.words,1) if w]


def groups():
    assert h.load(OUT/'gate.json')['passed']
    cd,_=load('CD')
    for tr in TRS:
        lines,_=load(tr)
        for g in ('A','B'):
            full=[l for l in lines if l.group==g]
            yield tr,'full',g,full
            if tr!='CD':
                keep={l.loc for l in cd if l.group==g}
                yield tr,'CD',g,[l for l in full if l.loc in keep]
        for i in '12345':
            hand=[l for l in lines if l.hand==i]
            if len(sample(hand))>=1000:
                yield tr,'hand',i,hand


def inventory():
    desc=[]
    logs={}
    for tr,scope,g,lines in groups():
        logs[tr]=load(tr)[1]
        events=sample(lines)
        counts=Counter(''.join(w for j,w in events))
        numbers=Counter(l.hand for l in lines)
        desc.append(dict(script=tr,scope=scope,group=g,lines=len(lines),
            pages=len({l.page for l in lines}),sheets=len({l.sheet for l in lines}),
            hands=' '.join(f'{i}/{n}' for i,n in sorted(numbers.items())),
            invalid=sum(l.words.count(None) for l in lines),
            words=len(events),types=len(set(w for j,w in events)),size=counts.total(),
            inventory=len(counts),letters=' '.join(f'{x}/{n}'for x,n in sorted(counts.items())),
            sha256=hashlib.sha256(''.join(f'{j} {w}\n' for j,w in events).encode('ascii')).hexdigest()))
    h.write(DATA/'inventory.csv',desc)
    h.dump(DATA/'parse.json',logs)
    print(len(desc),'samples')


if __name__=='__main__':
    inventory()
