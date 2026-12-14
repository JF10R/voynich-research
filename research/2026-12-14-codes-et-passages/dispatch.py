"""Prepare anonymous 64-slot patterns, evaluate the 32-position suffix separately."""
from engine import *
import argparse
from dataclasses import dataclass

PINS=load(HERE.parent/'2026-12-12-initiales-masquees/resultats/01-inventaire/split.json')['sources']
PROSE={'ZL':'ZL3b-n.txt','IT':'IT2a-n.txt'}
TIMM=ROOT/'voynich_phase6/data/timm_generated_text.txt'


@dataclass(frozen=True)
class Row:
    page:str
    group:str
    locus:str
    num:int
    line:int
    raw:str

    def fields(self,policy):
        text=re.sub(r'<[!@][^>]*>|<[%$]>','',self.raw)
        text=re.sub(r'\[[^\]]*\]|\{[^}]*\}','?',text).strip()
        if policy=='join':
            text=text.replace(',','')
        parts=re.split(r'(\.|,|<[~-]>)',text)
        assert all(x for x in parts[::2]),(self,parts)
        return tuple(t if re.fullmatch('[a-z]+',t) else None for t in parts[::2]),tuple(parts[1::2])


def prose(edition):
    path=SOURCE/PROSE[edition]
    assert digest(path.read_bytes())==PINS[path.name]
    rows=[]
    p=None
    for n,line in enumerate(path.read_text(encoding='latin1').splitlines(),1):
        if (m:=re.fullmatch(r'<(f\w+)>\s+<!(.*)>',line)):
            info=dict(re.findall(r'\$(\w)=(\w+)',m[2]))
            p=m[1]
        elif line.startswith('<f') and ',!P0>' not in line and 'P0>' in line:
            m=re.fullmatch(r'<(f\w+)\.(\d+),.P0>\s*(.*)',line)
            assert m and m[1]==p,(n,line)
            rows.append(Row(p,info.get('L','?'),p+'.'+m[2],int(m[2]),n,m[3]))
    assert len(set(r.locus for r in rows))==len(rows)
    return rows


def blocks(ed,policy):
    if ed=='Timm':
        assert digest(TIMM.read_bytes())==PINS[TIMM.name]
        data=[(i,row) for i,row in enumerate(TIMM.read_text(encoding='utf8').splitlines(),1)
              if row.strip() and not row.startswith('#')]
        assert len(data)==1200
        for j in range(0,len(data),29):
            yield ('T'+str(j//29+1),'T',[(word,f'{n}.{z+1}',n)
                        for n,row in data[j:j+29] for z,word in enumerate(row.split())])
    else:
        run=[]
        last=None
        for r in prose(ed):
            if last and (r.page!=last.page or r.num!=last.num+1):
                yield last.page,last.group,run
                run=[]
            words,_=r.fields(policy)
            run.extend((w,r.locus+':'+str(z+1),r.line) for z,w in enumerate(words))
            last=r
        if run:
            yield last.page,last.group,run


def windows(ed,policy,summary):
    for bid,(page,cls,items) in enumerate(blocks(ed,policy)):
        n=len(items)
        choices=sorted(set(range(0,n-SIZE+1,16))|({n-SIZE} if n>=SIZE else set()))
        summary.append(dict(edition=ed,policy=policy,run=bid,page=page,cls=cls,slots=n,
                            masked=sum(1 for x in items if not x[0]),all_starts=max(0,n-SIZE+1),
                            per_direction=len(choices)))
        for direction,views in [('direct',items),('reverse',items[::-1])]:
            for beg in choices:
                span=views[beg:beg+SIZE]
                units=anonymise([v[0] for v in span])
                yield dict(edition=ed,policy=policy,run=bid,page=page,cls=cls,direction=direction,
                           start=beg,first=span[0][1],last_fit=span[63][1],last=span[-1][1],
                           unknown=units.count(0),signature=digest(bytes(units))),units


def queries(group):
    runs=[]
    tasks=[]
    if group=='timm':
        tasks.extend(windows('Timm','split',runs))
    else:
        for ed in PROSE:
            for policy in ('split','join'):
                tasks.extend(windows(ed,policy,runs))
    return tasks,runs


def scan(work,group):
    ctrl=load(OUT/'02-tests/calibration.json')
    assert ctrl['0']['qualified'] and not ctrl['1']['qualified']
    if group=='manuscript':
        assert (OUT/'03-timm/predictions.csv').exists()
    out=OUT/('03-timm' if group=='timm' else '04-manuscrit')
    bank=Bank(work)
    tasks,runs=queries(group)
    save(out/'runs.csv',runs,'edition policy run page cls slots masked all_starts per_direction')
    # Search all eligible prefixes. The scanner has no access to the other 32.
    inputs=[(0,s) for tags,s in tasks]
    rows=[dict(**tags,**r) for (tags,s),r in zip(tasks,evaluate_batch(bank,group,inputs),strict=True)]
    save(out/'predictions.csv',rows,'edition policy run page cls direction start first last_fit last unknown signature '+COLUMNS)
    output=[]
    keys=['edition','policy','direction']
    clist=['low_information','no_match','ambiguous','few','wrong','conflict','success']
    for key in sorted({tuple(r[k] for k in keys) for r in rows}):
        group_rows=[r for r in rows if tuple(r[k] for k in keys)==key]
        c=Counter(r['status'] for r in group_rows)
        eligible_rows=[r for r in group_rows if r['passed_fit']]
        output.append(dict(zip(keys,key))|dict(windows=len(group_rows),
            prefixes=len(eligible_rows),distinct=len({tuple(constraints(tasks[r['id']][1][:CUT]))
                                                         for r in eligible_rows}),
            room=sum(r['predictable']>=6 and r['forms']>=3 for r in eligible_rows),
            starts=sum(r['matches'] for r in eligible_rows),
            **{f:c[f] for f in clist}))
    save(out/'summary.csv',output,'edition policy direction windows prefixes distinct room starts '+' '.join(clist))
    print(len(tasks),'windows,',sum(r['passed_fit'] for r in rows),'eligible,',
          sum(r['passage'] for r in rows),'full hits')


if __name__=='__main__':
    work=Path(sys.argv[1])
    assert sys.argv[2] in ['timm','manuscript']
    scan(work,sys.argv[2])
