"""Photographic sensitivity of the four-way readout. No use of text identity in the registration."""
from result100 import *
from zones100 import regular
import cv2

def scans(out):
    cv2.setNumThreads(1)
    original=file("1006187.jpg","2bf46dbeaaaab4a97075f46f503582da0eef2b352eb92277d7a3b6db1a3a0b8c")
    src=cv2.imread(str(original),0)
    records=[dict(file=original.name,sha256=sha256(original.read_bytes()).hexdigest(),
             url="https://collections.library.yale.edu/iiif/2/1006187/full/full/0/default.jpg")]
    def older(z,i0,j0,rows,cols):
        old=np.zeros((rows*256,cols*256),np.uint8)
        for i in range(rows):
            for j in range(cols):
                stem=f"f57v_{z}_{i0+i}_{j0+j}"
                f=PLACE/"davies"/(stem+".webp")
                records.append(dict(file="davies/"+f.name,sha256=sha256(f.read_bytes()).hexdigest(),
                     url="https://voynich.jasondavies.com/"+stem.replace("_","/")+".webp"))
                old[256*i:256*i+256,256*j:256*j+256]=cv2.imread(str(f),0)
        return old
    old=older(3,0,0,5,5)
    centre=older(5,8,9,2,3)
    save_csv(out/"scans.csv",records)
    return src,old,centre

def normalize(source):
    return cv2.createCLAHE(clipLimit=2.,tileGridSize=(16,16)).apply(source)

def register(src,old):
    scale=.38
    new=cv2.resize(src,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA)
    sift=cv2.SIFT_create(contrastThreshold=.028)
    f1,v1=sift.detectAndCompute(normalize(new),None)
    f2,v2=sift.detectAndCompute(normalize(old),None)
    raw=cv2.BFMatcher().knnMatch(v1,v2,k=2)
    a,b=map(np.array,zip(*[(f1[u.queryIdx].pt,f2[u.trainIdx].pt) for u,v in raw if u.distance<.72*v.distance]))
    a=(a+.5)/scale-.5
    cv2.setRNGSeed(100035)
    m,k=cv2.estimateAffine2D(a,b,ransacReprojThreshold=4.,maxIters=5000,confidence=.999,refineIters=15)
    error=np.linalg.norm(a@m[:,:2].T+m[:,2]-b,axis=1)[k.ravel()!=0]
    assert len(error)>=60 and np.median(error)<2
    return m,dict(matches=len(a),inliers=len(error),median=np.median(error),affine=m.tolist())

def fit_sigil(src,dest,m,xy,half,offset,display_scale=1,corner=(0,0)):
    a=m[:,:2]*display_scale
    b=(m[:,2]+.5)*display_scale-.5-corner
    target=xy@a.T+b
    w=2*half+1
    r=half+offset
    padded=cv2.getRectSubPix(dest,(2*r+1,2*r+1),tuple(target.astype(np.float32)))
    # The geometric centre may be fractional. Warp only this patch.
    warp=np.column_stack((a,np.full(2,half)-xy@a.T))
    blur=max(.25,.46/np.linalg.norm(a[:,0]))
    sample=cv2.warpAffine(cv2.GaussianBlur(src,(0,0),blur),warp,(w,w),flags=cv2.INTER_LINEAR)
    fit=cv2.matchTemplate(padded,sample,cv2.TM_CCOEFF_NORMED)
    j,i=np.unravel_index(np.argmax(fit),fit.shape)
    # Quadratic interpolation, never more than half a pixel per coordinate.
    def fine(row,k):
        if k==0 or k==len(row)-1:
            return 0.
        x,y,z=row[k-1:k+2].astype(float)
        return (x-z)/(2*(x+z-2*y)) if max(x,z)<y else 0.
    tweak=[fine(fit[j,:],i),fine(fit[:,i],j)]
    jump=np.array([i-offset,j-offset])+tweak
    return target+jump,dict(ncc=fit[j,i],dx=jump[0],dy=jump[1],clipped=int(np.max(abs(jump))>=offset))

def older_ring(src,dest,detail,data):
    m,meta=register(src,dest)
    crop=np.array([2304,2048])
    observed=point(data)
    centers=[]
    rows=[]
    for j,xy in enumerate(observed):
        xy2,d=fit_sigil(src,dest,m,xy,20,10)
        centers.append(xy2)
        rows.append(dict(id=j+1,x=xy[0],y=xy[1],old_x=xy2[0],old_y=xy2[1],**d))
    axes={}
    central=[]
    for k,xy in {**AXES,"fitted_2014":(1712.12,1536.80)}.items():
        xy2,d=fit_sigil(src,detail,m,np.array(xy),63,35,4,crop)
        axes[k]=(xy2+crop+.5)/4-.5
        central.append(dict(label=k,x=xy[0],y=xy[1],x2004=xy2[0]+crop[0],y2004=xy2[1]+crop[1],**d))
    meta["centre"]=central
    meta["centroids"]=dict(minimum_ncc=min(d["ncc"] for d in rows),
               median_ncc=float(np.median([d["ncc"] for d in rows])),clipped=sum(d["clipped"] for d in rows))
    old_centres=np.array(centers)
    # Re-express the 2004 geometry in isotropic units of length comparable to Yale pixels.
    ratio=np.median(np.linalg.norm(old_centres-axes["tsv"],axis=-1))/925
    def unit(q):
        return (q-axes["tsv"])/ratio+CENTER
    c=unwrap(theta(old_centres,axes["tsv"]))
    c+=360*round((data[0]-c[0])/360)
    meta["ratio"]=ratio
    return rows,meta,geometry(c),{k:unit(v) for k,v in axes.items()}

def harmonic(src):
    angles=np.arange(1440)*.25
    a=np.radians(angles)
    z=np.column_stack((np.ones(len(a)),np.sin(a),-np.cos(a),np.cos(2*a),np.sin(2*a)))
    rows=[]
    for nominal in (514,601,677,780,872,985,1070,1185):
        r=nominal+np.arange(-32,33)
        polar=point(angles[:,None],CENTER,r[None,:,None])
        p=cv2.remap(src,polar.astype('float32'),None,cv2.INTER_LINEAR).astype('float32')
        p=cv2.GaussianBlur(p,(0,0),1.,sigmaY=6)
        q=cv2.GaussianBlur(p,(0,0),5.,sigmaY=6)-p
        ix=np.argmax(q,axis=1)
        y=r[ix]
        mask=(q.max(1)>=6)&(ix>3)&(ix<len(r)-4)
        wt=mask.astype(float)
        # Cauchy iteratively reweighted least squares to suppress radial peaks on glyphs.
        for _ in range(20):
            beta=np.linalg.lstsq(z*wt[:,None],y*wt,rcond=None)[0]
            err=y-z@beta
            wt=mask/np.sqrt(1+(err/3.)**2)
        radius,x,yc,u,v=beta
        rows.append(dict(circle=nominal,accepted=mask.sum(),support_3px=int((mask&(np.abs(err)<=3)).sum()),
                    median_px=np.median(abs(err[mask])),radius=radius,cx=CENTER[0]+x,cy=CENTER[1]+yc,
                    cos_2=u/radius,sin_2=v/radius))
    u,v=np.median([[d["cos_2"],d["sin_2"]] for d in rows],axis=0)
    # unit vector (sin a,-cos a), radial excess u*cos(2a)+v*sin(2a).
    # Remove its symmetric strain to first order.
    correct=np.array([[1+u,v],[v,1-u]])
    return rows,correct

def ink(src):
    # Only the listed arc, not the adjacent words. Exclude circular outlines.
    rows=[]
    for j,(left,right) in enumerate(positions()):
        angles=np.arange(left,right,1/16.)
        polar=point(angles[:,None],CENTER,np.arange(883,963)[None,:,None])
        p=cv2.remap(src,polar.astype('float32'),None,cv2.INTER_LINEAR).astype('float32')
        depth=np.maximum(np.median(p)-22.-p,0).sum(axis=1)
        accum=depth.cumsum()
        assert accum[-1]>100
        med=angles[np.searchsorted(accum,accum[-1]/2)]
        rows.append(dict(index=j+1,mid=(left+right)/2,ink=med,shift=med-(left+right)/2))
    return rows,np.array([d["ink"] for d in rows])

def run(out):
    out.mkdir()
    src,old,small=scans(out)
    data=positions().mean(1)
    rows,meta,bases,old_axes=older_ring(src,old,small,data)
    save_csv(out/"register.csv",rows)
    save(out/"second.json",meta)
    print(meta["centroids"],meta["inliers"],meta["median"],meta["centre"])
    circles,mat=harmonic(src)
    save_csv(out/"circles.csv",circles)
    for c in circles:
        print(c["circle"],c["support_3px"],np.round([c["radius"],c["cx"],c["cy"],c["median_px"]],2))
    def linear(z):
        return (np.array(z)-CENTER)@mat.T+CENTER
    records,weighted=ink(src)
    save_csv(out/"centres.csv",records)
    print("linear",mat,"max change",np.max(abs(weighted-data)))
    lim,v=geometry(data)
    models=dict(affine=(lim,linear(v),{k:linear(x) for k,x in AXES.items()}),
                earlier=(*bases,old_axes),ink=(*geometry(weighted),AXES))
    summary=[]
    for name,(ang,points,axes) in models.items():
        w=compare_all(out/name,ang,points,axes,CENTER,full=False)
        rows=regular(ang,points)
        save_csv(out/name/"regular.csv",rows)
        summary.append(dict(model=name,mark_count=w["pivots"]["flower"]["quality"]["teeth"],
              maximum_lo=w["maximum"]["lower"],maximum_hi=w["maximum"]["upper"],
              gap_68=rows[0]["lower"],gap_72=min(s["lower"] for s in rows[1:]),
              slack_lo=w["margin"]["lower"],slack_hi=w["margin"]["upper"]))
    save_csv(out/"diagnostics.csv",summary)
    save(out/"affine.json",dict(transform=mat.tolist(),around=CENTER))

if __name__=="__main__":
    run(Path(sys.argv[1]))
