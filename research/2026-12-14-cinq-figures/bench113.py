"""Blind the year of known phases and predict the degrees in withheld signs."""
from ephemeris import *
LOC=OUT/'02-restitution'
SIG=('Gemini','Cancer','Leo','Virgo','Sagittarius')


def ordinal(name):
    return 30*SIGNS.index(name)


def phase_at(y,angle):
    e=engine()
    start=jd(y,3,12)+angle*1.016-8
    t=e.SearchSunLongitude(float(angle),e.Time(start-2451545),16)
    assert t is not None
    err=distance(e.SunPosition(t).elon,angle)
    assert err<1.e-5
    return 2451545+t.ut,e.MoonPhase(t)


def grid():
    assert json.loads((OUT/'01-astronomie/pass.json').read_text())['n']==9895
    rows=[]
    for y in YEARS:
        for name in SIG:
            base=ordinal(name)
            for k in range(1,31):
                j,p=phase_at(y,base+k-.5)
                rows.append(dict(year=int(y),sign=name,k=k,ut=stamp(j),phase=round(p,7)))
        if int(y)%50==0:
            print('grid',y,flush=True)
    save(LOC/'grid.csv',rows)


def matrix():
    result=np.full((len(YEARS),len(SIG),30),np.nan)
    for r in read(LOC/'grid.csv'):
        i=int(r['year'])-1301
        k=SIG.index(r['sign'])
        a=int(r['k'])-1
        assert np.isnan(result[i,k,a])
        result[i,k,a]=float(r['phase'])
    assert not np.isnan(result).any()
    steps=np.diff(result,axis=2)%360
    assert steps.min()>8 and steps.max()<17
    return result


def drawn():
    samples={}
    e=engine()
    for y,j,p in events():
        if y in (1408,1427) or p not in (0,180):
            continue
        angle=e.SunPosition(e.Time(j-2451545)).elon
        sign=SIGNS[int(angle//30)]
        if sign in SIG:
            samples.setdefault((y,sign,p),1+int(angle%30))
    return samples


def control():
    table=matrix()
    events_=drawn()
    records=[]
    summary=[]
    for test,new in [('new5',True),('new_full',False)]:
        seen=[0,1,3] if new else [0,3]
        hidden=[i for i in range(5) if i not in seen]
        goals=[0,0,0,0 if new else 180,0]
        for y in map(int,YEARS):
            if y in (1408,1427):
                continue
            ks=[events_.get((y,n,p)) for n,p in zip(SIG,goals)]
            if None in ks:
                continue
            loss=distance(table[:,range(5),np.array(ks)-1],np.array(goals))
            feasible=loss[:,seen].max(axis=1)
            pick=int(np.argmin(feasible))
            hindsight=loss.max(axis=1)
            pred=[int(np.argmin(distance(table[pick,j],goals[j])))+1 for j in hidden]
            errors=[abs(v-ks[i]) for v,i in zip(pred,hidden)]
            records.append(dict(test=test,year=y,gem=ks[0],can=ks[1],leo=ks[2],vir=ks[3],sag=ks[4],
                estimated=int(YEARS[pick]),recovered=int(YEARS[pick]==y),
                all5=int(YEARS[hindsight.argmin()]==y),possible=int((feasible<=8).sum()),
                possible5=int((hindsight<=8).sum()),true_error=round(float(feasible[y-1301]),6),
                kept_error=round(float(feasible[pick]),6),predicted=' '.join(map(str,pred)),
                held=len(hidden),exact=errors.count(0),near=sum(e<=1 for e in errors),
                all_exact=int(max(errors)==0),all_near=int(max(errors)<=1),
                held8=int(all(loss[pick,i]<=8 for i in hidden)),conditional=int(feasible[y-1301]<=8)))
        sample=[r for r in records if r['test']==test]
        summary.append(dict(test=test,n=len(sample),**{k:sum(r[k] for r in sample)
            for k in ('recovered','all5','held','exact','near','all_exact','all_near','held8','conditional')},
            single=sum(r['possible']==1 for r in sample),
            single5=sum(r['possible5']==1 for r in sample),
            median=float(np.median([r['possible'] for r in sample])),
            largest=max(r['true_error'] for r in sample)))
    save(LOC/'cases.csv',records)
    save(LOC/'summary.csv',summary)
    print(summary)


if __name__=='__main__':
    grid()
    control()
