"""Conservative short source addendum. Every retained position must fit."""
from engine import *


def main(work):
    work=Path(work)
    catalog=Bank(work)
    meas=load(OUT/'07-frequence/summary.json')
    needs=table(OUT/'07-frequence/forms.csv')
    stats=load(OUT/'05-frontiere/observed.json')['by_class']
    extended=table(OUT/'07-frequence/witness.csv')
    rows=[]
    summary={}
    for cls,flag in itertools.product('AB','01'):
        fixed=meas[cls+flag]['positions']
        demand=Counter()
        for r in needs:
            if (r['cls'],r['strict'])==(cls,flag):
                demand[int(r['minimum'])]+=int(r['doubles'])
        lower=fixed
        n=stats[cls]['upper']
        old={(int(t['doc']),int(t['layout'])):int(t['excluded']) for t in extended
              if (t['cls'],t['strict'])==(cls,flag)}
        state=Counter()
        survives=set()
        for j,d in enumerate(catalog.register):
            for layout,s in enumerate(catalog.get(j)[1:3],1):
                if not len(s):
                    continue
                record=dict(cls=cls,strict=int(flag),doc=j,layout=layout,units=len(s),
                            minimum=lower,m='',demand='',available='')
                if len(s)>=n:
                    if (j,layout) not in old:
                        # Either this document failed the m=2 test for all
                        # layouts or this case would have had a witness.
                        f=np.cumsum(s[1:] == s[:-1],dtype='i8')
                        best=max(int(f[n-2]),int(np.max(f[n-1:]-f[:1-n],initial=0)))
                        assert best<sum(demand.values())
                    status='window_rejected' if old.get((j,layout),1) else 'window_open'
                elif len(s)<lower:
                    status='short_length'
                else:
                    f=Counter(s.tolist())
                    same=Counter(f[w] for w in s[:-1][s[1:]==s[:-1]].tolist())
                    status='short_open'
                    for m in sorted({2}|set(demand)):
                        a=sum(k for h,k in same.items() if h>=m)
                        b=sum(k for h,k in demand.items() if h>=m)
                        if a<b:
                            record.update(m=m,demand=b,available=a)
                            status='short_rejected'
                            break
                state[status]+=1
                if status.endswith('open'):
                    survives.add(j)
                rows.append(dict(**record,decision=status))
        summary[cls+flag]=dict(layouts=sum(state.values()),decisions=state,remaining=sorted(survives))
    save(OUT/'08-courts/coverage.csv',rows,'cls strict doc layout units minimum m demand available decision')
    dump(OUT/'08-courts/summary.json',summary)
    print(summary)


if __name__=='__main__':
    main(sys.argv[1])
