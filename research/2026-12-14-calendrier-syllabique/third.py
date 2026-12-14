"""Post-result robustness to changing equality classes, with a separate exact search."""
from panels import *
import os
OUT4=OUT/'04-lectures'
FOLDER=Path(os.environ['CAL105'])
FIRST='f73v.25'
SECOND='f73v.6'


def align():
    path=Path(os.environ['PLACE_91'])/'GC2a-n.txt'
    dc=next(r for r in table(HERE.parent/'2026-12-14-alphabet-de-ligne'/'SOURCES.csv') if r['path']==path.name)
    assert sha(path.read_bytes())==dc['sha256']
    rows=read()
    extra={}
    for i,line in enumerate(path.read_text('latin1').splitlines(),1):
        m=re.fullmatch(r'<(f\w+\.\d+),[@&]Lz>\s*(.*)',line)
        if m:
            assert m[1] not in extra
            extra[m[1]]=i,m[2].strip()
    assert len(extra)==len(rows)==299
    for r in rows:
        r['GC_line'],r['GC']=extra[r['locus']]
        s=joint(r,'joint','literal')
        r['two']=s or ''
        t=r['GC']
        r['only_gc']=t if re.fullmatch(r'[a-zA-Z0-9]+(\.[a-zA-Z0-9]+)*',t) else ''
        r['three']=s+'|'+t if s and r['only_gc'] else ''
    assert len({r['locus'] for r in rows})==len(rows)
    save(OUT4/'align.csv',rows,'locus month clock ZL_line IT_line ZL IT GC_line GC two only_gc three')
    return rows,dc


def pattern(rows,mode='two',loose=()):
    return [(r['locus'],r['month'],(r[mode] if r['locus'] not in loose else '') or '#'+r['locus']) for r in rows]


def shapes(seq):
    demand=defaultdict(list)
    for loc,m,w in seq:
        demand[w].append(m)
    return {w:tuple(sorted(months)) for w,months in demand.items() if len(months)>1}


class Check:
    # Independent of the Z3 and symmetry mechanisms in capacity.py.
    def __init__(self,bank):
        self.cells={(m,d+1):s for m,lst in bank.items() for d,s in enumerate(lst)}
        self.limit=Counter((s,m) for (m,d),s in self.cells.items())
        self.units=sorted(set(self.cells.values()))
        self.memo={}

    def options(self,months):
        if months not in self.memo:
            req=Counter(months)
            self.memo[months]=tuple(s for s in self.units if all(self.limit[s,m]>=n for m,n in req.items()))
        return self.memo[months]

    def solve(self,req,fixed=None):
        possible={w:self.options(ms) for w,ms in req.items()}
        if fixed is not None:
            w,u=fixed
            assert u in possible[w]
            possible[w]=[u]
        order=sorted(req,key=lambda w:(len(possible[w]),-len(req[w]),w))
        tokens=Counter()
        choice={}
        def place(j):
            if j==len(order):
                return True
            w=order[j]
            for u in possible[w]:
                days=[(u,m) for m in req[w]]
                tokens.update(days)
                if all(tokens[k]<=self.limit[k] for k in days):
                    choice[w]=u
                    if place(j+1):
                        return True
                tokens.subtract(days)
            return False
        if place(0):
            return choice
        return None

    def minimal(self,req):
        for k in range(1,len(req)+1):
            bad=[sub for sub in itertools.combinations(sorted(req),k)
                 if self.solve({w:req[w] for w in sub}) is None]
            if bad:
                return bad
        raise ValueError

    def verify(self,seq,choice):
        # Fresh labels may absorb remaining slots without a known reading.
        left=self.cells.copy()
        used={}
        for loc,m,w in sorted(seq,key=lambda z:z[-1] not in choice):
            d=next(d for (k,d),s in left.items() if m==k and (w not in choice or s==choice[w]))
            used[loc]=(m,d,left.pop((m,d)))
        assert len(used)==len(seq)
        mapping={}
        for loc,m,w in seq:
            k,d,s=used[loc]
            assert m==k and self.cells[k,d]==s==mapping.setdefault(w,s)
        return used


def summary(rows,book,bank,c):
    totals=[]
    options=[]
    slots=[]
    small=[]
    for mode,loose in [('two',()),('two',(FIRST,)),('two',(SECOND,)),('two',(FIRST,SECOND)),
                       ('only_gc',()),('three',())]:
        params=dict(book=book,reading=mode,free=' '.join(loose))
        seq=pattern(rows,mode,loose)
        req=shapes(seq)
        labels=defaultdict(list)
        for loc,m,w in seq:
            labels[m].append(w)
        known=sum(not w.startswith('#') for loc,m,w in seq)
        state,dom,cert=decide(labels,bank)
        choice=c.solve(req)
        assert (choice is not None)==(state=='ok')
        assert {k:sorted(x) for k,x in dom.items()}=={w:list(c.options(ms)) for w,ms in req.items()}
        possible={}
        if choice is not None:
            possible={w:[s for s in c.options(ms) if c.solve(req,(w,s)) is not None] for w,ms in req.items()}
            assignment=c.verify(seq,choice)
            for loc,m,w in seq:
                k,d,s=assignment[loc]
                slots.append(dict(**params,locus=loc,code=w,month=k,day=d,unit=s))
        else:
            for sub in c.minimal(req):
                small.append(dict(**params,groups=' '.join(sub),count=len(sub)))
        for w,ms in sorted(req.items()):
            ids=c.options(ms)
            dates=' '.join(f'{s}@{m}-{d}' for (m,d),s in c.cells.items() if m in ms and s in ids)
            options.append(dict(**params,code=w,where=' '.join(loc for loc,m,t in seq if t==w),
                                months=' '.join(map(str,ms)),individual=' '.join(map(str,ids)),dates=dates,
                                global_ids=' '.join(map(str,possible.get(w,[])))))
        totals.append(dict(**params,known=known,types=len(req),tied=sum(map(len,req.values())),
                           decision=state,forced=sum(len(s)==1 for s in possible.values()) if possible else ''))
        print(totals[-1],flush=True)
    return totals,options,slots,small


def repairs(c,rows,book):
    req=shapes(pattern(rows))
    locs=sorted(loc for loc,m,w in pattern(rows) if w in req)
    for k in range(1,len(locs)+1):
        count=0
        for loose in itertools.combinations(locs,k):
            seq=pattern(rows,'two',loose)
            val=c.solve(shapes(seq))
            if val is not None:
                c.verify(seq,val)
                count+=1
                yield dict(book=book,count=k,free=' '.join(loose))
        if count:
            print(book,k,count,flush=True)
            return


def scramble(c,rows,book,mode):
    gen=random.Random(105013)
    seq=pattern(rows,mode)
    values=[w for loc,m,w in seq]
    tally=Counter()
    for trial in range(2000):
        gen.shuffle(values)
        look=[(loc,m,w) for (loc,m,_),w in zip(seq,values,strict=True)]
        req=shapes(look)
        if any(not c.options(ms) for ms in req.values()):
            tally['single']+=1
        else:
            sol=c.solve(req)
            if sol is not None:
                tally['ok']+=1
                c.verify(look,sol)
            else:
                tally['joint']+=1
    return dict(book=book,reading=mode,draws=sum(tally.values()),**{k:tally[k] for k in ('ok','single','joint')})


def main():
    rows,dc=align()
    outputs=[[],[],[],[]]
    fix=[]
    freq=[]
    for book,bank in read_ids().items():
        c=Check(bank)
        for a,b in zip(outputs,summary(rows,book,bank,c),strict=True):
            a.extend(b)
        fix.extend(repairs(c,rows,book))
        for mode in ['two','three']:
            freq.append(scramble(c,rows,book,mode))
            print(freq[-1],flush=True)
    keys='book reading free '
    for data,(name,col) in zip(outputs,[
            ('summary','known types tied decision forced'),('options','code where months individual dates global_ids'),
            ('examples','locus code month day unit'),('conflicts','groups count')],strict=True):
        save(OUT4/(name+'.csv'),data,keys+col)
    save(OUT4/'repairs.csv',fix,'book count free')
    save(OUT4/'reassigned.csv',freq,'book reading draws ok single joint')
    digests={4:'2552b2eafb7948d182e52ec49e96a5d92a774917924aea594fb1ac3af3bfcdc5',
             6:'5bc8e07dbd61cc1f218cfc4449cd527be118aa7884878ec4c8e568e9c2d89bad',
             7:'4227e5261bb5986e605ddb4f58fa1526640955d778c06916a1c34734bb431141'}
    refs=[{k:dc[k] for k in ['path','sha256','url']}]
    for i,digest in digests.items():
        oid=str(1006200+i)
        fname=oid+'.jpg'
        assert sha((FOLDER/fname).read_bytes())==digest
        refs.append(dict(path=fname,sha256=digest,url='https://collections.library.yale.edu/iiif/2/'+oid+'/full/full/0/default.jpg'))
    save(OUT4/'inputs.csv',refs,'path sha256 url')


if __name__=='__main__':
    main()
