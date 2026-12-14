"""Fix letter coordinates, use no intensities. See CREDITS.md for the Allen map."""
from pathlib import Path
import sys,os,zipfile,csv,io,re,hashlib,functools,itertools,random,json
from collections import Counter,defaultdict
if not __debug__:
    raise RuntimeError("Use Python with assertions")
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
STUDIES=HERE.parent
sys.path[:0]=[str(STUDIES/'2026-12-14-gestes-du-scribe'),str(STUDIES/'2026-12-12-initiales-masquees/src')]
import data89 as a
from corpus import read_ivt
GC=Path(os.environ["PLACE_91"])
FIRST=OUT/'01-signes'
DI={'chol':'1oe','chor':'1oy','chocthy':'1oK9','cholo':'1oeo',
    'chody':'1o89','chodaiin':'1o8am','chom':'1op'}
N={'chody','chodaiin','chom'}
UNKNOWN={'f90r1','f90r2','f90v1','f90v2'}
CAL={f'f{i}{s}' for i in range(4,9) for s in ('r','v')}
TR=('ZL-char','IT-char','GC')
SEED=1191412
read=a.read


def write(path,table):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(table)


def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n',encoding='utf8')


def save_sources(pages):
    rows=[]
    for p in sorted(pages):
        u=a.register()[0][p]
        rows.append(dict(page=p,file=a.fileof(p),**u))
    write(FIRST/'pages.csv',rows)


def runes():
    letters=defaultdict(dict)
    with zipfile.ZipFile(io.BytesIO(a.checked(a.SOURCES/'allen-glyph-map.zip'))) as z:
        for r in csv.DictReader(io.TextIOWrapper(z.open('glyph-map/letters.tsv')),delimiter='\t'):
            if r['eva'] in ('c','h'):
                letters[r['word_id']][int(r['letter'])]=r
    return letters


def geometry(k,position,letters,custom):
    if k in custom:
        m=custom[k]
        x,z,y,v=map(int,[m['x0'],m['x1'],m['y0'],m['y1']])
        page=m['page']
        trust='manual'
    else:
        if k not in letters or not all(i in letters[k] for i in (position,position+1)):
            return None
        L=letters[k][position]
        R=letters[k][position+1]
        assert L['eva']+R['eva']=='ch' and L['image']==R['image']
        x,z=int(L['x0']),int(R['x1'])
        y,v=min(int(L['y0']),int(R['y0'])),max(int(L['y1']),int(R['y1']))
        page=L['image']
        trust=L['trust']
    use=36<=z-x<=85 and 15<=v-y<=41
    a0=a.register()[0][page]
    return dict(photo=page,x=x,y=y,right=z,bottom=v,width=z-x,height=v-y,trust=trust,geometry=int(use),
                detail=a0['url'].replace('/full/full/',f'/{x-5},{y-7},{z-x+10},{v-y+14}/full/'))


def targets():
    data={}
    for tr in TR:
        lines,_=read_ivt(tr,GC)
        data[tr]={l.loc:l for l in lines}
    return data


def permitted(l):
    return (l.section,l.group,l.hand)==('H','A','1') and l.sheet[0]!='A'


def sites():
    data=targets()
    reg,words=a.register()
    custom={r['location']:r for r in read(HERE/'cadres.csv')}
    letters=runes()
    codes=set(DI.values())
    assert len(codes)==len(DI)
    rows=[];counts=Counter()
    def record(study,loc,k,expect,cat,pos=1,fail=''):
        l=data['ZL-char'][loc]
        marked=geometry(k,pos,letters,custom)
        if not marked:
            fail=fail or 'no_map'
        else:
            if not marked['geometry']:
                fail=fail or 'geometry'
            if k not in custom and words[k]['eva']!=expect:
                fail=fail or 'different_token'
        if fail:
            counts[study+'_'+fail]+=1
        else:
            counts[study+'_ok']+=1
        row=dict(study=study,id=k,loc=loc,page=l.page,sheet=l.sheet,eva=expect,
                 label=cat,letter=pos,exclusion=fail)
        row.update(marked or {})
        rows.append(row)
    for t in read(HERE/'attestations.csv'):
        if t['use']=='yes':
            k=t['location']
            record('source',k.split('.w')[0],k,t['group'],t['category'],int(t['from_char']))
    for k,v in sorted(words.items()):
        loc=k.split('.w')[0]
        if v['image'] in CAL and loc in data[TR[0]] and v['eva'].startswith('ch'):
            record('cal',loc,k,v['eva'],'')
    compare=[]
    for loc,L in data[TR[0]].items():
        if not permitted(L):
            continue
        rows3=[data[t].get(loc) for t in TR]
        signatures=[]
        positions=[]
        for i,l in enumerate(rows3):
            d=codes if i==2 else DI
            c=[(j+1,u)for j,u in enumerate(l.words) if u in d] if l else []
            positions.append(c)
            signatures.append(' '.join(u if i==2 else DI[u] for j,u in c))
        if not any(signatures):
            counts['no_target_lines']+=1
            continue
        if L.page in UNKNOWN:
            fail='unavailable'
        elif not all(l and permitted(l) and l.sheet==L.sheet for l in rows3):
            fail='meta'
        elif len(set(signatures))>1:
            fail='different_sequence'
        else:
            fail=''
        compare.append(dict(line=loc,page=L.page,ZL=signatures[0],IT=signatures[1],GC=signatures[2],exclusion=fail))
        for j,w in positions[0]:
            record('transfer',loc,f'{loc}.w{j}',w,('n' if w in N else 'm'),1,fail)
    assert len(rows)==len(set(r['id'] for r in rows))
    save_sources(set(r['photo']for r in rows if not r['exclusion']))
    dump(FIRST/'counts.json',counts)
    write(FIRST/'alignment.csv',compare)
    write(FIRST/'sites.csv',rows)
    print(counts)
    print('Examples missing or irregular',[(r['id'],r['exclusion']) for r in rows if r['study']=='source' and r['exclusion']])
    return rows


def collect(rows):
    lookup={r['id']:r for r in rows if not r['exclusion']}
    links=[]
    def add(test,r,s):
        links.append(dict(test=test,num=len(links)+1,sheet=r['sheet'],page=r['page'],line=int(r['loc']==s['loc']),
                          manual=int('manual' in (r['trust'],s['trust'])),A=r['id'],B=s['id'],a=r['eva'],b=s['eva']))
    for loc in sorted(set(r['loc'] for r in lookup.values() if r['study']!='transfer')):
        a=sorted((r for r in lookup.values() if r['loc']==loc),key=lambda r:r['x'])
        if a[0]['study']=='cal':
            for r,s in zip(a[::2],a[1::2]):
                add('cal',r,s)
        else:
            for r,s in itertools.product(a,repeat=2):
                if r['label']=='n' and s['label']=='m':
                    add('source',r,s)
    for condition in ('transfer','foil'):
        for page in sorted(set(r['page'] for r in lookup.values() if r['study']=='transfer')):
            a=[r for r in lookup.values() if r['page']==page]
            def order(t):
                r,s=t
                return r['loc']!=s['loc'],abs((r['bottom']+r['y'])-(s['bottom']+s['y'])),abs((r['right']+r['x'])-(s['right']+s['x'])),r['id'],s['id']
            def ok(r,s):
                return (r['label']=='n' and s['label']=='m')if condition=='transfer' else (r['eva']=='chor' and s['eva']=='chol')
            pairs=[(r,s) for r,s in itertools.product(a,repeat=2) if ok(r,s)]
            used=set()
            for r,s in sorted(pairs,key=order):
                if r['id'] in used or s['id'] in used:
                    continue
                add(condition,r,s)
                used.update([r['id'],s['id']])
    for test in ('cal','source','transfer','foil'):
        x=[r for r in links if r['test']==test]
        print(test,len(x),len({r['sheet']for r in x}),sum(r['line'] for r in x),Counter(r['a']for r in x) if test!='cal' else '')
    write(FIRST/'pairs.csv',links)
    return links


def blind(links):
    keys=[]
    for stage,allowed in [('C',('cal',)),('R',('source','transfer','foil'))]:
        for seq,name in enumerate('JKL'):
            rng=random.Random(SEED+ord(stage)*99+seq)
            eligible=[r for r in links if r['test'] in allowed]
            rng.shuffle(eligible)
            for j,d in enumerate(eligible,1):
                left=rng.choice('AB')
                keys.append(dict(stage=stage,batch=name,index=j,num=d['num'],left=left))
    write(FIRST/'key.csv',keys)


if __name__=='__main__':
    blind(collect(sites()))
