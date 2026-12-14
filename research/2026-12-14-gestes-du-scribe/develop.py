"""Type-based development successor to the original frequency-sensitive reader."""
import sys
import contexts
from data89 import create


def types(q,r,s,key):
    # Compare counts of distinct outside forms, not document-local repetitions.
    x=contexts.assay(set(q),set(r),set(s),key)
    return dict(tokens_left=len(r),tokens_right=len(s),tokens_query=len(q),**x)


def trials(out,books):
    rows=[]
    logs=[]
    for book in books:
        first,second,meta=contexts.books(book)
        ref,hidden=contexts.paths(first),contexts.paths(second)
        logs.append(meta)
        for num,(a,b,c) in enumerate(contexts.pairs(book,ref,hidden),1):
            key=book+"/"+str(num)
            for kind in contexts.MASKS:
                w=c if kind=="decoy" else b if kind.endswith("minority") else a
                q=hidden[w]
                preferred=""
                if kind.startswith("position"):
                    preferred=num%2
                    rng=contexts.np.random.default_rng(contexts.seed(key+" priority "+kind))
                    q=[r for r in q if contexts.side(r)==preferred or rng.random()<.25]
                gold=0 if kind in ("decoy","collision") else 1 if w==a else 2
                s=ref[a] if kind=="collision" else ref[b]
                result=types(q,ref[a],s,key)
                rows.append(dict(book=book,index=num,control=kind,first=a,second=b,
                            hidden=w if kind!="collision" else "?",preferred=preferred,
                            answer=gold,**result,correct=int(result["choice"]==gold)))
    summary=contexts.summaries(rows,books)
    contexts.dump(out/"decision.json",dict(pass_controls=all(r["passed"]for r in summary if r["book"]=="all"),
                                      swapped=len(rows),sources=logs))
    contexts.table(out/"episodes.csv",rows)
    contexts.table(out/"scores.csv",summary)


if __name__=="__main__":
    trials(create(sys.argv[2]),{"development":contexts.DEV,"held":contexts.FINAL}[sys.argv[1]])
