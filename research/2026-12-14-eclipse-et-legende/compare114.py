"""Publish the full comparison and the predeclared lexical check."""
from ranks import *
OUTCOME=OUT/'03-epreuve'


def run():
    assert len(read(TEST/'control.csv'))==4
    e=engine()
    events=city()
    tables=records()
    measures=[]
    words=[]
    for r,p in events:
        d=r['date']
        moments={'start':p.partial_begin.time,'local':p.peak.time,'end':p.partial_end.time,
                 'source':e.Time(r['ut']-J2000),'global':e.Time(r['global_ut']-J2000)}
        lon={k:e.SunPosition(t).elon for k,t in moments.items()}
        names={key:slot(a) for key,a in lon.items()}
        peak=names['local']
        stable=int(peak==names['source']==names['global'])
        continuous=int(peak==names['start']==names['end'])
        measures.append(dict(date=d,sample=setname(r),mag=r['mag'],kind=p.kind.name,
                  peak_alt=round(p.peak.altitude,1),**{k+'_lon':round(v,7) for k,v in lon.items()},
                  sign=peak[0],rank=peak[1],source_sign=names['source'][0],source_rank=names['source'][1],
                  global_sign=names['global'][0],global_rank=names['global'][1],
                  same_three=stable,whole_interval=continuous))
        for scheme,table in tables.items():
            x=table.get(peak)
            z,it=(x['ZL'],x['IT']) if x else ('','')
            claimed=FEATURES.get(d)
            def hit(role):
                cand=table.get(names[role])
                return int(bool(cand and (cand['sign'],cand['k'])==claimed)) if claimed else ''
            words.append(dict(date=d,sample=setname(r),scheme=scheme,sign=peak[0],rank=peak[1],
                   figure=x['k'] if x else '',n=x['n'] if x else '',locus=x['locus'] if x else '',
                   ZL=z,IT=it,GC=x['GC'] if x else '',tag_z=tag(z),tag_it=tag(it),
                   stable=stable,continuous=continuous,claimed_k=claimed[1] if claimed else '',
                   local_match=hit('local'),source_match=hit('source'),global_match=hit('global')))
    save(OUTCOME/'positions.csv',measures)
    save(OUTCOME/'readings.csv',words)
    summary=[]
    for scheme in SCHEMES:
        group=[r for r in words if r['scheme']==scheme]
        reported=[r for r in group if r['sample']=='named']
        test=[r for r in group if r['sample']=='check']
        strict=[r for r in test if r['stable'] and r['tag_z']==r['tag_it']=='-']
        diagnostic=[r for r in strict if r['continuous']]
        summary.append(dict(scheme=scheme,named=len(reported),**{role+'_matches':sum(r[role+'_match'] for r in reported)
             for role in ['local','source','global']},checks=len(test),
             concordant_hits=sum(r['tag_z']==r['tag_it']=='+' for r in test),
             stable_misses=len(strict),distinct_signs=len(set(r['sign'] for r in strict)),
             interval_misses=len(diagnostic),interval_signs=len(set(r['sign'] for r in diagnostic))))
    save(OUTCOME/'summary.csv',summary)
    print(summary)


if __name__=='__main__':
    run()
