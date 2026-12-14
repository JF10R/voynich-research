"""Two upright strokes and their upper junction. Coordinates in units of 1/24 of a local body."""
from pathlib import Path
from functools import lru_cache
import numpy as np
import cv2
from data89 import HOME, read, scan

OUT = HOME / "resultats"
C = 65
OFF = 25
YR = np.arange(-OFF,131)
XR = np.arange(-C,C+1)
XX, YY = np.meshgrid(XR, YR)
SLOPES = np.arange(-.35,.351,.05)


@lru_cache(None)
def metadata():
    return {r["id"]:r for r in read(OUT/"02-inventaire/sites.csv")}, {
        a["id"]:a for a in read(OUT/"03-ancrages/anchors.csv")}


def local(k):
    site, obs = metadata()
    a = obs[k]
    if not a["height"]:
        return "neighbours"
    cx, base, slope, h, top = (float(a[m]) for m in ("cx","base","slope","height","top"))
    if not 12<=h<=37 or float(a["err"])>.29*h or float(a["extrap"])>10*h:
        return "baseline"
    top = (base-top)*24/h
    if not 49<=top<=116:
        return "top"
    return site[k]["image"], (cx,base,slope,h/24,top)


def crop(image, param, affine=None, xscale=1., yscale=1., dx=0., shift=0.):
    """Resample the original once. Optional known dimension changes for controls."""
    cx,base,slope,s,top = param
    xp = (XX + dx) * s/xscale
    yp = slope*xp - (YY-shift)*s/yscale
    if affine is None:
        x,y = cx+xp, base+yp
    else:
        (a,b,c),(d,e,f) = affine
        x = (cx+xp)*a + (base+yp)*b + c
        y = (cx+xp)*d + (base+yp)*e + f
    return cv2.remap(image,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_REFLECT_101), round(top*yscale+shift)


def ink(a):
    """Compute contrast on this band only. All convolution is downstream of masking."""
    smooth = cv2.GaussianBlur(a.astype(np.float32),(5,5),.94)
    black,white = np.percentile(smooth,[3,80])
    return np.clip((white-smooth)/max(1.,white-black),0,1.25), float(white-black)


def streaks(high, top, start):
    y = np.arange(start,max(start+9,top-10))
    mid = int(round((y[0]+y[-1])/2))
    grid = np.arange(-42,43)
    path = (grid[:,None,None] + C + SLOPES[None,:,None]*(y[None,None,:]-mid)).round().astype(int)
    raw = high[y-start,path]
    integrated = np.minimum(raw,.9).mean(axis=2) + .16*raw.mean(axis=2) - .18*np.abs(SLOPES[None,:])
    best = np.argmax(integrated,axis=1)
    profile = integrated[np.arange(len(grid)),best]
    a,b = np.triu_indices(len(grid),k=8)
    i = (b-a<=39) & (np.abs(grid[a]+grid[b])<=49)
    a,b = a[i],b[i]
    # Each vertical must be independently dark, with a valley between the axes.
    valley = np.minimum.reduce([profile[(a+b)//2+j] for j in (-1,0,1)])
    score = (profile[a]+profile[b] - .60*valley - .006*np.abs(grid[a]+grid[b])
             - .25*np.abs(SLOPES[best[a]]-SLOPES[best[b]]))
    l,r = int(a[score.argmax()]), int(b[score.argmax()])
    if min(profile[l],profile[r])<.37 or score.max()<.67:
        return None
    # Subpixel centroids at mid-height for the two uprights. Compute slopes on the same section.
    axes = []
    for j in (l,r):
        centers = grid[j]+SLOPES[best[j]]*(y-mid)
        dx = np.arange(-4,5)
        x = centers.round().astype(int)[:,None]+dx
        m = np.maximum(high[(y-start)[:,None],x+C]-.22,0)**1.2
        den = m.sum(axis=1)
        valid = den>.55
        if valid.sum()<.53*len(y):
            return None
        xh = (x*m).sum(axis=1)/np.maximum(.01,den)
        xs = xh[valid]
        yy = y[valid]-mid
        slope = float(np.clip(np.sum((xs-xs.mean())*(yy-yy.mean())) / max(1,np.sum((yy-yy.mean())**2)), -.42,.42))
        axes.append((float(np.median(xs-slope*yy)),slope))
    return mid, axes, float(score.max())


def along(axes, mid, y):
    return tuple(x+v*(y-mid) for x,v in axes)


def joint_score(a,start,mid,axes,y):
    l,r = along(axes,mid,y)
    y = np.asarray(y)
    x = np.rint(l[:,None]+(r-l)[:,None]*np.linspace(.29,.71,9)).astype(int)+C
    v = a[(y-start)[:,None],np.clip(x,0,2*C)]
    central = .75*v.mean(axis=1) + .25*v.min(axis=1)
    central[(r-l<6)|(r-l>44)] = 0.
    return central


def upper(patch, top, start=32):
    # No pixel below the mask can affect either upper endpoint.
    high,contrast = ink(patch[OFF+start:OFF+top+8])
    if contrast<14:
        return "contrast"
    fit = streaks(high,top,start)
    if fit is None:
        return "stems"
    mid, axes, strength = fit
    span = axes[1][0]-axes[0][0]
    if not 7.5<=span<=39:
        return "span_rejected"
    # Seek the cross-junction nearest the expected lower edge of the upper loop.
    y = np.arange(max(start+1,top-39),top-7)
    z = joint_score(high,start,mid,axes,y)
    evidence = np.convolve(z,[.23,.54,.23],mode="same")
    score = evidence-.008*np.abs((top-y)-20)
    best = score.argmax()
    height = None
    if evidence[best]>=.38:
        m = np.maximum(0,z-.22)*(np.abs(y-y[best])<=4)
        height = float(np.dot(m,y)/m.sum()) if m.sum() else None
    return dict(mid=mid,left=axes[0][0],right=axes[1][0],ls=axes[0][1],rs=axes[1][1],
                span=span, height=height, quality=strength, contrast=contrast,
                junction=float(evidence[best]))


def below(patch, u):
    """Run only after the upper axes have been fixed. The low bar is a locator check."""
    axes = [(u["left"],u["ls"]), (u["right"],u["rs"])]
    mid = u["mid"]
    low, _ = ink(patch[:OFF+46])
    y = np.arange(5,31)
    z = joint_score(low,-OFF,mid,axes,y)
    score = np.convolve(z,[.18,.64,.18],mode="same")
    peak = int(score.argmax())
    feet = []
    for x,s in axes:
        yi = np.arange(-14,19)
        xi = (x+s*(yi-mid)).round().astype(int) + C
        # Infer a terminal height only where an axial dark run continues at least 4 pixels.
        mass = low[(yi+OFF)[:,None],np.clip(xi[:,None]+np.arange(-3,4),0,2*C)]
        mass = np.sort(mass,axis=1)[:,-2]
        v = np.convolve((mass>.44).astype(int),np.ones(4,dtype=int),mode="valid")
        hits = yi[:len(v)][v==4]
        if hits.size==0 or hits[0]<=-14 or hits[0]>11:
            feet.append(None)
        else:
            feet.append(int(hits[0]))
    foot = sum(feet)/2 if None not in feet else None
    return dict(bridge=float(score[peak]),level=int(y[peak]),foot=foot,bar=crossing(patch,u),
                length=u["height"]-foot if u["height"] is not None and foot is not None else None)


def crossing(pic,u):
    """Bar check independent of EVA class. Find the low valley then span it with a path."""
    d,_ = ink(pic[OFF-19:OFF+39])
    x = int(round((u['left']+u['right'])/2 - (u['ls']+u['rs'])*.5*(u['mid']-19))) + C
    j = np.arange(max(9,x-7),min(2*C-10,x+8))
    f = .7*d[27:47].mean(axis=0)+.3*d[35:55].mean(axis=0)
    f = np.convolve(f,[.15,.2,.3,.2,.15],"same")
    x = int(j[np.argmin(f[j]+.012*np.abs(j-x))])
    z = d[22:49,x-6:x+7]
    e = z[:,0]
    for k in range(1,z.shape[1]):
        e = np.minimum(z[:,k],np.maximum.reduce([e,np.r_[0,e[:-1]],np.r_[e[1:],0]]))
    return float(.5*e.max()+.5*z[:,3:-3].mean(axis=1).max()-.6*z.mean(axis=0).min())


def measure(patch,top,start=32):
    u = upper(patch,top,start)
    if isinstance(u, str):
        return u
    return u | below(patch,u)


def one(k, start=32, **kw):
    pos = local(k)
    if isinstance(pos,str):
        return pos
    pg, param = pos
    return measure(*crop(scan(pg),param,**kw),start=start)
