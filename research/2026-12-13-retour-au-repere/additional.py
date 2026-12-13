"""An explicitly reversible three-state encryption, plus small compound-modulus fixtures."""
from pathlib import Path
from itertools import product
from random import Random
import argparse

from common import AREA, STUDY, mark, read_csv, results, save
from channels import control_texts, LETTRES
from arithmetic import certify, counts
from fold import fold, independent, follow, complete
from check import verify_minors,verify_graph


def small():
    # Generate words from a compound wheel, with an independently printed step vector.
    out=[]
    for mod in (4,6,9,10,12,25):
        alphabet="abcd"
        step=dict(zip(alphabet,(1,2,-1,0)))
        words=["".join(s) for i in range(1,7) for s in product(alphabet,repeat=i)
               if sum(step[c] for c in s)%mod==2]
        assert words and len(set("".join(words)))==4
        z=certify(list(range(len(words))),counts(words,alphabet),alphabet)
        verify_minors(z,alphabet,dict(enumerate(words)))
        g=fold(words)
        assert z["status"]=="movement" and g["states"]>1
        verify_graph(words,g)
        assert all(independent(words)[k]==g[k] for k in ("end","states","edges"))
        out.append(dict(modulus=mod,step=step,terminal=2,paths=len(words),digest=mark(words),
                        graph_size=g["states"],evidence=z))
    return out


def reversible():
    rng=Random(6169973)
    letters="ABCDEFGHIJKLMNOPQRSTUV"
    # All six possible permutations of three states occur.
    moves=list(product(range(3),repeat=3))
    allowed=[p for p in moves if len(set(p))==3]
    rng.shuffle(allowed)
    perm={s:allowed[i%len(allowed)] for i,s in enumerate(letters)}
    assert any(a[b[0]]!=b[a[0]] for a in perm.values() for b in perm.values())
    cod=[dict(zip(LETTRES,rng.sample(letters,len(letters)))) for i in range(3)]
    inv=[{x:k for k,x in row.items()} for row in cod]
    records=[]
    # Known-key assurance, not material for any fitting.
    for name,text in control_texts().items():
        passage=text[-4600:-100]
        words=[]
        for i in range(0,len(passage),30):
            h=0
            msg=[]
            for c in passage[i:i+30]:
                s=cod[h][c]
                h=perm[s][h]
                msg.append(s)
            msg.append(rng.choice([z for z in letters if perm[z][h]==1]))
            words.append("".join(msg))
        decrypted=[]
        for w in words:
            h=0
            for z in w[:-1]:
                decrypted.append(inv[h][z])
                h=perm[z][h]
            assert perm[w[-1]][h]==1
        assert "".join(decrypted)==passage
        g=fold(words)
        y=independent(words)
        assert all(y[k]==g[k] for k in ("end","states","edges"))
        assert verify_graph(words,g)>=3
        records.append(dict(book=name,start=len(text)-4600,size=len(passage),lines=len(words),
                            witness=mark(words),message=mark(passage),read_back=mark("".join(decrypted)),
                            graph=mark(g),vertices=g["states"]))
    return dict(table=perm,alphabet_per_state=cod,cases=records)


def run(out):
    if not __debug__:
        raise RuntimeError("Assertions required")
    results(out)
    save(out/"composite.json",small())
    save(out/"noncommuting.json",reversible())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    run(p.parse_args().out)
