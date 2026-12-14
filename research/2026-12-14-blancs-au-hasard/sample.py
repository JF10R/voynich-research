"""Inventory without conditioning on agreement of boundary locations."""
from margin import *
from dataclasses import dataclass
from collections import defaultdict
import re
sys.path.insert(0,str(STUDY.parent/'2026-12-14-codes-et-passages'))
from dispatch import prose
DST=OUT/'02-inventaires'


@dataclass
class Line:
    loc:str
    cls:str
    text:str
    firm:set
    all_:set
    zl:int
    it:int


def prepare(ed):
    bank={}
    no=Counter()
    for x in prose(ed):
        if x.group not in 'AB' or len(x.group)!=1:
            continue
        no['eligible']+=1
        raw=re.sub(r'<%>|<\$>|<@\w=[\w@]+>','',x.raw).strip()
        if not re.fullmatch('[a-z]+(?:[.,][a-z]+)*',raw):
            no['discard']+=1
            continue
        parts=re.split('([.,])',raw)
        pos=0
        firm=set()
        possible=set()
        for k,word in enumerate(parts):
            if k%2:
                possible.add(pos)
                if word=='.':
                    firm.add(pos)
            else:
                pos+=len(word)
        w=''.join(parts[::2])
        assert len(w)==pos
        bank[x.locus]=Line(x.locus,x.group,w,firm,possible,x.line if ed=='ZL' else 0,
                             x.line if ed=='IT' else 0)
    no['retained']=len(bank)
    assert no['discard']+no['retained']==no['eligible']
    return bank,no


def shared(zl,it):
    bank={}
    c=Counter()
    for loc,a in zl.items():
        b=it.get(loc)
        if not b:
            continue
        c['eligible']+=1
        if a.cls!=b.cls:
            c['class_conflict']+=1
        elif a.text!=b.text:
            c['disagree']+=1
        else:
            bank[loc]=Line(loc,a.cls,a.text,a.firm&b.firm,a.all_|b.all_,a.zl,b.it)
            c['agreed']+=1
            c['ambiguous_rows']+=int(a.firm&b.firm!=a.all_|b.all_)
    return bank,c


def collect():
    a,ca=prepare('ZL')
    b,cb=prepare('IT')
    common,both=shared(a,b)
    profiles={}
    byline=[]
    report=[]
    words=[]
    dump(DST/'cuts.json',dict(ZL=ca,IT=cb,common=both))
    for ed,bank in [('common',common),('ZL',a),('IT',b)]:
        for z in bank.values():
            byline.append(dict(ed=ed,locus=z.loc,cls=z.cls,ZL=z.zl,IT=z.it,text=z.text,
                 firm=' '.join(map(str,sorted(z.firm))),other=' '.join(map(str,sorted(z.all_-z.firm)))))
        for dom in ('AB','A','B'):
            r=[(v.text,v.firm,v.all_) for v in bank.values() if v.cls in dom]
            h,v,u,known=inventory(r)
            fixed=sum(len(s) for x,s,t in r)
            tag=ed+'-'+dom
            profiles[tag]=(h,v,u,known)
            report.append(dict(tag=tag,lines=len(r),signs=sum(len(x) for x,s,t in r),upper=u,firm=fixed,
                      ambiguous=u-fixed,known_groups=sum(known.values()),forms=len(known)))
            words.extend([dict(tag=tag,word=w,count=n) for w,n in sorted(known.items())])
    save(DST/'words.csv',words,' '.join(words[0]))
    save(DST/'summary.csv',report,' '.join(report[0]))
    save(DST/'rows.csv',byline,' '.join(byline[0]))
    return profiles


def load_data():
    d=defaultdict(list)
    for z in read(DST/'rows.csv'):
        w=z['text']
        sure=set(map(int,z['firm'].split()))
        all_=sure|set(map(int,z['other'].split()))
        for dom in ['AB',z['cls']]:
            d[z['ed']+'-'+dom].append((w,sure,all_))
    assert len(d)==9
    return {t:inventory(g) for t,g in d.items()}


if __name__=='__main__':
    assert load(OUT/'01-temoins/checks.json')['qualified']
    p=collect()
    assert p==load_data()
    print(load(DST/'cuts.json'))
