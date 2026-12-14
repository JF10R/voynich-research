"""Solar eclipse check. Local magnitudes and observability are kept separate."""
import sys
from pathlib import Path
DIR=Path(__file__).resolve().parent
sys.path.insert(0,str(DIR.parent/'2026-12-14-cinq-figures'))
from ephemeris import (engine,resource,MONTHS,read,save,dump,sha,jd,stamp,distance,SIGNS)
import os,json,re,math
from collections import Counter
OUT=DIR/'resultats'
CHECK=OUT/'01-astronomie'
WINDOW=('1395','1445')
FEATURES={'1408-10-19':('Scorpio',5),'1415-06-07':('Gemini',25),'1424-06-26':('Cancer',14)}
OBSERVER=(50.0875,14.4214,200.0)
J2000=2451545


def in_window(d):
    return WINDOW[0]<=d[:4]<=WINDOW[1]


def get(name):
    path=Path(os.environ['ASTRO'])/name
    pin=next(r['sha256'] for r in read(DIR/'sources.tsv','\t') if r['source']==name)
    assert sha(path)==pin
    return path


def catalog():
    sources=json.loads(get('prague_view.json').read_text())['solar']
    lookup={r['cat']:r for r in sources}
    rows=[]
    for century in ('1301-1400','1401-1500'):
        for row in get('SE'+century+'.html').read_text(encoding='latin1').splitlines():
            plain=re.sub('<[^>]*>','',row).strip()
            if not re.match(r'^\d{5}\s+1[345]\d\d\s+[A-Z][a-z]{2}\s+\d\d?\s+\d\d:',plain):
                continue
            cat,y,m,d,td,delta,luna,saros,kind=plain.split()[:9]
            date=f'{y}-{MONTHS.index(m)+1:02}-{int(d):02}'
            rec=lookup[cat]
            assert (date,td,int(delta),int(luna),int(saros),kind)==tuple(
                rec[k] for k in ('date','td','deltaT','luna','saros','type')),(cat,date,td)
            hour,minute,sec=map(int,td.split(':'))
            j=jd(int(y),MONTHS.index(m)+1,int(d),hour,minute)+(sec-int(delta))/86400
            assert stamp(j+int(delta)/86400).startswith(date) or td>='23:59:30'
            rows.append({**rec,'global_ut':j})
    assert len(rows)==len(sources)==len(lookup)==451
    assert [int(r['cat']) for r in rows]==list(range(int(rows[0]['cat']),int(rows[0]['cat'])+451))
    assert all((x['mag']>0)==('ut' in x) for x in rows)
    return rows


def local(rows):
    e=engine()
    obs=e.Observer(*OBSERVER)
    start=e.Time(jd(1301,1,1)-J2000)
    stop=jd(1501,1,1)-J2000
    cur=e.SearchLocalSolarEclipse(start,obs)
    result={}
    while cur.peak.time.ut<stop:
        t=cur.peak.time.ut+J2000
        matches=[x for x in rows if abs(t-x['global_ut'])<.45]
        assert len(matches)==1
        key=matches[0]['date']
        assert key not in result
        result[key]=cur
        cur=e.NextLocalSolarEclipse(cur.peak.time,obs)
    return result


def calibrate():
    rows=catalog()
    independent=local(rows)
    comparator=[]
    for r in rows:
        d=r['date']
        loc=independent.get(d)
        if not loc and r['mag']==0:
            continue
        ok='ut' in r and bool(loc)
        comparator.append(dict(date=d,id=r['cat'],source_magnitude=r['mag'],
            source_peak=stamp(r['ut']) if 'ut' in r else '',
            source_alt=r.get('sun_alt','') if 'ut' in r else '',
            local_type=loc.kind.name if loc else '',
            local_peak=stamp(loc.peak.time.ut+J2000) if loc else '',
            local_alt=round(loc.peak.altitude,3) if loc else '',
            diff_minutes=round((loc.peak.time.ut+J2000-r['ut'])*1440,4) if ok else '',
            required=int(r['mag']>=.8 and r['sun_alt']>5)))
    save(CHECK/'prague.csv',comparator)
    robust=[r for r in comparator if r['required']]
    accurate=[r for r in robust if r['diff_minutes']!='' and abs(r['diff_minutes'])<=10]
    total=[r for r in comparator if r['local_type']=='Total']
    print('NASA',len(rows),'END',sum(x['mag']>0 for x in rows),'local',len(independent),
           'both',sum(x['diff_minutes']!='' for x in comparator),'accurate',len(accurate),len(robust),
           'total',[x['date'] for x in total],flush=True)
    truth=read(DIR/'jpl114.csv')
    seen=[x for x in rows if in_window(x['date']) and x['mag']>0]
    assert len(truth)==len(seen)==19
    angles=[]
    e=engine()
    for x,z in zip(seen,truth):
        j=float(z['jd'])
        assert abs(j-x['ut'])<1e-7
        ref=float(z['lon'])
        lon=e.SunPosition(e.Time(j-J2000)).elon
        angles.append(dict(date=x['date'],diff=round(distance(ref,lon),8),
                        rank_change=int(int(ref)!=int(lon))))
    save(CHECK/'angles.csv',angles)
    top=max(a['diff'] for a in angles)
    print('JPL',top,'degree changes',sum(a['rank_change'] for a in angles))
    assert len(robust)>0 and len(accurate)>=.95*len(robust)
    assert [r['date'] for r in total]==['1415-06-07']
    assert top<.02
    dump(CHECK/'pass.json',dict(nasa=len(rows),source=sum(r['mag']>0 for r in rows),
           computed=len(independent),both=sum(x['diff_minutes']!='' for x in comparator),
           total=[r['date'] for r in total],accurate=len(accurate),tested=len(robust),
           max_error=top,n_jpl=len(angles),jpl_changed=sum(x['rank_change'] for x in angles)))


if __name__=='__main__':
    calibrate()
