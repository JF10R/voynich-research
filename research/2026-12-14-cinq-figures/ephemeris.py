"""External checks on calendar conversion, phase and tropical longitude."""
import os,sys,re,json,hashlib,math,csv,itertools
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
import numpy as np
HERE=Path(__file__).resolve().parent
OUT=HERE/'resultats'
MONTHS='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
SIGNS='Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()
YEARS=np.arange(1301,1501)
TARGETS=['Gemini','Cancer','Cancer','Virgo','Sagittarius']
RANKS=(13,10,18,22,18)
LOCI=('f72r2.14','f72r3.11','f72r3.20','f72v2.24','f73v.19')
if not __debug__:
    raise RuntimeError('Assertions required')


def read(f,sep=','):
    with f.open(encoding='utf8') as fd:
        return list(csv.DictReader(fd,delimiter=sep))


def dump(f,x):
    f.parent.mkdir(exist_ok=True,parents=True)
    f.write_text(json.dumps(x,indent=2,ensure_ascii=False,sort_keys=True)+'\n',encoding='utf8')


def save(f,rows):
    f.parent.mkdir(exist_ok=True,parents=True)
    with f.open('w',encoding='utf8',newline='') as fd:
        w=csv.DictWriter(fd,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def resource(name):
    path=Path(os.environ['ASTRO'])/name
    pin=next(r['sha256'] for r in read(HERE/'sources.tsv','\t') if r['source']==name)
    assert sha(path)==pin
    return path


@lru_cache(maxsize=1)
def engine():
    source=resource('astronomy_engine-2.1.19-py3-none-any.whl')
    sys.path.insert(0,str(source))
    import astronomy as e
    assert str(e.__file__).startswith(str(source)+'/')
    return e


def jd(y,m,d,h=0,minute=0):
    """Julian calendar day to Julian date, noon is integral."""
    a=(14-m)//12
    b=int(y)+4800-a
    c=m+12*a-3
    return 365*b+b//4+(153*c+2)//5+d-32083+(h-12)/24+minute/1440


def stamp(j):
    """Round a Julian date to the nearest minute, output civil Julian year-month-day and UT."""
    minutes=int(math.floor((j+.5)*1440+.5))
    day,minute=divmod(minutes,1440)
    c=day+32082
    d=(4*c+3)//1461
    e=c-(1461*d)//4
    m=(5*e+2)//153
    dom=e-(153*m+2)//5+1
    month=m+3-12*(m//10)
    year=d-4800+m//10
    return f'{year:04}-{month:02}-{dom:02} {minute//60:02}:{minute%60:02}'


def distance(a,b):
    return abs((a-b+180)%360-180)


def events():
    slots={8:0,26:90,44:180,62:270}
    for start in (1301,1401):
        p=resource(f'phases{start}.html')
        last=0
        year=0
        for s in p.read_text(encoding='latin1').splitlines():
            if m:=re.match(r'^ (\d{4}) ',s):
                year=int(m[1])
                assert start<=year<start+100
            for h in re.finditer(r'([A-Z][a-z][a-z]) +(\d+) +(\d+):(\d\d)',s):
                month=MONTHS.index(h[1])+1
                degree=slots[h.start()]
                j=jd(year,month,*map(int,h.groups()[1:]))
                assert year>=start and (last==0 or 5<j-last<10)
                assert stamp(j)==f'{year:04}-{month:02}-{int(h[2]):02} {h[3]}:{h[4]}'
                last=j
                yield year,j,degree


def validate():
    e=engine()
    data=[]
    for row in read(HERE/'horizons.csv'):
        d,h=row['julian_ut'].split()
        y,m,day=d.split('-')
        j=jd(int(y),MONTHS.index(m)+1,int(day),12)
        assert j==int(row['jd']) and stamp(j).endswith('12:00') and h=='12:00:00.000'
        t=e.Time(j-2451545)
        sun=e.SunPosition(t).elon
        phase=e.MoonPhase(t)
        error=distance(sun,float(row['sun']))
        delta=distance(phase,float(row['moon'])-float(row['sun']))
        data.append(dict(ut=stamp(j),sun=round(sun,8),phase=round(phase,8),
                         sun_diff=round(error,8),phase_diff=round(delta,8)))
    assert len(data)==24
    save(OUT/'01-astronomie/horizons.csv',data)
    print('JPL',max(r['sun_diff'] for r in data),max(r['phase_diff'] for r in data),flush=True)
    groups=defaultdict(list)
    for y,j,phase in events():
        diff=distance(e.MoonPhase(e.Time(j-2451545)),phase)
        groups[(y,phase)].append(diff)
    stats=[]
    for (y,p),ds in sorted(groups.items()):
        stats.append(dict(ce=y,angle=p,n=len(ds),mean=round(sum(ds)/len(ds),8),
                        above_or_equal_1=sum(t>=1 for t in ds),maximum=round(max(ds),8)))
    save(OUT/'01-astronomie/espenak.csv',stats)
    summary=dict(n=sum(r['n'] for r in stats),groups=len(groups),
        outside=sum(r['above_or_equal_1'] for r in stats),maximum=max(r['maximum'] for r in stats),
        jpl_sun=max(r['sun_diff'] for r in data),jpl_phase=max(r['phase_diff'] for r in data))
    print(summary)
    assert len(groups)==800 and summary['n']==9895
    assert summary['outside']*100<=summary['n'] and summary['maximum']<2
    assert summary['jpl_sun']<.1 and summary['jpl_phase']<1
    dump(OUT/'01-astronomie/pass.json',summary)


if __name__=='__main__':
    validate()
