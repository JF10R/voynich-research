"""Examine ending windows without inventing signs at uncertain sites."""
from order import *
from dataclasses import dataclass

CORE=HERE.parent/'2026-12-14-rotation-des-signes/resultats/02-lignes/inputs.json'
MAP=HERE.parent/'2026-12-12-initiales-masquees/resultats/01-inventaire/split.json'
PINS=load(CORE)
assert digest(MAP.read_bytes())==PINS['split.json']
PLAN=load(MAP)
LOC=OUT/'03-fins'


@dataclass
class End:
    page:str
    number:int
    line:int
    sheet:str
    hand:str
    part:str
    cls:str
    section:str
    align:str
    start:bool
    end:bool
    window:tuple
    cut:tuple

    @property
    def label(self):
        return self.page+'.'+str(self.number)


def last(text):
    # Until a drawing or an unreadable field. Respect both sorts
    # of written breaks when identifying grouped glyphs.
    text=re.sub(r'<%>|<\$>|<@\w=[\w@]+>','',text)
    text=re.sub(r'<![^>]*>','?',text)
    tail=re.split('<[-~]>',text)[-1].strip()
    fields=re.split('[.,]',tail)
    groups=[]
    for s in reversed(fields):
        if not re.fullmatch('[a-z]+',s):
            break
        groups.append(RUNS.findall(s))
    groups.reverse()
    units=list(itertools.chain.from_iterable(groups))
    before=list(itertools.chain.from_iterable(groups[:-1]))
    if not re.search(r'\.[a-z]+$',tail):
        before=[]
    return tuple(units[-LEN:]),tuple(before[-LEN:])


def read_edition(ed):
    name={'ZL':'ZL3b-n.txt','IT':'IT2a-n.txt'}[ed]
    raw=(ROOT/'voynich_20261028/data'/name).read_bytes()
    assert digest(raw)==PINS[name]
    lines={}
    for i,x in enumerate(raw.decode('latin1').splitlines(),1):
        if (h:=re.fullmatch(r'<(f\w+)>\s+<!(.*)>',x)):
            page=h[1]
            flags=dict(re.findall(r'\$(\w)=(\w+)',h[2]))
            hand=flags.get('H','?')
            continue
        if not x.startswith('<f'):
            continue
        if (m:=re.search(r'<@H=(\w|@)>',x)):
            hand=m[1]
        if not (m:=re.fullmatch(r'<(f\w+)\.(\d+),(.)P0>\s*(.*)',x)):
            continue
        assert m[1]==page
        folio=re.match('f[0-9]+',page)[0]
        cls=flags.get('L','?')
        if cls not in ('A','B'):
            continue
        sheet=flags['Q']+flags['B']
        assert sheet==PLAN['folio_to_sheet'][folio]
        part='fit' if sheet in PLAN['fit'] else 'test'
        assert sheet in PLAN[part]
        text=m[4].strip()
        current=End(page,int(m[2]),i,sheet,hand,part,cls,flags.get('I','?'),m[3],
                    '<%>' in text or m[3] in '@*','<$>' in text,*last(text))
        assert (page,current.number) not in lines
        lines[page,current.number]=current
    assert len(lines)=={'ZL':3850,'IT':3849}[ed]
    return lines


def accept(rows,last,n):
    batch=[]
    for i in range(n):
        if i and batch[-1].start:
            return 'paragraph',[]
        r=rows.get((last.page,last.number-i))
        if r is None:
            return 'interrupted',[]
        if i and r.end:
            return 'paragraph',[]
        if r.align=='=':
            return 'alignment',[]
        if r.hand!=last.hand or not r.hand.isdigit():
            return 'hand',[]
        if len(r.window)!=LEN:
            return ('short_terminal' if not i else 'short_previous'),[]
        batch.append(r)
    return 'kept',batch


def collect():
    checks=[]
    figures=[]
    sets={}
    audit={}
    for ed in ['ZL','IT']:
        rows=read_edition(ed)
        reasons=Counter()
        store={t:{} for t in ['main','before','cut','matched']}
        for r in rows.values():
            if not r.end:
                continue
            code,two=accept(rows,r,2)
            third,three=accept(rows,r,3)
            reasons[code]+=1
            ok=two and all(len(v.cut)==LEN for v in two)
            if two:
                store['main'][r.label]=(r,two[0].window,two[1].window)
                if ok:
                    store['cut'][r.label]=(r,two[0].cut,two[1].cut)
                    store['matched'][r.label]=store['main'][r.label]
            if three:
                store['before'][r.label]=(r,three[1].window,three[2].window)
            checks.append(dict(edition=ed,locus=r.label,source_line=r.line,cls=r.cls,hand=r.hand,section=r.section,
                   sheet=r.sheet,part=r.part,reason=code,prior=third,cut=int(bool(ok))))
        sets[ed]=store
        audit[ed]=dict(entries=len(rows),paragraph_ends=sum(reasons.values()),decision=reasons)
    shared={}
    for k,(r,x,y) in sets['ZL']['main'].items():
        if k not in sets['IT']['main']:
            continue
        w,a,b=sets['IT']['main'][k]
        if (x,y)==(a,b) and r.hand==w.hand and r.cls==w.cls:
            shared[k]=(r,x,y)
    sets['common']=dict(main=shared)
    for edition,sub in sets.items():
        for scheme,bank in sub.items():
            for k,(r,x,y) in bank.items():
                figures.append(dict(edition=edition,scheme=scheme,end=k,sheet=r.sheet,part=r.part,
                         first=' '.join(x),previous=' '.join(y),distinct=len(set(x)),control=len(set(y))))
    save(LOC/'sites.csv',checks)
    save(LOC/'windows.csv',figures)
    dump(LOC/'audit.json',audit)
    return sets


def vectors(bank):
    sheets={'fit':defaultdict(list),'test':defaultdict(list)}
    for q,(r,a,b) in bank.items():
        sheets[r.part][r.sheet].append(pair(a,b))
    return [{k:average(v) for k,v in chunks.items()} for chunks in sheets.values()]


def analyse(sets):
    totals=[]
    by_group=[]
    impact=[]
    distributions=[]
    for ed,all_ in sets.items():
        for mode,bank in all_.items():
            a,b=vectors(bank)
            if not a or not b:
                print(ed,mode,'no data')
                continue
            info,v,x=test(a,b,1090500)
            meta=dict(edition=ed,scheme=mode)
            hold=average(list(b.values()))
            for k,t in sorted(v.items()):
                z=hold.get(k,0.)
                impact.append(dict(**meta,left=k[0],right=k[1],learned=f'{t:.9g}',observed=f'{z:.9g}',
                                   effect=f'{t*z:.9g}'))
            for sheet,value in x.items():
                by_group.append(dict(**meta,sheet=sheet,cases=sum(r.sheet==sheet for r,_,_ in bank.values()),
                            score=f'{value:.9g}'))
            distinct=Counter(len(set(w)) for _,w,_ in bank.values())
            comp=Counter(len(set(z)) for _,_,z in bank.values())
            for n in range(1,LEN+1):
                distributions.append(dict(**meta,distinct=n,ends=distinct[n],previous=comp[n]))
            t=dict(**meta,windows=len(bank),max_unique=max(distinct),
                   mean_types=f'{sum(k*n for k,n in distinct.items())/len(bank):.5g}',
                   mean_prior=f'{sum(k*n for k,n in comp.items())/len(bank):.5g}',
                   required=LEN*len(bank)-sum(k*n for k,n in distinct.items()),**info)
            print(t)
            totals.append(t)
    save(LOC/'decisions.csv',totals)
    save(LOC/'sheets.csv',by_group)
    save(LOC/'pairs.csv',impact)
    save(LOC/'diversity.csv',distributions)


def controls():
    z='.'.join(['che']*8)
    for s in ['','a.[a:b].','a.<?>.','a<->','a<~>','<%>']:
        assert last(s+z+'<$>')[0]==('ch','e')*8
    assert not last(z+',chy')[1]
    assert last(z+'.chy')[1]==('ch','e')*8
    assert last(z+'<->chy')[0]==('ch','y')
    assert last(z+'.ch?y')[0]==()
    assert last('a.ch,eee')[0]==('a','ch','eee')
    a='.'.join(['a']*16)
    assert last(a+'.<@H=1>chey<$>')[1]==('a',)*16


if __name__=='__main__':
    assert load(OUT/'01-temoins/summary.json')['qualified']
    controls()
    analyse(collect())
