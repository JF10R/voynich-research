"""Quarter-turn sight lines measured on the historical check and on f57v."""
from pathlib import Path
from hashlib import sha256
from itertools import combinations
import os,sys,math,csv,json
import numpy as np

LOCAL=Path(__file__).parent
PLACE=Path(os.environ.get("PLACE_91","."))
RADIUS=925
CENTER=(1728,1459)
AXES=dict(flower=(1741,1444),tsv=CENTER,phase41=(1740,1460))
TAU=360
TOL=1e-9

def save_csv(name,rows):
    with name.open("x",newline="") as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def save(name,obj):
    def scalar(t):
        if hasattr(t,"item"):
            return t.item()
        raise TypeError(str(t))
    with name.open("x") as f:
        json.dump(obj,f,indent=2,sort_keys=True,allow_nan=False,default=scalar)
        f.write("\n")

def file(k,h):
    p=PLACE/k
    assert sha256(p.read_bytes()).hexdigest()==h
    return p

def positions():
    source=file("f57v_prstence.tsv","088b918df8a0a8dd312e17e47ab0fc564da99734042d6eb13bf8487f9fce3220")
    with source.open() as f:
        rows=[r for r in csv.DictReader(f,delimiter="\t") if r["prstenec"]=="2"]
    assert [int(r["poradi"]) for r in rows]==list(range(1,69))
    a=np.array([[float(r["uhel_zacatku"]),float(r["uhel_konce"])] for r in rows])
    return np.unwrap(np.radians(a.ravel())).reshape(68,2)*180/math.pi

def unwrap(ang):
    return np.degrees(np.unwrap(np.radians(ang)))

def point(ang,p=CENTER,d=RADIUS):
    a=np.radians(np.asarray(ang))
    return np.stack((np.sin(a),-np.cos(a)),axis=-1)*d+np.asarray(p)

def theta(q,p):
    v=np.asarray(q)-np.asarray(p)
    return np.degrees(np.arctan2(v[...,0],-v[...,1]))

def delta(q):
    return (q+180)%360-180

def lambeth():
    file("instruments/lambeth2.jpg","ba9048d74e5255635425da0a35fbbde74520955cd7954f96d187918e4992af83")
    # Manually recorded in a doubled 145,236,475,547 crop, red hours and half steps.
    ticks={
       0:(447,156),1:(499,161),2:(556,172),3:(608,190),4:(656,215),5:(698,246),
       6:(738,283),7:(771,320),8:(803,366),9:(826,418),10:(840,466),11:(851,518),
       12:(853,574),13:(850,632),14:(834,686),15:(815,730),16:(794,774),17:(765,821),
       18:(725,861),19:(685,894),20:(640,922),21:(593,944),22:(545,961),
       24:(441,975),25:(382,970),26:(326,958),27:(276,939),28:(231,914),29:(190,884),
       30:(149,841),31:(115,798),32:(87,756),33:(68,711),
       40:(102,354),41:(133,311),42:(169,270),43:(206,237),44:(250,207),45:(298,188),
       46:(341,165),47:(392,160)}
    return {n:(145+x/2,236+y/2) for n,(x,y) in ticks.items()}

def real_control(ticks,axle=(359,516.5)):
    raw={n:theta(v,axle) for n,v in ticks.items()}
    checks=[]
    for step,name in [(2,"hour"),(1,"half")]:
        angles={i:x for i,x in raw.items() if i%step==0}
        for n,a in angles.items():
            for k in (1,2,3):
                dest=(n+12*k)%48
                if not all(t%48 in angles for t in (dest-step,dest,dest+step)):
                    continue
                winner=min(angles,key=lambda v:abs(delta(angles[v]-a-90*k)))
                checks.append(dict(scale=name,origin=n,quarters=k,expected=dest,winner=winner,
                    difference=delta(angles[dest]-a-90*k),ok=int(winner==dest)))
    return checks

def show(out):
    from PIL import Image,ImageDraw,ImageFont
    a=Image.open(PLACE/"instruments/lambeth2.jpg").crop((145,236,620,783)).resize((950,1094))
    d=ImageDraw.Draw(a)
    for i,(x,y) in lambeth().items():
        u,v=2*(x-145),2*(y-236)
        z=math.atan2(v-561,u-428)
        col="blue" if i%2==0 else "green"
        d.ellipse((u-6,v-6,u+6,v+6),outline=col,width=1)
        sign=1 if i%2==0 else -1
        d.text((u+sign*21*math.cos(z),v+sign*21*math.sin(z)),str(i),fill=col,anchor="mm",font=ImageFont.load_default(size=13))
    a.save(out)

if __name__=="__main__":
    show(Path(sys.argv[1]))
