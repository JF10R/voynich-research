"""Compute the consequences of the published ordinal ranks, including post-selection."""
from bench113 import *
RESULT=OUT/'03-cinq'
SEGMENTS=HERE.parent/'2026-12-14-degres-et-astres/resultats/01-tables/blocks.csv'
TEXT=HERE.parent/'2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv'
SIGINDEX=[SIG.index(t) for t in TARGETS]
FOCUS=(1408,1427)
OFFSETS=(0,.5,1)


def verify():
    assert sha(SEGMENTS)=='5ce6968bbd889cea0ad643dc95cdf202a5d16e80c4b7d8ebb1a2e37cb37525e9'
    assert sha(TEXT)=='82c716f14e8c7d5775c5d941239eb7e6c8000c84925b8af647595f606efcaba9'
    extended=json.loads(resource('all_299_figures.json').read_text())
    known=[r for r in extended if not r['star']]
    assert len(extended)==299 and len(known)==5
    align={r['locus']:r for r in read(TEXT)}
    by=defaultdict(list)
    for r in read(SEGMENTS):
        by[r['sign']].append(r)
    sizes=[]
    info=[]
    for k,sign,key,r in zip(RANKS,TARGETS,LOCI,known):
        assert sign==r['sign'] and k==r['k']==r['n'] and r['page']==key.split('.')[0]
        a=align[key]
        assert a['clock']==r['clock'] and a['ZL'].split('<!')[0]==r['label']
        assert len(by[sign])==30 and by[sign][k-1]['locus']==key
        ring=by[sign][k-1]['block']
        ranks=[i for i,entry in enumerate(by[sign],1) if entry['block']==ring]
        sizes.append(ranks)
        info.append(dict(sign=sign,k=k,source=key,clock=r['clock'],block=ring,first=min(ranks),
                 last=max(ranks),ZL=a['ZL'],IT=a['IT'],GC=a['GC'],confidence_end=r['sure']))
    save(RESULT/'loci.csv',info)
    return sizes


def positions(grid,indices):
    return grid[:,SIGINDEX,np.array(indices)-1]


def days(grid):
    external=read(HERE/'claims.csv')
    assert len(external)==10
    source={(int(x['year']),x['sign'],int(x['k'])):x for x in external}
    phases=positions(grid,RANKS)
    boundary=np.zeros((len(YEARS),5,3))
    compared=[]
    for i,y in enumerate(map(int,YEARS)):
        for j,(name,k) in enumerate(zip(TARGETS,RANKS)):
            for t,s in enumerate(OFFSETS):
                sun=ordinal(name)+k-1+s
                jd_ut,a=phase_at(y,sun)
                boundary[i,j,t]=round(a,7)
                if y in FOCUS:
                    line=source[y,name,k]
                    thedate=stamp(jd_ut)
                    ang=float(line['rounded_phase'])
                    compared.append(dict(year=y,sign=name,k=k,at=s,longitude=sun,ut=thedate,
                        phase=round(a,5),reported=line['rounded_phase'],reported_date=line['julian'],
                        abs_error=round(distance(ang,a),6),date_agrees=int(thedate[5:10]==line['julian'])))
    assert np.array_equal(boundary[:,:,1],phases)
    advances=np.diff(boundary,axis=2)%360
    assert advances.min()>3 and advances.max()<10
    whole=[]
    for t,s in enumerate(OFFSETS):
        pp=[r for r in compared if r['at']==s]
        whole.append(dict(at=s,matches=sum(r['date_agrees'] for r in pp),
                   rounded=sum(r['abs_error']<=.5 for r in pp),worst=max(r['abs_error'] for r in pp),
                   mean=round(sum(r['abs_error'] for r in pp)/10,6)))
    save(RESULT/'comparison.csv',compared)
    save(RESULT/'conventions.csv',whole)
    return boundary


def any_angle(data):
    sorted_=np.sort(data,axis=1)
    gaps=np.diff(sorted_,axis=1,append=sorted_[:,:1]+360)
    return 360-gaps.max(axis=1)


def ordered(x,reprise):
    if reprise:
        return np.maximum(x[:-19],x[19:])
    return x


def phase_summary(b):
    results=[]
    for pos,offset in enumerate(OFFSETS):
        phases=b[:,:,pos]
        deviations=distance(phases,0)
        cover=any_angle(phases)
        for i,y in enumerate(map(int,YEARS)):
            results.append(dict(year=y,at=offset,**{f'angle_{j+1}':p for j,p in enumerate(phases[i])},
                near_new=int((deviations[i]<=20).sum()),worst_new=round(float(deviations[i].max()),6),
                closest_arc=round(float(cover[i]),6),cancer=round(float(distance(phases[i,1],phases[i,2])),6),
                cancer_min=round(float(distance(b[i,1,2],b[i,2,0])),6),
                cancer_max=round(float(distance(b[i,1,0],b[i,2,2])),6)))
    # Forward angles stay well short of 180, so these endpoint differences bracket the two complete slots.
    assert np.all((b[:,2,2]-b[:,1,0])%360 < 180)
    assert np.all((b[:,2,0]-b[:,1,2])%360 > 0)
    save(RESULT/'angles.csv',results)
    compact=[]
    for offset in OFFSETS:
        rows=[r for r in results if r['at']==offset]
        compact.append(dict(at=offset,counts=dict(sorted(Counter(r['near_new'] for r in rows).items())),
                       min_worst_new=min(r['worst_new'] for r in rows),
                       min_arc=min(r['closest_arc'] for r in rows),
                       cancer_min=min(r['cancer_min'] for r in rows),
                       cancer_max=max(r['cancer_max'] for r in rows)))
    dump(RESULT/'five.json',compact)
    return compact


def predict(grid):
    # Infer five slots under the two stated readings of the lunar phases.
    records=[]
    for i,year in enumerate(map(int,YEARS)):
        for mode,vir in [('strict',0),('mixed',180)]:
            for j,(sign,rank) in enumerate(zip(TARGETS,RANKS)):
                goal=vir if j==3 else 0
                errors=distance(grid[i,SIGINDEX[j],:],goal)
                best=int(np.argmin(errors))
                records.append(dict(year=year,model=mode,sign=sign,rank=rank,predicted=best+1,
                      error=float(round(errors[rank-1],5)),best_error=float(round(errors[best],5)),
                      absolute_slot_difference=abs(best+1-rank),
                      meets20=int(errors[rank-1]<=20)))
    save(RESULT/'predictions.csv',records)


def scores(p,scope,reprise):
    new=ordered(distance(p,0),reprise)
    full=ordered(distance(p,180),reprise)
    candidates=[(0,3)] if scope=='named' else list(itertools.permutations(range(5),2))
    cases=np.array([np.maximum(new[:,u],full[:,v]) for u,v in candidates])
    chosen=cases.argmin(axis=0)
    score=cases.min(axis=0)
    return score,[candidates[i] for i in chosen]


def bitmasks(g,ranges,goal,bound,reprise):
    banks=[]
    for i,opts in enumerate(ranges):
        err=ordered(distance(g[:,SIGINDEX[i],np.array(opts)-1],goal),reprise)
        bank={}
        for k,row in zip(opts,err.T):
            bank[k]=sum(1<<int(t) for t in np.where(row<=bound)[0])
        banks.append(bank)
    return banks


def null(g,ranges,scope,bound,reprise):
    # For errors <90 an index cannot stand for both new and full at the same date.
    assert bound<90
    new=bitmasks(g,ranges,0,bound,reprise)
    full=bitmasks(g,ranges,180,bound,reprise)
    if scope=='named':
        good=sum(bool(x&y) for x,y in itertools.product(new[0].values(),full[3].values()))
        return good,len(new[0])*len(full[3])
    a=[(new[0][k],full[0][k]) for k in ranges[0]]
    for j in range(1,5):
        a=[(prev|new[j][k],other|full[j][k]) for prev,other in a for k in ranges[j]]
    return sum(bool(x&y) for x,y in a),len(a)


def selection(g,b,ranges):
    candidates=[]
    tails=[]
    for s,offset in enumerate(OFFSETS):
        for rep,scope in itertools.product([False,True],['named','any']):
            terms,labels=scores(b[:,:,s],scope,rep)
            i=int(terms.argmin())
            for j,v in enumerate(terms):
                one,two=labels[j]
                candidates.append(dict(at=offset,reprise=int(rep),scope=scope,year=int(YEARS[j]),
                         new=LOCI[one],full=LOCI[two],max_error=round(float(v),7),
                         no_worse=int((terms<=v).sum()),within8=int(v<=8)))
            if offset!=.5:
                continue
            for y in ([1408,int(YEARS[i])] if rep else [1408,1427,int(YEARS[i])]):
                if y-1301==i and y in FOCUS and any(t['year']==y and t['scope']==scope
                   and t['reprise']==int(rep) for t in tails):
                    continue
                v=terms[y-1301]
                for typ,r in [('same_ring',ranges)]+([('same_sign',[list(range(1,31))]*5)] if scope=='named' else []):
                    good,n=null(g,r,scope,v,rep)
                    assert good>=1
                    tails.append(dict(reprise=int(rep),scope=scope,restriction=typ,year=y,
                          best_year=int(YEARS[i]),max_error=round(float(v),7),
                          years_no_worse=int((terms<=v).sum()),n_years=len(terms),
                          placements_no_worse=good,placements=n,proportion=round(good/n,8)))
    save(RESULT/'pair_scan.csv',candidates)
    save(RESULT/'selection.csv',tails)


def shifts(g):
    changes=[]
    for j in range(5):
        for shift in (-1,1):
            v=list(RANKS)
            v[j]+=shift
            p=positions(g,v)
            named,_=scores(p,'named',True)
            challenge=distance(p,0)
            changes.append(dict(locus=LOCI[j],move=shift,max_hits=int((challenge<=20).sum(axis=1).max()),
                best_worst=round(float(challenge.max(axis=1).min()),5),
                min_arc=round(float(any_angle(p).min()),5),pair1408=round(float(named[107]),5),
                best_start=int(YEARS[named.argmin()]),min_pair=round(float(named.min()),5)))
    save(RESULT/'shift.csv',changes)


def run():
    ranges=verify()
    g=matrix()
    b=days(g)
    totals=phase_summary(b)
    predict(g)
    shifts(g)
    selection(g,b,ranges)
    print(totals)


if __name__=='__main__':
    run()
