"""Measure the cost of carrying the f103r sequence to the other margins."""
from calendar_control import *
DEST=OUT/'05-report'
SEQ=''.join('R' if j in CLAIM else 'C' for j in range(1,20))
LAPS=sorted(set(''.join('R' if i+1 in decode(leap(d,t)) else 'C' for i in range(N))
                for d in (1,-1) for t in range(N)))
assert SEQ in LAPS and len(LAPS)==N


def windows(text):
    return [(i+1,text[i:i+N]) for i in range(len(text)-N+1) if text[i:i+N] in LAPS]


def distance(a,b):
    assert len(a)==len(b)
    return sum(x!=y for x,y in zip(a,b))


def repeat(seq,n,shift=0):
    m=shift%len(seq)
    return (seq*((n+m)//len(seq)+1))[m:m+n]


def candidates(s):
    n=len(s)
    colours=s.count('R')
    rules=[repeat(x,n) for x in LAPS]
    best=min(distance(s,t) for t in rules)
    lower=min(abs(colours-t.count('R')) for t in rules)
    assert best>=lower
    return dict(best_free=best,lower_count=lower,exact=len(set(t for t in rules if t==s)),
                alternating=min(distance(s,repeat(k,n)) for k in ('RC','CR')),
                adjacent_equal=sum(a==b for a,b in zip(s,s[1:])),
                witnesses=len(windows(s)))


def readings():
    rows=read(OUT/'03-centres/centres.csv')
    groups,_=editions()
    def make(source='visual',add='',keep=True):
        out={f:'' for f in groups}
        for r in rows:
            k=r['page']
            if k=='f106r' and r['rank']=='3':
                out[k]+=add
            elif k=='f107v' and r['rank']=='15' and not keep:
                continue
            else:
                assert r[source] in ('R','C')
                out[k]+=r[source]
        return out
    assert make()['f103r']==SEQ
    return {'main':make(),'small_pale':make(add='C'),'small_red':make(add='R'),
            'matched_only':make(keep=False),'ZL_dark_or_dot':make(source='dark_or_dotted',keep=False),
            'pixels':make(source='pixels')}


def evaluate(which,pages,pattern=SEQ):
    assert pages['f103r']==pattern
    other={f:t for f,t in pages.items() if f!='f103r'}
    i=0
    choices=[]
    for f,t in other.items():
        choices.append(dict(series=which,page=f,colours=t,n=len(t),red=t.count('R'),
                       continuous=distance(t,repeat(pattern,len(t),i)),
                       reset=distance(t,repeat(pattern,len(t))),**candidates(t)))
        i+=len(t)
    stats={k:sum(x[k] for x in choices) for k in ['n','red','continuous','reset',
                          'best_free','lower_count','exact','alternating','adjacent_equal','witnesses']}
    # No assumptions about the number of lost stars are required for segment 2.
    before=''.join(t for f,t in other.items() if int(f[1:-1])<=108)
    after=''.join(t for f,t in other.items() if int(f[1:-1])>=111)
    assert before+after==''.join(other.values())
    free=distance(before,repeat(pattern,len(before)))+min(
          distance(after,repeat(u,len(after))) for u in LAPS)
    assert stats['continuous']>=free>=stats['best_free']>=stats['lower_count']
    hits=[]
    for label,segment in [('f103r_f108v',pattern+before),('f111r_f116r',after)]:
        for j,t in windows(segment):
            hits.append(dict(series=which,block=label,start=j,window=t,overlap_f103r=int(
                         label=='f103r_f108v' and j<=N)))
    overall=dict(series=which,**stats,split_free=free,pages=len(other),
                 alternating_exact=sum(x['alternating']==0 for x in choices),
                 segment_extra=sum(1-x['overlap_f103r'] for x in hits),
                 n_windows_no_f103r=max(0,len(before)-N+1)+max(0,len(after)-N+1))
    return choices,overall,hits


def control():
    lengths={k:len(v) for k,v in readings()['main'].items()}
    results=[]
    for n,seq in enumerate(LAPS):
        tests={}
        for name in ('circulate','restart','vary_phase','change_at_gap','alternate'):
            pages={'f103r':seq}
            i=0
            for j,(f,k) in enumerate(list(lengths.items())[1:],1):
                if name=='change_at_gap' and f=='f111r':
                    i+=8
                if name=='alternate':
                    pages[f]=repeat('CR' if j%2 else 'RC',k)
                else:
                    m=0 if name=='restart' else (j if name=='vary_phase' else i)
                    pages[f]=repeat(seq,k,m)
                i+=k
            _,a,_=evaluate(name,pages,seq)
            tests[name]=a
            results.append(dict(origin=n,**a))
        assert tests['circulate']['continuous']==0 and tests['circulate']['reset']>0
        assert tests['restart']['reset']==0 and tests['restart']['continuous']>0
        assert tests['change_at_gap']['split_free']==0 and tests['change_at_gap']['continuous']>0
        assert tests['vary_phase']['best_free']==0 and tests['vary_phase']['split_free']>0
        assert tests['alternate']['best_free']>0 and tests['alternate']['alternating']==0
        assert all(v['alternating']>0 and v['best_free']==0 for k,v in tests.items() if k!='alternate')
    save(DEST/'controls.csv',results)


def run():
    control()
    batches=[]
    results=[]
    hits=[]
    for which,pages in readings().items():
        a,b,c=evaluate(which,pages)
        batches+=a
        results.append(b)
        hits+=c
    save(DEST/'pages.csv',batches)
    save(DEST/'summary.csv',results)
    save(DEST/'windows.csv',hits)
    print(results[0])


if __name__=='__main__':
    run()
