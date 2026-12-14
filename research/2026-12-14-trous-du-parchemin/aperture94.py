"""Locate ink seen through an opening without using its transcription or orientation."""
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from PIL import Image
import io
import os
import sys
import cv2
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"2026-12-14-place-du-mot"))
from cases91 import register,load,save,dump

cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
TEST={"v":(684,2048,32,"f106v"),"r":(2118,2083,34,"f108r")}
PAGES=[f"f{n}{side}" for n in range(103,116) if n not in (107,109,110) for side in "rv"]
EXT=175
PAD=91


@lru_cache(None)
def info(name):
    p=register()[0][name]
    return dict(page=name,oid=p["url"].split("/")[-5],url=p["url"],sha256=p["sha256"],
                width=p["width"],height=p["height"])


def gray(name):
    entry=info(name)
    raw=(Path(os.environ["YALE_91"])/(entry["oid"]+".jpg")).read_bytes()
    assert sha256(raw).hexdigest()==entry["sha256"]
    out=np.asarray(Image.open(io.BytesIO(raw)).convert("L"))
    assert out.shape==(entry["height"],entry["width"])
    return out


def crop(xy,img,n):
    x,y=xy
    return img[y-n:y+n+1,x-n:x+n+1]


def filt(a,sigma=8.):
    x=a.astype(np.float32)
    d=cv2.GaussianBlur(x,(0,0),sigma)-x
    return cv2.GaussianBlur(d,(0,0),.9)


@lru_cache(None)
def disk(r):
    yy,xx=np.mgrid[-r:r+1,-r:r+1]
    return (xx**2+yy**2<=r*r).astype(np.float32)


def template(raw,r,sig):
    m=disk(r)
    v=filt(raw,sig)
    w=crop((v.shape[1]//2,v.shape[0]//2),v,r)
    k=w[m>0]
    t=(w-k.mean())*m
    return t/np.sqrt((t*t).sum()),float(k.std())


def corr(a,b):
    return cv2.matchTemplate(a,b,cv2.TM_CCORR)


def normfield(p,r):
    m=disk(r)
    v=corr(p*p,m)-corr(p,m)**2/m.sum()
    return 1./np.sqrt(np.maximum(v,1.e-4))


def bank(side,r,sig=8.):
    x,y,*_=TEST[side]
    out={}
    for page in PAGES:
        im=gray(page)
        h=EXT+r
        q=crop((x,y),im,h+PAD)
        assert q.shape==(2*(h+PAD)+1,)*2
        p=filt(q,sig)[PAD:-PAD,PAD:-PAD].copy()
        out[page]=(p,normfield(p,r),q.copy())
    return out


def maxima(a,offset):
    x0,y0=offset
    _,s,_,(x,y)=cv2.minMaxLoc(a)
    yy,xx=np.ogrid[:a.shape[0],:a.shape[1]]
    a[(xx-x)**2+(yy-y)**2<70**2]=-2
    _,t,_,(i,j)=cv2.minMaxLoc(a)
    return dict(x=x+x0,y=y+y0,score=s,x2=i+x0,y2=j+y0,second=t)


def sweep(t,ref,side):
    x,y,*_=TEST[side]
    rows=[]
    for name,(p,k,_) in ref.items():
        a=corr(p,t)*k
        assert a.shape==(2*EXT+1,2*EXT+1)
        rows.append(dict(page=name,**maxima(a,(x-EXT,y-EXT))))
    return sorted(rows,key=lambda r:-r["score"])


def decision(rows):
    a,b=rows[:2]
    gap=a["score"]-max(b["score"],a["second"])
    return dict(guess=a["page"],x=a["x"],y=a["y"],score=a["score"],gap=gap,
                high=int(a["score"]>=.8),accept=int(a["score"]>=.8 and gap>=.1))


def transform(rng,q):
    dx,dy=rng.uniform(-.5,.5,size=2)
    angle=rng.uniform(-2,2)
    scale=rng.uniform(.97,1.03)
    k=cv2.getRotationMatrix2D((PAD,PAD),float(angle),float(scale))
    k[:,2]+=np.array([dx,dy])
    img=cv2.warpAffine(q,k,q.shape[::-1],borderMode=cv2.BORDER_REFLECT)
    c=rng.uniform(.72,1.16)
    bright=rng.uniform(-25,15)
    noise=rng.uniform(2,8)
    vs=(img.astype(float)-180)*c+180+bright+rng.normal(0,noise,img.shape)
    jpg=int(rng.integers(70,90))
    ok,buf=cv2.imencode(".jpg",np.clip(vs,0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,jpg])
    assert ok
    return cv2.imdecode(buf,cv2.IMREAD_GRAYSCALE),dict(dx=dx,dy=dy,angle=angle,scale=scale,
                           contrast=c,bright=bright,noise=noise,jpeg=jpg)


def check(ref,side,n,rng):
    x,y,r,_=TEST[side]
    sources=sorted(k for k in PAGES if k.endswith(side))
    name=sources[n%len(sources)]
    raw=ref[name][2]
    for count in range(2000):
        u,v=map(int,rng.integers(-EXT+10,EXT-9,size=2))
        xy=EXT+r+PAD+u,EXT+r+PAD+v
        tile=crop(xy,raw,PAD)
        ink=template(tile,r,8.)[1]
        if ink>=10 and (crop((PAD,PAD),tile,r)<140).sum()>50:
            break
    else:
        raise RuntimeError(name)
    a,params=transform(rng,tile)
    t,_=template(a,r,8.)
    allrows=sweep(t,ref,side)
    yes=decision(allrows)
    no=decision([a for a in allrows if a["page"]!=name])
    valid=int(yes["accept"] and yes["guess"]==name and np.hypot(yes["x"]-x-u,yes["y"]-y-v)<=4)
    return dict(side=side,i=n+1,true=name,cx=x+u,cy=y+v,sd=ink,**params,
                **yes,correct=valid,**{"removed_"+k:v for k,v in no.items()})


def control(folder):
    folder.mkdir(parents=True,exist_ok=False)
    res=[]
    verdict={}
    for side,(x,y,r,source) in TEST.items():
        rng=np.random.default_rng(94954+ord(side))
        ref=bank(side,r)
        rows=[check(ref,side,n,rng) for n in range(100)]
        res.extend(rows)
        z={k:sum(a[k] for a in rows) for k in ("correct","accept","removed_high","removed_accept")}
        z["passed"]=z["correct"]>=80 and z["removed_accept"]<=2
        verdict[side]=z
        print(side,z,flush=True)
    save(folder/"simulations.csv",res)
    dump(folder/"gates.json",verdict)


def fullpage(t,side):
    x,y,r,expected=TEST[side]
    p=filt(gray(expected))
    shape=p.shape
    scores=corr(p,t)*normfield(p,r)
    d=50-r
    scores=scores[d:-d,d:-d].copy()
    assert scores.shape==tuple(i-100 for i in shape)
    _,value,_,(a,b)=cv2.minMaxLoc(scores)
    unit=scores[y-EXT-50:y+EXT-50+1,x-EXT-50:x+EXT-50+1]
    _,local,_,(i,j)=cv2.minMaxLoc(unit)
    unit[:]=-2
    _,out,_,(h,k)=cv2.minMaxLoc(scores)
    return dict(page=expected,best=value,x=a+50,y=b+50,within=local,i=i+x-EXT,j=j+y-EXT,
                outside=out,ox=h+50,oy=k+50)


def url(name,x,y,w=110):
    p=info(name)
    return p["url"].replace("/full/full/",f"/{x-w},{y-w},{w*2+1},{w*2+1}/full/")


def observe(folder,calibration):
    gate=__import__("json").loads((calibration/"gates.json").read_text())
    folder.mkdir(exist_ok=False,parents=True)
    summary={}
    table=[]
    for side,(x,y,r,expected) in TEST.items():
        raw=crop((x,y),gray("f107"+side),PAD)
        checks=[]
        for rr,sig in [(r,8.),(r-5,8.),(r,4.)]:
            t,sd=template(raw,rr,sig)
            ref=bank(side,rr,sig)
            rows=sweep(t,ref,side)
            a=decision(rows)
            target=next(z for z in rows if z["page"]==expected)
            checks.append(dict(radius=rr,sigma=sig,ink=sd,rank=1+rows.index(target),**a))
            for j,z in enumerate(rows):
                table.append(dict(side=side,radius=rr,sigma=sig,rank=j+1,**z,
                                  view=url(z["page"],z["x"],z["y"])))
        p=checks[0]
        page=fullpage(template(raw,r,8.)[0],side)
        stable=all(a["rank"]==1 and np.hypot(p["x"]-a["x"],p["y"]-a["y"])<=4 for a in checks)
        okay=bool(gate[side]["passed"] and p["accept"] and stable and
                  np.hypot(p["x"]-page["x"],p["y"]-page["y"])<=4 and p["score"]-page["outside"]>=.1)
        summary[side]=dict(source=url("f107"+side,x,y),tests=checks,full=page,
                           expected=expected,accepted=okay)
        print(side,summary[side],flush=True)
    save(folder/"scores.csv",table)
    save(folder/"sources.csv",[info(name) for name in sorted(PAGES+["f107r","f107v"])])
    dump(folder/"decision.json",summary)


if __name__=="__main__":
    if sys.argv[1]=="control":
        control(Path(sys.argv[2]))
    elif sys.argv[1]=="observe":
        observe(*map(Path,sys.argv[2:]))
