"""Link primary centres, ZL comments, IT lines and the coordinates of the first three groups."""
from contrast import *
from statistics import median
SRC=HERE.parent/'2026-12-14-rouge-et-lune/resultats'
SPLIT=HERE.parent/'2026-12-12-initiales-masquees/resultats/01-inventaire/split.json'
CENTRES=SRC/'03-centres/centres.csv'
LEY=EXTERNAL/'allen-glyph-map.zip'
DST=OUT/'02-liens'
PINS={SPLIT:'95ca26b3da049277cfca7414cc985ad8c755b6e26a99fd1f0bf9ec4b5c9b5f12',
      CENTRES:'5ea9e59c6e74146d2a1f694bbbfd229c4a9661ea747d95601a886054cf5e08a1',
      LEY:'d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'}
TEXT={'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
      'IT':('IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}


def coords(pages):
    z=zipfile.ZipFile(LEY)
    def records(t):
        return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+t+'.tsv')),delimiter='\t')
    source={r['image']:r for r in records('pages')}
    origins={r['page']:r for r in read(SRC/'01-sources/images.csv')}
    assert set(pages)==set(origins)
    for f in pages:
        assert all(source[f][s]==origins[f][s] for s in ('sha256','height','width'))
    first=defaultdict(lambda:defaultdict(dict))
    for r in records('words'):
        if r['page'] not in pages or int(r['word'])>3 or r['image']!=r['page']:
            continue
        if not r['box_y0'] or not r['box_y1']:
            continue
        c=(int(r['box_y0'])+int(r['box_y1']))/2
        first[r['page']][r['locus']][int(r['word'])]=c
    return {f:{k:median(v.values()) for k,v in p.items() if set(v)=={1,2,3}}
               for f,p in first.items()}


def opening(s):
    s=re.sub(r'<%>|<\$>|<@\w=[\w@]+>','',s.strip())
    s=re.sub('<![^>]*>','?',s)
    words=[]
    for field in re.split('[.,]',s):
        if not re.fullmatch('[a-z]+',field):
            break
        words.append(field)
        if len(words)==4:
            break
    return ' '.join(words)


def read_ed(ed,pages,assign):
    fn,h=TEXT[ed]
    p=HOME/'voynich_20261028/data'/fn
    assert sha(p)==h
    lines={}
    for j,row in enumerate(p.read_text(encoding='latin1').splitlines(),1):
        if (m:=re.match(r'^<(f\w+)>\s+<!(.*)>',row)):
            page=m[1]
            if page in pages:
                flags=dict(re.findall(r'\$(\w)=(\w+)',m[2]))
                hand=flags.get('H','?')
                assert flags['Q']+flags['B']==assign[page[:-1]]
            continue
        if not (m:=re.fullmatch(r'<(f\w+)\.(\d+),(.)(P\w)>\s*(.*)',row)) or m[1] not in pages:
            continue
        f,k,align,kind,text=m.groups()
        assert f==page
        key=f+'.'+k
        if (h:=re.search(r'<@H=(\w|@)>',text)):
            hand=h[1]
        assert key not in lines
        lines[key]=dict(source=j,hand=hand,family=kind,starts=int('<%>' in text),words=opening(text))
    return lines


def assemble():
    for f,h in PINS.items():
        assert sha(f)==h
    rows=read(CENTRES)
    pages=sorted({x['page'] for x in rows})
    assign=json.loads(SPLIT.read_text())['folio_to_sheet']
    ys=coords(pages)
    eds={name:read_ed(name,pages,assign) for name in TEXT}
    assert set(eds['ZL'])-set(eds['IT'])=={'f106r.29'} and not set(eds['IT'])-set(eds['ZL'])
    ranked=Counter()
    links=[]
    for row in rows:
        f=row['page']
        colour=row['visual']
        if colour=='?':
            assert f=='f106r' and row['rank']=='3'
            continue
        ranked[f]+=1
        key=row['zl_next']
        if not key:
            assert f=='f107v' and row['rank']=='15'
            key='f107v.45'
        assert key.startswith(f+'.')
        y=int(row['y'])
        dd=sorted((abs(y-v),k) for k,v in ys[f].items())
        match=int(key in ys[f] and abs(y-ys[f][key])==dd[0][0] and dd[0][0]!=dd[1][0])
        info=dict(page=f,block=int(assign[f[:-1]][1:]),rank=ranked[f],raw=int(row['rank']),colour=colour,
                  x=row['x'],y=y,locus=key,text_y=ys[f].get(key,''),nearest=dd[0][1],gap=dd[0][0],matches=match)
        for name,table in eds.items():
            content=table.get(key,dict(source='',hand='',family='',starts='',words=''))
            info.update({name+'_'+col:val for col,val in content.items()})
        links.append(info)
    assert len(links)==323 and len(set(x['locus'] for x in links))==323
    return links


def inventory():
    rows=assemble()
    save(DST/'stars.csv',rows)
    print('links',len(rows),'complete',sum(bool(r['text_y']) for r in rows),
          'match',sum(x['matches'] for x in rows))
    print('starts',sum(x['ZL_starts']==1 for x in rows),'hands',Counter(x['ZL_hand'] for x in rows))
    for ed in ('ZL','IT'):
        print(ed,Counter(len(x[ed+'_words'].split()) for x in rows),
              Counter(x[ed+'_family'] for x in rows))
    print('discrepancies',[(x['locus'],x['nearest']) for x in rows if not x['matches']][:10])


if __name__=='__main__':
    inventory()
