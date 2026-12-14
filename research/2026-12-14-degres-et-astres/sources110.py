"""Tables and dimensions only. No observed label-to-table comparison here."""
import csv,hashlib,itertools,math,json,random,re
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
ROOT=HERE.parents[1]
CAL=HERE.parent/'2026-12-14-calendrier-syllabique'/'resultats'
DATA=ROOT/'voynich_20261028/data'
if not __debug__:
    raise RuntimeError('Keep assertions on.')
NAMES='Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()
# Month annotation index only identifies panels, March Pisces through December Sagittarius.
SIGNS={3:'Pisces',**{i+4:n for i,n in enumerate(NAMES[:9])}}
SIZES={3:(19,10,1),4:(10,5,10,5),5:(10,5,10,5),6:(5,16,9),7:(12,11,7),
       8:(18,12),9:(18,12),10:(20,10),11:(4,16,10),12:(4,16,10)}
ASTRA='SJMOVHL'
NOM='Saturne Jupiter Mars Soleil Vénus Mercure Lune'.split()
HOUSES='MVHLOHVMJSSJ'
# From Robbins I.20-21, online edition on LacusCurtius. Symbols are local IDs.
EGYPT="""J6 V6 H8 M5 S5
V8 H6 J8 S5 M3
H6 J6 V5 M7 S6
M7 V6 H6 J7 S4
J6 V5 S7 H6 M6
H7 V10 J4 M7 S2
S6 H8 J7 V7 M2
M7 V4 H8 J5 S6
J12 V5 H4 S5 M4
H7 J7 V8 S4 M4
H7 V6 J7 M5 S5
V12 J4 H3 M9 S2"""
PTOL="""J6 V8 H7 M5 S4
V8 H7 J7 S2 M6
H7 J6 V7 M6 S4
M6 J7 H7 V7 S3
J6 H7 S6 V6 M5
H7 V6 J5 S6 M6
S6 V5 H5 J8 S6
M6 V7 J8 H6 S3
J8 V6 H5 S6 M5
V6 H6 J7 S6 M5
S6 H6 V8 J5 M5
V8 J6 H6 M5 S5"""
REF={'S':57,'J':79,'M':66,'V':82,'H':76}
GAP='f72r2.19+'
FILES={'ZL':'ZL3b-n.txt','IT':'IT2a-n.txt'}
LOCK='82c716f14e8c7d5775c5d941239eb7e6c8000c84925b8af647595f606efcaba9'


def read(p):
    with p.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def dump(p,x):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf8')


def save(p,rows):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def seq(s):
    assert len(s.split())==5
    x=''.join(t[0]*int(t[1:]) for t in s.split())
    assert len(x)==30
    return x


def tables():
    fixed=PTOL.replace('S6 V5 H5 J8 S6','S6 V5 H5 J8 M6')
    banks={k:[seq(t) for t in s.splitlines()] for k,s in
           [('Egypt',EGYPT),('Ptolemy',PTOL),('LibraM',fixed)]}
    banks['faces']=[''.join(ASTRA[(2+i*3+j//10)%7] for j in range(30)) for i in range(12)]
    banks['one']=[''.join(ASTRA[(ASTRA.index(start)+j)%7] for j in range(30)) for start in HOUSES]
    for v in banks.values():
        assert len(v)==12 and all(len(x)==30 and set(x)<=set(ASTRA) for x in v)
    return banks


def active():
    return {k:{s:v[NAMES.index(name)] for s,name in SIGNS.items()} for k,v in tables().items()}


def read_blocks():
    p=CAL/'04-lectures/align.csv'
    assert sha(p)==LOCK
    rows=read(p)
    assert len(rows)==299==len(set(r['locus'] for r in rows))
    src={}
    gold=json.loads((HERE.parent/'2026-12-14-rotation-des-signes/resultats/02-lignes/inputs.json').read_text())
    for k,f in FILES.items():
        assert sha(DATA/f)==gold[f]
        src[k]=(DATA/f).read_text(encoding='latin1').splitlines()
    by=defaultdict(list)
    emit=[]
    classes={}
    for r in rows:
        m=int(r['month'])
        q=r['locus']
        for ed,lines in src.items():
            a=lines[int(r[ed+'_line'])-1]
            g=re.fullmatch(r'<(f\w+\.\d+),([&@])Lz>\s*(?:<!\d\d:\d\d>)?(.*)',a)
            assert g[1]==q and g[3].strip()==r[ed],q
            if ed=='ZL' and g[2]=='@':
                by[m].append([])
        by[m][-1].append(q)
        x={ed:r[ed] if re.fullmatch(r'[a-z]+(\.[a-z]+)*',r[ed]) else '' for ed in FILES}
        x['GC']=r['only_gc']
        x['two']=x['ZL'] if x['IT']==x['ZL'] else ''
        x['three']=x['two']+'|'+x['GC'] if x['two'] and x['GC'] else ''
        assert x['two']==r['two'] and x['three']==r['three']
        classes[q]=x
        if q=='f72r2.19':
            by[m][-1].append(GAP)
            classes[GAP]=dict.fromkeys(x,'')
    assert {s:tuple(map(len,g)) for s,g in by.items()}==SIZES
    assert len(classes)==300
    for m,blocks in by.items():
        for i,b in enumerate(blocks):
            for j,q in enumerate(b):
                emit.append(dict(month=m,sign=SIGNS[m],block=i+1,rank=j+1,locus=q,**classes[q]))
    return dict(by),classes,emit


def keep(groups):
    counts=Counter(x for x in groups.values() if x)
    return {q:x for q,x in groups.items() if x and counts[x]>1}


def chosen(classes,edition):
    return keep({q:v[edition] for q,v in classes.items()})


def run():
    dst=OUT/'01-tables'
    degrees=[]
    totals={}
    for name,book in tables().items():
        tot=dict(Counter(''.join(book)))
        totals[name]=tot
        for n,rule in zip(NAMES,book):
            for i,p in enumerate(rule,1):
                degrees.append(dict(table=name,sign=n,degree=i,planet=p,name=NOM[ASTRA.index(p)]))
    print(totals,REF)
    save(dst/'degrees.csv',degrees)
    dump(dst/'totals.json',dict(calculated=totals,note119=REF))
    blocks,classes,emit=read_blocks()
    save(dst/'blocks.csv',emit)
    info={}
    for ed in classes[GAP]:
        x=chosen(classes,ed)
        nonempty=sum(bool(v[ed]) for v in classes.values())
        z=Counter(Counter(x.values()).values())
        info[ed]=dict(known=nonempty,repeated=len(set(x.values())),uses=len(x),multiplicity=z)
    print(info)
    dump(dst/'dimensions.json',info)


if __name__=='__main__':
    run()
