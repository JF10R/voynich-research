"""Predeclared red-centre detector. Read original pixels only. No image export."""
from inputs import *
import numpy as np
import cv2
cv2.setNumThreads(1)
DST=OUT/'02-couleur'


def area(src):
    p=Path(os.environ['YALE'])/(src['oid']+'.jpg')
    assert sha(p)==src['sha256']
    a=cv2.imread(str(p),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
    assert a.shape[:2]==(int(src['height']),int(src['width']))
    h,w=a.shape[:2]
    left=math.ceil(w*.06)
    top=math.ceil(h*.025)
    roi=a[top:int(.90*h)+1,left:w//3+1].astype('int16')
    blue,g,r=cv2.split(roi)
    mask=(r-g>=48)&(r-blue>=30)&(g<122)
    return mask,(left,top),roi


def peaks(mask,offset,limit=36,radius=16,separation=46):
    y,x=np.mgrid[-radius:radius+1,-radius:radius+1]
    disk=(y*y+x*x<=radius*radius).astype('float32')
    values=np.rint(cv2.filter2D(mask.astype('float32'),-1,disk,
                        borderType=cv2.BORDER_CONSTANT)).astype('int32')
    found=[]
    while True:
        i,j=divmod(values.argmax(),values.shape[1])
        n=values[i,j]
        if n<limit:
            break
        found.append((int(j+offset[0]),int(i+offset[1]),int(n)))
        cv2.circle(values,(int(j),int(i)),separation,0,-1)
    return sorted(found,key=lambda t:t[1])


def measure():
    references=centres()
    sample=references['a']|references['c']
    rows=[]
    checks=[]
    summary=[]
    for page,src in sources().items():
        mask,pos,roi=area(src)
        oid=int(src['oid'])
        human={j:v for (k,j),v in sample.items() if k==oid}
        found=peaks(mask,pos)
        for ord_,(x,y,n) in enumerate(found,1):
            near=''
            dist=''
            exp=''
            if human:
                ds,j=min((math.hypot(x-u,y-v),j) for j,(u,v,r) in human.items())
                dist=round(ds,2)
                if ds<=28:
                    near=j
                    exp=human[j][-1]
            rows.append(dict(page=page,candidate=ord_,x=x,y=y,pixels=n,closest=near,dist=dist,red=exp))
        for j,(x,y,r) in human.items():
            dx=x-pos[0]
            dy=y-pos[1]
            ys,xs=np.mgrid[-16:17,-16:17]
            look=(ys*ys+xs*xs<=16*16)
            ct=int(mask[dy+ys[look],dx+xs[look]].sum())
            distance=min((math.hypot(x-u,y-v) for u,v,_ in found),default=1e6)
            yes=int(distance<=28)
            value=np.median(roi[dy-5:dy+6,dx-5:dx+6],axis=(0,1))
            checks.append(dict(page=page,rank=j,x=x,y=y,red=r,pixels=ct,detected=yes,median_R=int(value[2]),
                     median_G=int(value[1]),median_B=int(value[0]),distance=round(distance,2)))
        red=sum(v[-1] for v in human.values())
        ok=sum(p['detected']*p['red'] for p in checks if p['page']==page)
        summary.append(dict(page=page,candidates=len(found),human=len(human),red=red if human else '',
                   correct=ok if human else '',extras=len(found)-ok if human else ''))
        print(page,len(found),red if human else '',ok if human else '',flush=True)
    save(DST/'peaks.csv',rows)
    save(DST/'control.csv',checks)
    save(DST/'summary.csv',summary)


if __name__=='__main__':
    measure()
