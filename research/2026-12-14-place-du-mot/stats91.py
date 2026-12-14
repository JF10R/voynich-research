"""Block-preserving geometry calculations. Each sheet contributes one vote or one mean."""
from collections import defaultdict, Counter
from itertools import combinations
from math import comb, exp
import numpy as np


def group_indices(keys):
    groups=defaultdict(list)
    for i,x in enumerate(keys):
        groups[x].append(i)
    return [np.array(row,dtype=np.int32) for row in groups.values()]


def tail(null, obs, bilateral=False):
    if bilateral:
        null=np.abs(null)
        obs=np.abs(obs)
    return (1+np.sum(null>=obs-1.e-11,axis=0))/(len(null)+1)


def paired(rows,seed=912005,draws=49999):
    vals=np.array([r["D"]-r["E"] for r in rows],dtype=float)
    sheets=group_indices([r["sheet"] for r in rows])
    if not sheets:
        return dict(n=0, sheets=0)
    avg=np.array([vals[g].mean() for g in sheets])
    signed=np.sign(avg)
    gt=int((signed>0).sum())
    lt=int((signed<0).sum())
    signs=min(1.,2.*sum(comb(gt+lt,i) for i in range(1+min(gt,lt)))/2.**(gt+lt))
    rng=np.random.default_rng(seed)
    null=(rng.choice([-1.,1.],size=(draws,len(avg)))*avg).mean(1)
    boot=avg[rng.integers(len(avg),size=(draws,len(avg)))].mean(1)
    return dict(n=len(rows),sheets=len(sheets),positive=gt,negative=lt,zero=len(avg)-gt-lt,
                mean_D=float(np.mean([r["D"] for r in rows])),
                mean_E=float(np.mean([r["E"] for r in rows])),
                mean_sheet=float(avg.mean()),median_site=float(np.median(vals)),
                interval99=np.quantile(boot,[.005,.995]).tolist(),
                p_sign=signs,p_flip=float(tail(null,avg.mean(),True)))


class Design:
    """Fixed panel and sheet map, plus precomputed signs for within-panel permutations."""
    def __init__(self,rows):
        pages=group_indices([r["page"] for r in rows])
        pages=[g for g in pages if len(g)>1]
        if not pages:
            raise ValueError("no pairs")
        self.pages=pages
        n=len(rows)
        names=[]
        ipairs=[]
        for group in pages:
            assert len({rows[i]["sheet"] for i in group})==1
            names.append(rows[group[0]]["sheet"])
            ipairs.append(list(combinations(group,2)))
        self.sheets=group_indices(names)
        panel_weight=np.zeros(len(ipairs))
        for g in self.sheets:
            panel_weight[g]=1./len(g)
        self.per_panel=np.array([len(p) for p in ipairs])
        self.panel=np.repeat(np.arange(len(ipairs)), self.per_panel)
        self.weight=np.repeat(panel_weight/self.per_panel,self.per_panel)
        self.x,self.y=np.array([p for g in ipairs for p in g]).T
        self.d=np.array([r["D"] for r in rows],float)
        self.w=np.array([[r["H"],r["V"]] for r in rows],float)
        self.g=np.array([r.get("space",0.) for r in rows],float)
        self.n=n

    def group_effect(self,z):
        starts=np.r_[0,self.per_panel.cumsum()[:-1]]
        panels=np.add.reduceat(z*self.weight[:,None],starts,axis=0)
        return np.array([panels[g].sum(axis=0) for g in self.sheets])

    def dsign(self,d):
        return np.sign(d[...,self.x]-d[...,self.y])

    def permutations(self,reps,rng):
        # Draws on a page are independent uniform permutations, shared between H and V.
        p=np.empty((reps,self.n),dtype=np.int32)
        for g in self.pages:
            p[:,g]=rng.permuted(np.tile(g,(reps,1)),axis=1)
        return p

    def wsign(self,p):
        return np.sign(self.w[p[:,self.x]]-self.w[p[:,self.y]])

    def measured(self,seed=913141,reps=49999):
        ds=self.dsign(self.d)
        true=ds[:,None]*np.sign(self.w[self.x]-self.w[self.y])
        by_sheet=self.group_effect(true)
        observed=by_sheet.mean(0)
        delta=observed[0]-observed[1]
        rng=np.random.default_rng(seed)
        coefs=ds*self.weight/len(self.sheets)
        null=[]
        for i in range(0,reps,800):
            p=self.permutations(min(reps-i,800),rng)
            null.append(np.einsum("i,kij->kj",coefs,self.wsign(p)))
        sim=np.vstack(null)
        ps=tail(sim, observed)
        pdelta=tail(sim[:,0]-sim[:,1],delta,True)
        flips=rng.choice([-1.,1.],(reps,len(self.sheets))) @ by_sheet / len(self.sheets)
        flip=tail(flips,observed)
        flip_delta=tail(flips[:,0]-flips[:,1],delta,True)
        return dict(n=self.n,informative=sum(map(len,self.pages)),pages=len(self.pages),
                    sheets=len(self.sheets),pairs=len(ds),distinct=int(np.count_nonzero(ds)),
                    H=float(observed[0]),V=float(observed[1]),difference=float(delta),
                    p_H=float(ps[0]),p_V=float(ps[1]),p_difference=float(pdelta),
                    flip_H=float(flip[0]),flip_V=float(flip[1]),flip_difference=float(flip_delta),
                    reps=reps)

    def simulated(self,seed=912806,nsim=1000,reps=1999):
        """Power conditional on actual widths. Common permutation bank across replicates."""
        rng=np.random.default_rng(seed)
        p=self.permutations(reps,rng)
        signs=self.wsign(p)
        raw=np.sign(self.w[self.x]-self.w[self.y])
        result={}
        for k,mode in enumerate(("H","V","null")):
            width=self.w[:,k%2] + self.g
            d=np.maximum(0.,rng.random((nsim,self.n))*width + rng.normal(0.,8.,(nsim,self.n)))
            if k==2:
                for g in self.pages:
                    d[:,g]=rng.permuted(d[:,g],axis=1)
            z=self.dsign(d)*self.weight/len(self.sheets)
            obs=z@raw
            h=z@np.ascontiguousarray(signs[:,:,0].T)
            v=z@np.ascontiguousarray(signs[:,:,1].T)
            a=tail(h.T,obs[:,0])
            b=tail(v.T,obs[:,1])
            dif=obs[:,0]-obs[:,1]
            c=tail((h-v).T,dif,True)
            hwin=(a<=.005)&(c<=.005)&(dif>0)
            vwin=(b<=.005)&(c<=.005)&(dif<0)
            result[mode]=dict(H=int(hwin.sum()),V=int(vwin.sum()),abstain=int((~(hwin|vwin)).sum()),
                              avg_H=float(obs[:,0].mean()),avg_V=float(obs[:,1].mean()),
                              H_signal=int((a<=.005).sum()),V_signal=int((b<=.005).sum()))
        return dict(randomizations=reps,simulations=nsim,seed=seed,results=result)


def packing(records,mode,seed=912521):
    groups=group_indices([r["sheet"] for r in records])
    w=np.array([r[mode] for r in records],float)
    space=np.array([r["space"] for r in records],float)
    d=np.array([r["D"] if r["D"] is not None else np.inf for r in records])
    guard=np.array([r["upper"] if r["D"] is not None else np.inf for r in records])
    flag=(guard+10.<(w-10.)/4.)
    def frequency(mask):
        return np.mean([np.mean(mask[...,g],axis=-1) for g in groups],axis=0)
    def bound(mean):
        return np.exp(-2.*len(groups)*np.maximum(0.,mean-.25)**2)
    freq=frequency(flag)
    rng=np.random.default_rng(seed)
    tests={}
    for name,scale in (("uniform",1.),("tight",.10)):
        test=rng.random((1000,len(w)))*scale*(w+space)
        rates=frequency(test+10.<(w-10.)/4.)
        tests[name]=dict(reject=int(np.count_nonzero(bound(rates)<=.01)),n=1000,mean=float(rates.mean()))
    known=np.isfinite(d)
    return dict(n=len(w),sheets=len(groups),known=int(known.sum()),missing=int((~known).sum()),
                tiny=int(np.count_nonzero(d<w/4.)),conservative=int(flag.sum()),
                sheet_rate=float(freq),bound=float(bound(freq)),
                fits=int((known&(d>=w+space)).sum()),fits_no_gap=int((known&(d>=w)).sum()),
                calibration=tests)
