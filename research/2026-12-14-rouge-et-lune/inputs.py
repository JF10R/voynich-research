"""Pin scans, longitudinal positions and ZL comments, without conflating colour and shape."""
import os,math,hashlib,random,csv,itertools,json,re
from collections import Counter,defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
ROOT=HERE.parents[1]
PHOTOS=HERE.parent/'2026-12-14-trous-du-parchemin/resultats/02-observe/sources.csv'
LAST=HERE.parent/'2026-12-14-gestes-du-scribe/resultats/02-inventaire/pages.csv'
ZL=ROOT/'voynich_20261028/data/ZL3b-n.txt'
LUNAR=(3,6,8,11,14,17,19)
CLAIM=(1,4,6,9,12,14,17)
if not __debug__:
    raise RuntimeError('Run with assertions enabled')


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


def sources():
    assert sha(PHOTOS)=='1ef2c210c79b575c80bff539829e3aa9659c271a7f6cd1dcd9149cb7746dada7'
    sources_=read(PHOTOS)
    assert len(sources_)==22
    r=next(r for r in read(LAST) if r['page']=='f116r')
    assert r['sha256']=='4451503bbcbf9f9ab541c65c630bd37bfb06991c708abf29b2ad184ee09ac20c'
    r['oid']=r.pop('file').split('.')[0]
    sources_.append(r)
    assert [int(x['oid']) for x in sources_]==list(range(1006254,1006277))
    return {r['page']:r for r in sources_}


def editions():
    assert sha(ZL)=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
    pages=sources()
    data=defaultdict(list)
    raw=ZL.read_text(encoding='latin1').splitlines()
    current=''
    counts=Counter()
    for i,row in enumerate(raw,1):
        if m:=re.match(r'<(f\w+)>',row):
            current=m[1]
        if current not in pages:
            continue
        if m:=re.match(r'# (Lightish|Light|Dark|Darkish) star(.*)',row):
            n=len(data[current])+1
            field=m[2]
            extra=None
            for j in range(i,len(raw)):
                if raw[j].startswith('<f'):
                    extra=re.match(r'<(f\w+\.\d+),(.)(\w\w)>',raw[j])
                    break
            assert extra
            data[current].append(dict(page=current,rank=n,source=i,category=m[1],dot=int('dotted' in field),
                       tail=int('tail' in field),question=int('?' in field),next=extra[1],
                       begins=int('<%>' in raw[j]),note=field.strip(' ,')))
        if re.match(r'<(f\w+)\.\d+,.P0>',row) and '<%>' in row:
            counts[current]+=1
    assert sum(map(len,data.values()))==322
    return dict(data),counts


def centres():
    maps={}
    for k in 'abc':
        a=read(HERE/f'lecture_{k}.csv')
        src={}
        for row in a:
            q=(int(row['image']),int(row['rank']))
            tag=row['centre']
            x,y=int(row['x']),int(row['y'])
            src[q]=(x,y,'' if tag=='indéterminé' else int(tag=='R' or tag.startswith('rouge')))
        maps[k]=src
    assert maps['a'].keys()==maps['b'].keys() and not maps['a'].keys()&maps['c'].keys()
    assert len(maps['a'])==35 and len(maps['c'])==46
    return maps


def derived():
    loc=OUT/'01-sources'
    src=sources()
    data,counts=editions()
    save(loc/'images.csv',list(src.values()))
    save(loc/'transcription.csv',sum(data.values(),[]))
    maps=centres()
    list_=[]
    by=[]
    for f,v in src.items():
        oid=int(v['oid'])
        seq=data[f]
        manual=0
        for j,r in enumerate(seq,1):
            q=oid,j
            if q not in maps['a'] and q not in maps['c']:
                continue
            x,y,red=(maps['a']|maps['c'])[q]
            manual+=1
            d=''
            other=''
            if q in maps['b']:
                tx,ty,other=maps['b'][q]
                d=round(math.hypot(tx-x,ty-y),2)
            list_.append(dict(page=f,rank=j,category=r['category'],dot=r['dot'],main=red,other=other,distance=d))
        by.append(dict(page=f,oid=oid,slots=len(seq),beginnings=counts[f],dark=sum(r['category'].startswith('D') for r in seq),
                   dots=sum(r['dot'] for r in seq),manual=manual))
    assert len(list_)==81
    save(loc/'agreement.csv',list_)
    save(loc/'coverage.csv',by)
    print('total',sum(len(v) for v in data.values()),'starts',sum(counts.values()),
          'agreement',sum(r['main']==r['other'] for r in list_), 'max',max(r['distance'] for r in list_ if r['distance']!=''))


if __name__=='__main__':
    derived()
