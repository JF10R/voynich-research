"""Small deterministic checks on the border score, counterfactuals and ties."""
from fractions import Fraction
from itertools import permutations
from math import isclose,log,sqrt
import numpy as np
from border92 import Border,auc,groups,partners,weighted_bootstrap
from latin92 import bijection
from calibration92 import permute,bound


def run():
    model=Border([[tuple(s) for s in ("ab","ac","","ba","aa")],[("c",),("a",)]])
    assert (model.N,model.M)==(4,3)
    assert model.inside=={("a","b"):1,("a","c"):1,("b","a"):1,("a","a"):1}
    assert model.space=={("b","a"):1,("a","a"):1,("c","a"):1}
    assert model.score("b","b")==.5
    assert model.score("a","b")==.75
    assert model.score("b","a")==float(Fraction(9,20))
    assert model.has_word("a","c")==1 and model.has_word("a","x")==0
    positive=[1,2,2,4]
    negative=[1,1,3,4,4]
    assert auc(positive,negative)==sum((a>b)+.5*(a==b) for a in positive for b in negative)/20
    x=[dict(scan=n,kind=t,T=v) for n in (1,2) for t,v in zip("IS",(1,0))]
    assert weighted_bootstrap(x,99,9201)["lower"]==1
    y=[dict(a=t,b=u,T=model.score(t,u)) for t,u in zip("accb","baaa")]
    s=partners(model,y,[1]*4,9999,9201)
    scores=[sum(model.score(a["a"],b["b"]) for a,b in zip(y,z))/4 for z in permutations(y)]
    assert isclose(s["expected"],sum(scores)/len(scores))
    assert abs(s["p"]-sum(q>=scores[0]-1e-10 for q in scores)/len(scores))<.025
    assert partners(model,[y[0]],[1],19,28)==dict(n=0)
    t=[]
    for j,h in enumerate((5,18,19,50,60)):
        t.append(dict(scan=1,y=h,left="u",right="r",kind="S",line=j+2))
    d=list(bijection("sample",t,[t[0],t[1],t[3]]))
    assert len(d)==6
    assert sum(x["match"]=="complete" for x in d)==2
    assert sum(x["match"]=="ambiguous" for x in d)==3
    assert sum(x["match"]=="unpaired" for x in d)==1
    assert permute(np.ones(32),9999,922)<.01
    assert permute(-np.ones(32),9999,922)==1
    assert permute(np.zeros(32),9999,922)==1
    assert bound(0,.9,32)==sqrt(log(100)/64)/.9
    assert bound(.99,.9,32)==1
    assert len(groups(range(3)))==3
    print("Known labels, unpaired observations, exchanged partners, ties and bound verified")


if __name__=="__main__":
    run()
