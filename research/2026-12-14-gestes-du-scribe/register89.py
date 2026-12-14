"""Map locations to a second photograph using features away from the sign."""
import cv2
import numpy as np
from frame import metadata, local, crop, measure
from data89 import table, dump, create, scan
import sys


def features(pg, scale):
    full = scan(pg)
    thumb = cv2.resize(full,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    kp,des = cv2.SIFT_create(nfeatures=14000,contrastThreshold=.018).detectAndCompute(thumb,None)
    points = np.array([(k.pt[0],k.pt[1]) for k in kp])
    return (points+.5)/scale-.5,des


def correspond(pg):
    cv2.setRNGSeed(893)
    a,da = features(pg,.62)
    b,db = features(pg+"-psc",.31)
    matches = cv2.FlannBasedMatcher(dict(algorithm=1,trees=5),dict(checks=96)).knnMatch(da,db,k=2)
    ok = [f for f,g in matches if f.distance<.72*g.distance]
    return a[[m.queryIdx for m in ok]],b[[m.trainIdx for m in ok]]


def align(param,x,y):
    cx,base,slope,s,h = param
    center = np.array([cx,base-h*s/2])
    radius = np.linalg.norm(x-center,axis=1)
    # No image point from the target can be an anchoring feature center.
    keep = (radius>115)&(radius<600)
    a,b = x[keep],y[keep]
    if len(a)<10:
        return "sparse"
    cv2.setRNGSeed(894)
    T,inliers = cv2.estimateAffinePartial2D(a,b,method=cv2.RANSAC,ransacReprojThreshold=10,
                                         maxIters=3000,confidence=.999,refineIters=15)
    if T is None or inliers.sum()<9:
        return "no_fit"
    i = inliers.ravel().astype(bool)
    a,b = a[i],b[i]
    scale = np.linalg.norm(T[0,:2])
    if not 1.35<=scale<=2.7:
        return "scale"
    err = np.linalg.norm(a@T[:,:2].T+T[:,2]-b,axis=1)/scale
    # Require some surrounding support and low residual relative to one pen width.
    if np.median(err)>2.8 or np.linalg.norm(np.mean(a-center,axis=0))>330:
        return "residual"
    return T, dict(points=len(a),scale=round(scale,5),err=round(float(np.median(err)),4),
                   matrix=" ".join(f"{z:.9f}" for z in T.ravel()))


def second(pg):
    x,y = correspond(pg)
    print(pg,len(x),"global landmarks")
    sites,obs = metadata()
    for k,r in sites.items():
        if "rephoto" not in r["purpose"] or r["image"]!=pg:
            continue
        kpos = local(k)
        if isinstance(kpos,str):
            yield k, kpos, None
            continue
        _,param = kpos
        reg = align(param,x,y)
        if isinstance(reg,str):
            yield k,reg,None
            continue
        T,info=reg
        z0=crop(scan(pg),param)
        z1=crop(scan(pg+"-psc"),param,T)
        yield k, info, (z0,z1)


if __name__=="__main__":
    for k,info,q in second("f8r"):
        if not q:
            print(k,info)
            continue
        z = [measure(*p)for p in q]
        print(k,info["points"],info["err"],
              [tuple(round(u[n] or 0,2) for n in ("span","height","bar")) if type(u)==dict else u for u in z])
