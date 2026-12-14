"""All P0 records. Allow unknown sign runs to hide marked positions and boundaries."""
from sample import *
EXT=OUT/'05-lacunes'


def decode_field(txt):
    # Returns max count of q in all finite (known-length) possibilities
    # before an allowance per unknown-length run.
    def qcount(s):
        return s.count('q')+s.count('?')
    a=re.sub(r'<!gap>|<!tear>','???',txt)
    a=re.sub(r'<![^>]*>','',a)
    a=re.sub(r'@[\d]{3};','~',a).replace('{','').replace('}','')
    gaps=a.count('???')
    a=a.replace('???','_')
    assert not re.search('[^a-z?:~_\\[\\]\\x27]',a),(a,txt)
    # Count every q or obscured place in the first field as well, even
    # when it is the very first sign. This gives a valid but unnecessarily
    # loose bound. Tighten only if an unambiguous leading q can be removed.
    parts=re.split(r'(\[[^]]+\])',a)
    count=sum(max(qcount(z) for z in part[1:-1].split(':')) if part.startswith('[') else qcount(part)
              for part in parts)
    return count,gaps


def row(r):
    raw=re.sub(r'<%>|<\$>|<@\w=[\w@]+>','',r.raw).strip()
    # Protect punctuation inside free comments. None of these are
    # word boundaries. Keep a flag on the affected graphy.
    raw=re.sub(r'<![^>]*>',lambda m:'<!gap>' if re.search(r'\b(gap|tear|erased)\b',m[0]) else '<!note>',raw)
    parts=re.split(r'<[-~]>',raw)
    high=visible=gaps=lim=0
    group=[]
    for run in parts:
        tokens=re.split('([.,])',run)
        assert len(tokens)%2==1 and all(tokens[::2])
        lim+=len(tokens)//2
        for j in range(0,len(tokens),2):
            w=tokens[j]
            maybe,n=decode_field(w)
            high+=maybe-int(j==0 and w.startswith('q'))
            gaps+=n
            if j>0 and tokens[j-1]=='.' and w.startswith('q'):
                visible+=1
            if re.fullmatch('[a-z]+',w) and (not j or tokens[j-1]=='.') and (
                        j+1==len(tokens) or tokens[j+1]=='.'):
                group.append(w)
    assert high>=visible
    return high,visible,lim,gaps,group,len(parts)


def all_rows():
    banks={}
    specs=[]
    led=[]
    for ed in ('ZL','IT'):
        sel=[r for r in prose(ed) if r.group in ('A','B')]
        expanded={r.locus:row(r) for r in sel}
        assert len(expanded)==len(sel)
        for r in sel:
            h,v,l,g,n,m=expanded[r.locus]
            led.append(dict(edition=ed,cls=r.group,loc=r.locus,line=r.line,pieces=m,finite=h,visible=v,
                            possible=l,gaps=g,clear=' '.join(n)))
        for domain in ('AB','A','B'):
            tag=ed+'-'+domain
            data=[expanded[r.locus] for r in sel if r.group in domain]
            bank=Counter(x for q in data for x in q[4])
            h,v,l,g,_,m=map(lambda z:sum(z) if type(z[0])==int else None,zip(*data))
            specs.append(dict(tag=tag,lines=len(data),parts=m,groups=sum(bank.values()),forms=len(bank),
                              finite=h,V=v,possible=l,gaps=g,H8=h+8*g,U8=l+9*g))
            banks[tag]=bank
    return specs,led,banks


def solve():
    from optimize106 import optimize
    specs,led,banks=all_rows()
    save(EXT/'full.csv',led,' '.join(led[0]))
    save(EXT/'data.csv',specs,' '.join(specs[0]))
    evidence=[]
    for t,b in banks.items():
        for goal in ('outside_tokens','free_tokens'):
            proof,vals,_=optimize(b,goal)
            f=EXT/'allocations'/(t+'-'+goal+'.csv')
            write(f,proof)
            n=check(b,decode(f))[goal]
            assert n==vals[goal]
            print(t,goal,n,flush=True)
            evidence.append(dict(tag=t,goal=goal,K=n,proof=f.relative_to(EXT).as_posix(),sha256=sha(f.read_bytes())))
    save(EXT/'certificates.csv',evidence,' '.join(evidence[0]))


def safe(p):
    return p<=THRESHOLD


def first_fail(fn):
    if not safe(fn(0)):
        return 0
    lo=0
    hi=1
    while safe(fn(hi)):
        lo,hi=hi,2*hi
    while hi-lo>1:
        mid=(lo+hi)//2
        if safe(fn(mid)):
            lo=mid
        else:
            hi=mid
    assert safe(fn(hi-1)) and not safe(fn(hi))
    return hi


def budgets(h,v,u,k):
    first=first_fail(lambda r:tail(h,max(0,v-r),u,max(0,k-2*r)))
    hidden=first_fail(lambda t:tail(h,v,u+t,max(0,k-t)))
    both=first_fail(lambda n:tail(h,max(0,v-n),u+n,max(0,k-2*n)))
    return dict(false_needed=first,missed_needed=hidden,both_lower=both)


def review():
    specs,led,banks=all_rows()
    corrected=[]
    for file,rows in [('data',specs),('full',led)]:
        assert read(EXT/(file+'.csv'))==[{k:str(v) for k,v in q.items()} for q in rows]
    for r in read(EXT/'certificates.csv'):
        t=r['tag']
        a=next(z for z in specs if z['tag']==t)
        path=EXT/r['proof']
        assert sha(path.read_bytes())==r['sha256']
        k=check(banks[t],decode(path))[r['goal']]
        assert str(k)==r['K']
        n=a['gaps']
        v=a['V']
        def test(x):
            return tail(a['finite']+x,v,a['possible']+x+n,k)
        at=first_fail(test) if n else ''
        pv=test(8*n)
        corrected.append(dict(tag=t,goal=r['goal'],K=k,gaps=n,unread8=n*8,
                      tail0=prob(test(0)),tail8=prob(pv),reject8=int(safe(pv)),unknown_needed=at,
                      **budgets(a['H8'],v,a['U8'],k)))
        print(t,r['goal'],n,k,prob(pv),at,flush=True)
    save(EXT/'tested.csv',corrected,' '.join(corrected[0]))
    old=[]
    for z in read(OUT/'04-hypergeom/all.csv'):
        if z['mark']=='*q' or z['reject']=='1':
            h,v,u,k=(int(z[w]) for w in ('H','V','U','K'))
            old.append(dict(tag=z['tag'],mode=z['mode'],mark=z['mark'],**budgets(h,v,u,k)))
    save(EXT/'disturbance.csv',old,' '.join(old[0]))


if __name__=='__main__':
    if len(sys.argv)>1:
        solve()
    review()
