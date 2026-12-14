"""Two index conventions. Transcription order, independent reference, planted token tests."""
from eclipses import *
from collections import defaultdict
from decimal import Decimal
TEST=OUT/'02-indices'
RAW=DIR.parents[1]/'voynich_20261028/data/ZL3b-n.txt'
ALIGN=DIR.parent/'2026-12-14-calendrier-syllabique/resultats/04-lectures/align.csv'
SCHEMES=('figure','legend')
PAGES={'Aries':['f70v1','f71r'],'Taurus':['f71v','f72r1'],'Gemini':['f72r2'],
       'Cancer':['f72r3'],'Leo':['f72v3'],'Virgo':['f72v2'],'Libra':['f72v1'],
       'Scorpio':['f73r'],'Sagittarius':['f73v'],'Pisces':['f70v2']}


def slot(lon):
    d=math.floor(lon%360)
    return SIGNS[d//30],d%30+1


def city():
    events=catalog()
    view=local(events)
    return [(x,view[x['date']]) for x in events if x['mag']>0 and in_window(x['date'])]


def setname(x):
    if x['date'] in FEATURES:
        return 'named'
    return 'check' if x['mag']>=.8 else 'other'


def records():
    # k runs within a whole sign. n restarts on panels of Aries and Taurus.
    all_records=json.loads(resource('all_299_figures.json').read_text())
    assert sha(ALIGN)=='82c716f14e8c7d5775c5d941239eb7e6c8000c84925b8af647595f606efcaba9'
    align=defaultdict(list)
    for r in read(ALIGN):
        align[r['locus'].split('.')[0]].append(r)
    slots={s:{} for s in SCHEMES}
    for r in all_records:
        sign=r['sign']
        k=r['k']
        assert (sign,k) not in slots['figure']
        n=r['n']
        a=align[r['page']][n-1] if n else dict(locus='',ZL='',IT='',GC='')
        assert (not n and (sign,k)==('Gemini',19)) or a['ZL'].split('<!')[0]==r['label']
        entry={**r,**a}
        slots['figure'][sign,k]=entry
        if n is not None:
            ordinal=n+15*PAGES[sign].index(r['page'])
            assert (sign,ordinal) not in slots['legend']
            slots['legend'][sign,ordinal]=entry
    assert len(slots['figure'])==299 and len(slots['legend'])==298
    return slots


def alternative():
    """Construct the expected calendar from the raw Lz rows and the two stated exceptions."""
    assert sha(RAW)=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
    bodies=defaultdict(list)
    for s in RAW.read_text(encoding='utf8').splitlines():
        m=re.match(r'^<((f7\w+?)\.\d+),[@&]Lz>\s+(?:<!\d\d:\d\d>)?(.+)$',s)
        if m:
            bodies[m[2]].append((m[1],m[3].strip()))
    assert sum(map(len,bodies.values()))==299 and bodies['f70v2'].pop()==('f70v2.33','otolal')
    reference={}
    for sign,pages in PAGES.items():
        numbered=sum((bodies[p] for p in pages),[])
        reference[sign,'legend']=list(numbered)
        if sign=='Gemini':
            assert numbered[17][0]=='f72r2.19' and numbered[18][0]=='f72r2.20'
            numbered.insert(18,('',''))
        reference[sign,'figure']=numbered
    return reference


def reference_key(lon,kind,ref):
    # Independent lookup by decimal comparison to a list of right-open intervals.
    value=Decimal(str(lon))%360
    deg=next(k for k in range(360) if k<=value<k+1)
    sign=SIGNS[deg//30]
    arr=ref.get((sign,kind),[])
    idx=deg%30
    return arr[idx] if idx<len(arr) else ('MISSING','')


def observed(r):
    if r is None:
        return ('MISSING','')
    return r['locus'],r['ZL']


def tag(s):
    if not s:
        return '?'
    s=re.sub(r'<![^>]*>','',s)
    if not re.fullmatch('[a-z]+(?:[.,][a-z]+)*',s):
        return '?'
    return '+' if 'ta' in s else '-'


def fail_dates(items):
    return [date for date,entry in items if tag(entry['ZL'])==tag(entry['IT'])=='-']


def unique_fails(items):
    return sorted(set(r['sign'] for d,r in items if d in fail_dates(items)))


def control():
    assert json.loads((CHECK/'pass.json').read_text())['jpl_changed']==0
    slots=records()
    reference=alternative()
    labels=[]
    for scheme,table in slots.items():
        for i in range(360):
            for pos in (0,.5,1):
                angle=(i+pos)%360
                choice=slot(angle)
                assert observed(table.get(choice))==reference_key(angle,scheme,reference)
                if pos!=1:
                    assert choice==(SIGNS[i//30],i%30+1)
                else:
                    assert choice==(SIGNS[((i+1)//30)%12],(i+1)%30+1)
            key=slot(i+.5)
            if key in table:
                val=table[key]
                assert key[0]==val['sign'] and (scheme!='figure' or key[1]==val['k'])
                labels.append((scheme,key,val['k']))
    assert len(labels)==597
    assert [tag(w) for w in ('otaly','ot.al','ytairal','o,ta','ota?','oeedy','')]==['+','-','+','+','?','-','?']
    jpl=read(DIR/'jpl114.csv')
    e=engine()
    events=city()
    assert len(events)==len(jpl)==19
    rows=[]
    for scheme in SCHEMES:
        planted={}
        for (event,loc),truth in zip(events,jpl):
            d=event['date']
            assert abs(float(truth['jd'])-event['ut'])<1e-7
            expected=reference_key(truth['lon'],scheme,reference)
            ref_deg=e.SunPosition(e.Time(event['ut']-J2000)).elon
            assert observed(slots[scheme].get(slot(ref_deg)))==expected
            if setname(event)=='check' and expected[0] not in ('MISSING',''):
                planted[expected[0]]=d
        # Use independent computed local maxima, with the JPL source assignments held fixed.
        probes=[]
        for event,loc in events:
            if setname(event)!='check':
                continue
            key=slot(e.SunPosition(loc.peak.time).elon)
            entry=slots[scheme].get(key)
            if entry and entry['locus']:
                probes.append((event['date'],entry))
        hits=sum(planted.get(entry['locus'])==d for d,entry in probes)
        assert hits==len(probes)==len(planted)
        by_sign={}
        for d,entry in probes:
            by_sign.setdefault(entry['sign'],d)
        remove=list(by_sign.values())[:2]
        assert len(remove)==2
        for drop in ([],remove):
            tagged={l for l,d in planted.items() if d not in drop}
            blind=[]
            for d,entry in probes:
                token='vtag' if entry['locus'] in tagged else 'vokg'
                blind.append((d,dict(sign=entry['sign'],ZL=token,IT=token)))
            assert set(fail_dates(blind))==set(drop)
            assert len(unique_fails(blind))==len(drop)
            rows.append(dict(scheme=scheme,degree_lookups=1080,inventory=len(slots[scheme]),
                 exact_jpl_index=19,eligible=len(planted),recovered=hits,removed=len(drop),
                 missing=len(fail_dates(blind)),distinct_signs=len(unique_fails(blind))))
    save(TEST/'control.csv',rows)
    print(rows)


if __name__=='__main__':
    control()
