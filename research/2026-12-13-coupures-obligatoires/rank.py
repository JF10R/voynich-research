"""A nonzero determinant certifies a lower bound even for ambiguous dictionaries."""
from resources import HERE
import sys
sys.path.insert(0,str(HERE.parent/"2026-12-13-retour-au-repere"))
from arithmetic import basis,counts
from check import exact


def witness(items):
    first={}
    for i in items:
        first.setdefault(i.code,i.id)
    forms=sorted(first,key=lambda x:(len(x),x))
    alphabet=sorted(set("".join(forms)))
    matrix=counts(forms,alphabet)
    prime=1000003
    rows=basis(matrix,prime)
    sub=[matrix[i] for i in rows]
    cols=basis(list(zip(*sub)),prime)
    assert len(rows)==len(cols)
    minor=[[q[j] for j in cols] for q in sub]
    det=exact(minor)
    assert det%prime
    return dict(determinant=det,columns="".join(alphabet[j] for j in cols),
                words={first[forms[i]]:forms[i] for i in rows})
