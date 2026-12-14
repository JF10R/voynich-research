"""Independent sector union and intersection, with one optional unknown."""
from sectors import *
from controls116 import historical
OUT4=OUT/'04-verification'


def links(variants,model,unknown=False):
    # Tables map a suffix to unordered pairs of different stems.
    sets=[]
    for block in variants:
        tab=defaultdict(set)
        for v in block:
            for i in range(len(v)):
                for j in range(i+1,min(i+3,len(v))):
                    x,y=v[i],v[j]
                    if not x or not y:
                        if not unknown:
                            continue
                        assert bool(x)!=bool(y)
                        x,y=(x or y),'?'
                    if x==y:
                        continue
                    for cut in ((0,) if model=='same' else (0,1,2)):
                        end=x[len(x)-cut:]
                        if y!='?' and not y.endswith(end):
                            continue
                        if model=='agreement' and (len(x)-cut<2 or (y!='?' and len(y)-cut<2)):
                            continue
                        roots=x[:len(x)-cut],y[:len(y)-cut] if y!='?' else '?'
                        tab[end].add(frozenset(roots))
        sets.append(tab)
    return sets


def endings(sets,model):
    if model=='same':
        yield ('',)*4
    else:
        for partner in [1,2,3]:
            u,v=sorted({1,2,3}-{partner})
            for first in sets[0].keys()&sets[partner].keys():
                for second in sets[u].keys()&sets[v].keys():
                    if first!=second:
                        yield tuple(first if k in (0,partner) else second for k in range(4))


def search(variants,model,unknown=False):
    chains=set()
    forced=set()
    sets=links(variants,model,unknown)
    for suffix in endings(sets,model):
        cells=[tab[e] for tab,e in zip(sets,suffix,strict=True)]
        roots=[set().union(*pairs) for pairs in cells]
        # Each boundary needs support on both sides. At a wildcard take only the
        # other sector's possibilities for the missing identity.
        possible=[]
        for i in range(4):
            a,b=roots[i-1],roots[i]
            r=(a if '?' in b else b if '?' in a else a&b)-{'?'}
            possible.append(r)
        for r in product(*possible):
            if len(set(r))!=4:
                continue
            fill=[]
            for k in range(4):
                p,q=r[k],r[(k+1)%4]
                if {p,q} in cells[k]:
                    continue
                if '?' not in roots[k]:
                    break
                opt={word+suffix[k] for word,other in ((p,q),(q,p)) if {other,'?'} in cells[k]}
                if not opt:
                    break
                fill.append(opt)
            else:
                assert len(fill)<=1
                chains.add((r,suffix))
                if fill:
                    forced.update(fill[0])
    return chains,forced


def unit_tests():
    for name,(data,pins,mode) in historical().items():
        if name not in ('elements','seasons','pairs'):
            continue
        a,b=search([[r] for r in data],mode)
        assert len(a)==len(independent(data,mode))
        for sect,(x,y) in enumerate(pins):
            for j in (x-1,y-1):
                block=[[r[:]] for r in data]
                lost=block[sect][0][j]
                block[sect][0][j]=''
                found,m=search(block,mode,True)
                assert a<=found and lost in m,(name,sect,j)
                # An accidental solution might be obtainable with no wildcard. Check
                # that inserting the original does restore the original chain set.
                block[sect][0][j]=lost
                assert search(block,mode)[0]==a


def check():
    tab=json.loads((OUTPUT/'hits.json').read_text())
    rows=[]
    for ed,pg in product(PINS,BLOCKS):
        sets=[]
        for r in panels(ed,pg):
            sets.append([tuple(p[3] for p in resolve(ed,r,''.join(bits)))
                    for bits in product('01',repeat=degree(r))])
        for model in MODES:
            expected={(tuple(hit['roots'].split()),tuple(e if e!='-' else '' for e in hit['endings'].split()))
                 for hit in tab if (hit['edition'],hit['page'],hit['model'])==(ed,pg,model)}
            found,_=search(sets,model)
            assert found==expected
            row=dict(edition=ed,page=pg,model=model,available=len(found),one_unknown='',forms='')
            if ed=='IT2a' and pg=='f85r2':
                assert sum(r.count('') for arr in sets for r in arr)==1
                altered,fill=search(sets,model,True)
                row.update(one_unknown=len(altered),forms=' '.join(sorted(fill)))
            rows.append(row)
    write(OUT4/'crosscheck.csv',rows)


def collation():
    qualifiers=[(6,2,4),(27,2,3),(34,5,7),(10,9,11)]
    slots={'ZL3b':qualifiers,
           'IT2a':qualifiers[:3]+[(10,10,12)],
           'GC2a':[(6,3,5),(27,2,3),(34,5,7),(10,10,12)]}
    written=[]
    for ed,target in slots.items():
        for dir,lines,(n,i,j) in zip(COMPASS,join4(ed,'f86v3','1'),target,strict=True):
            cells=[r for r in lines if r[0]=='f86v3.'+str(n)]
            assert cells[i-1][3] and cells[j-1][3]
            written.append(dict(edition=ed,sector=dir,locus=cells[0][0],file_line=cells[0][1],slot1=i,
                   word1=cells[i-1][3],between=' '.join(r[3] for r in cells[i:j-1]),
                   slot2=j,word2=cells[j-1][3]))
    write(OUT4/'alignment.csv',written)


def permuted(seq,rng):
    values=[r[3] for r in seq]
    indices=defaultdict(list)
    for i,(loc,_,j,_) in enumerate(seq):
        position='first' if j==1 else 'end' if i==len(seq)-1 or seq[i+1][0]!=loc else 'inner'
        indices[position].append(i)
    for group in indices.values():
        old=[values[i] for i in group]
        rng.shuffle(old)
        for i,w in zip(group,old,strict=True):
            values[i]=w
    return values


def stratified():
    rng=random.Random(SEED+23)
    res=[]
    for ed,bit in (('ZL3b','1'),('IT2a','0')):
        panel=join4(ed,'f86v3',bit)
        assert len(evaluate(materialize(panel),'same')[0])==1
        hist=Counter()
        for _ in range(999):
            idx=[index(dyads(permuted(sec,rng)),'same') for sec in panel]
            hist[len(finish(idx,'same'))]+=1
        res.append(dict(edition=ed,observed=1,draws=999,nonempty=999-hist[0],plus_one=(1000-hist[0])/1000))
    write(OUT4/'line_ends.csv',res)


if __name__=='__main__':
    unit_tests()
    check()
    collation()
    stratified()
