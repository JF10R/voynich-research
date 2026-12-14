"""Register 2004 and 2014 independently of each opening and measure local changes."""
from aperture94 import *
from math import cos,sin,pi
import csv

OLD={"f107v":(6,11,4809,5825),"f106v":(6,11,4706,5741),
     "f107r":(10,11,3891,5525),"f108r":(10,11,3831,5501)}
TARGET={"f107v":(684,2048),"f107r":(2118,2083),"f106v":(682,2039),"f108r":(2111,2091)}
ROOT=Path(os.environ.get("PLACE_91","."))/"davies"
N=270


def earlier(name,sources):
    c,r,_,_=OLD[name]
    image=Image.new("RGB",(768,768))
    for i in range(3):
        for j in range(3):
            f=f"{name}_5_{r+i}_{c+j}.webp"
            w=(ROOT/f).read_bytes()
            sources.append(dict(file=f,url="https://voynich.jasondavies.com/"+f[:-5].replace("_","/")+".webp",
                                sha256=sha256(w).hexdigest()))
            part=Image.open(io.BytesIO(w))
            assert part.size==(256,256)
            image.paste(part,(j*256,i*256))
    return image


def match(a,b):
    # Detect on unwarped data. The descriptors within the masked zone are discarded.
    detector=cv2.SIFT_create(contrastThreshold=.033)
    ia,da=detector.detectAndCompute(a,None)
    ib,db=detector.detectAndCompute(b,None)
    matched=cv2.BFMatcher().knnMatch(da,db,k=2)
    keep=[(ia[u.queryIdx].pt,ib[u.trainIdx].pt) for u,v in matched
          if u.distance<.73*v.distance and np.linalg.norm(np.subtract(ia[u.queryIdx].pt,N))>=60]
    left,right=map(np.array,zip(*keep))
    cv2.setRNGSeed(94581)
    ma,k=cv2.estimateAffine2D(left,right,ransacReprojThreshold=3,maxIters=5000,confidence=.999,refineIters=15)
    pred=left@ma[:,:2].T+ma[:,2]
    errors=np.linalg.norm(pred-right,axis=1)[k.ravel()==1]
    return ma,len(errors),float(np.median(errors)),len(keep)


def aligned(name,sources):
    first=earlier(name,sources)
    old=np.asarray(first.convert("L"))
    now=crop(TARGET[name],gray(name),N)
    ma,n,err,raw=match(now,old)
    centre=ma[:,:2]@np.full(2,N)+ma[:,2]
    c,r,w,h=OLD[name]
    x,y=centre+[256*c,256*r]
    record=dict(page=name,x2014=TARGET[name][0],y2014=TARGET[name][1],x2004=x,y2004=y,
                matches=raw,inliers=n,median=err,min_edge=float(np.minimum(centre,767-centre).min()),
                passed=int(n>=15 and err<=2),
                viewer=f"https://www.jasondavies.com/voynich/{name}/#{x/w:.5f}/{y/h:.5f}/{250/w:.5f}/{174/h:.5f}")
    for i,v in enumerate(ma.ravel()):
        record["m"+str(i)]=v
    y,x=np.mgrid[:2*N+1,:2*N+1].astype(np.float32)
    u,v=[(x*m[0]+y*m[1]+m[2]).astype(np.float32) for m in ma]
    warped=cv2.remap(old,u,v,interpolation=cv2.INTER_CUBIC)
    ok=(u>=32)&(u<=735)&(v>=32)&(v<=735)
    return record,first,now,warped,ok


def compare(name,now,old,ok):
    a,b=map(filt,(now,old))
    y,x=np.mgrid[-N:N+1,-N:N+1]
    def stats(u,v,lo,hi):
        ds=(x-u)**2+(y-v)**2
        m=(ds>=lo*lo)&(ds<=hi*hi)
        if not ok[m].all():
            return None
        return dict(page=name,u=u,v=v,r1=lo,r2=hi,ink2014=float(a[m].std()),ink2004=float(b[m].std()),
                    corr=float(np.corrcoef(a[m],b[m])[0,1]))
    circles=[stats(0,0,0,25),stats(0,0,60,100)]
    others=[]
    for ring,steps in [(87,10),(148,17),(208,24)]:
        for j in range(steps):
            phi=2*pi*j/steps
            z=stats(round(ring*cos(phi)),round(ring*sin(phi)),0,25)
            if z is not None and z["ink2014"]>=10:
                others.append(z)
    valid=sum(x["corr"]>.70 for x in others)
    vals=dict(page=name,inner=circles[0]["corr"],ring=circles[1]["corr"],
              controls=len(others),high=valid,passed=int(len(others)>=8 and valid>=.75*len(others)))
    return vals,circles+others


def run(folder,views=None,only=False):
    src=[]
    geo=[]
    data={}
    alltests=[]
    summary={}
    if views:
        views.mkdir(exist_ok=True,parents=True)
    for page in OLD:
        r,im,a,b,ok=aligned(page,src)
        geo.append(r)
        print(page,r["x2004"],r["y2004"],r["inliers"],r["median"],r["min_edge"],flush=True)
        if views:
            c,rr,w,h=OLD[page]
            u,v=round(r["x2004"]-c*256),round(r["y2004"]-rr*256)
            im.crop((u-180,v-125,u+181,v+126)).resize((722,502)).save(views/(page+".png"))
        if not only:
            item,tests=compare(page,a,b,ok)
            item["registered"]=r["passed"]
            alltests.extend(tests)
            data[page]=a,b,ok
            summary[page]=item
    if only:
        return
    for side,(x,y,rad,under) in TEST.items():
        name="f107"+side
        row=summary[name]
        back=summary[under]
        row["change"]=bool(row["registered"] and row["passed"] and row["inner"]<.35 and row["ring"]>.70
                            and back["registered"] and back["passed"] and back["inner"]>=.70)
        if row["change"]:
            a=data[name][1]
            b=data[under][1]
            good=data[under][2]
            mask=cv2.erode(good.astype(np.uint8),disk(25).astype(np.uint8))[25:-25,25:-25]
            t,ink=template(a,25,8.)
            p=filt(b)
            scores=corr(p,t)*normfield(p,25)
            scores[mask==0]=-2
            best=maxima(scores,(25-N,25-N))
            row["diagnostic"]=dict(ink=ink,**best)
    folder.mkdir(exist_ok=False,parents=True)
    save(folder/"tiles.csv",src)
    save(folder/"locations.csv",geo)
    save(folder/"regions.csv",alltests)
    dump(folder/"checks.json",summary)
    print(summary)


if __name__=="__main__":
    if sys.argv[1]=="view":
        run(None,Path(sys.argv[2]),True)
    else:
        run(Path(sys.argv[1]))
