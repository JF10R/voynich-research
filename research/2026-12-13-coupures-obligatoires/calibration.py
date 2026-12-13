"""Generate four new pairs of passages and evaluate a blind rule on each with real word lengths."""
from collections import Counter
from itertools import chain
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import argparse
import json
import re
import zipfile

from hull import hull,solution,cutset
from inspect_code import check,decodable,instant
import toy
from resources import (PREVIOUS, FRESH, MORE, BOOKS, MODES, LETTRES, mark, digest, normaliser,
                       check_pin, read_csv, rows, save, results, packetize, units)
from channels import reference_texts
from hidden import ref_index,find_ref
from reader import matrix,prepare,trial,compare
from notices import trim
from extension import steps

SEED=3649201
KEYS={
    "ordinary": list("abcdefghijklmnopqrstuv"),
    "prefix": list("abcdefghij")+["ka","kb","kc","kd","ke","kf","lg","lh","lia","lib","ljc","ljd"],
    "delayed":["a","ba","bb","c","cd","dd"]+list("efghijklmnopqrst"),
}
KEYS["suffix"]=[x[::-1] for x in KEYS["prefix"]]


def source(k):
    lang,fn,sha=BOOKS[k]
    if lang=="latin":
        with zipfile.ZipFile(MORE/"latin-library.zip") as z:
            target,=[v for v in z.namelist() if v.endswith("/"+fn)]
            assert len(target.split("/"))==2
            raw=z.read(target)
    else:
        raw=(FRESH/fn).read_bytes()
    assert digest(raw)==sha
    s=raw.decode("utf-8-sig")
    if lang=="italien":
        a,b=(288,7000) if k=="villani" else (71,10000)
        s="\n".join(s.splitlines()[a-1:b])
    return [x for w in re.findall(r"[^\W\d_]+",s) if (x:=normaliser(w))]


def passages(refs):
    check_pin(MORE/"latin-library.zip")
    model=[t[0] for v in refs.values() for t in v.values()]
    index=ref_index(model)
    previous=set()
    for k,(lang,fn,sha) in BOOKS.items():
        ws=source(k)
        for offset in range(1000,len(ws)-2499,500):
            fit,transfer=ws[offset:offset+1600],ws[offset+1900:offset+2500]
            parts=["".join(l) for l in (fit,transfer)]
            if any(find_ref(index,model,t) is not None for t in parts):
                continue
            a,b=({t[i:i+80] for i in range(len(t)-79)} for t in parts)
            if a&b or (a|b)&previous:
                continue
            previous.update(a|b)
            yield dict(book=k,lang=lang,file=fn,sha256=sha,start=offset,test=offset+1900,
                       fit_letters=len(parts[0]),test_letters=len(parts[1]),
                       words=mark([fit,transfer])),[fit,transfer]
            break
        else:
            raise ValueError("No non-overlapping pair for "+k)


def permute(part,rng):
    shuffled=list("".join(part))
    rng.shuffle(shuffled)
    return ["".join(shuffled.pop() for _ in w) for w in part]


def encrypt(plain,key):
    truth={w:tuple(key[c] for c in w) for w in set(chain.from_iterable(plain))}
    cipher=[["".join(truth[w]) for w in seq] for seq in plain]
    boundaries={"".join(x):x for x in truth.values()}
    back={v:k for k,v in key.items()}
    assert len(boundaries)==len(truth) and len(back)==len(key)
    test=solution(key.values(),boundaries)
    assert test==boundaries
    assert [["".join(back[c] for c in test[w]) for w in part] for part in cipher]==plain
    return cipher,boundaries


def segment(pair,mode,truth):
    fit,test=pair
    proof=hull(fit,mode)
    inferred=solution(proof["base"],fit+test)
    check(fit,proof,inferred)
    data={}
    for part,words in zip(("fit","test"),pair):
        gold=hit=unknown=exact=covered=false=0
        for w in words:
            expected=truth[w]
            a=cutset(expected)
            b=cutset(inferred[w] or ())
            gold+=len(a)
            hit+=len(a&b)
            false+=len(b-a)
            unknown+=int(inferred[w] is None)
            exact+=int(inferred[w]==expected)
            covered+=len(a) if inferred[w] else 0
        assert false==0
        data.update({part+"_"+k:v for k,v in dict(gold=gold,hits=hit,false=false,uncovered=unknown,
                                                     exact=exact,covered_cuts=covered).items()})
    return dict(mode=mode,types=len(proof["base"]),dictionary=mark(proof["base"]),**data),inferred


def read(pair,plain,parsed,model):
    if not all(parsed.values()):
        return dict(attempt=0,correct="",accuracy="",whole=0,calls=0,bits="",gain="",total=""),{}
    bags=[units(packetize([part]),parsed) for part in pair]
    ref=["".join(u) for u in packetize([plain[1]])]
    score,meta,key=trial(bags,model)
    report=compare(bags[1],key,ref)
    return dict(attempt=1,correct=report["correct"],accuracy=report["accuracy"],whole=report["whole"],
                calls=score["calls"],bits=score["bits"],gain=score["gain"],total=report["at_risk"]),dict(
                    scores=score,reader=meta,assignments=key)


def fixture(book,lang,plain,kind,seed,model):
    codes=KEYS[kind]
    assert len(codes)==len(set(codes))==22 and decodable(codes)
    assert instant(codes)==(kind in ("prefix","ordinary"))
    assert instant(codes,True)==(kind in ("suffix","ordinary"))
    rng=Random(seed)
    key=dict(zip(LETTRES,rng.sample(codes,len(codes))))
    for flag,material in (("positive",plain),("shuffled",[permute(part,rng) for part in plain])):
        blocks,oracle=encrypt(material,key)
        lab=book+"-"+kind+"-"+flag
        entry=dict(id=lab,lang=lang,book=book,family=kind,case=flag,seed=seed,
                   table=mark(key),cipher=mark(blocks),witness=mark(oracle))
        if kind in ("prefix","ordinary"):
            chosen=codes[:9]
            possible=steps(set(oracle),chosen)
            assert possible["status"]=="yes"
            assert instant(possible["codes"]) and all(solution(possible["codes"],oracle).values())
            if kind=="prefix":
                assert steps(set(oracle)|{"k"},chosen+["ka"])["status"]=="no"
        for mode in MODES:
            if mode!="free" and kind not in (mode,"ordinary"):
                continue
            result,parsed=segment(blocks,mode,oracle)
            if mode=="free":
                reader,extra=read(blocks,material,parsed,model)
                success=int(reader["calls"] and reader["accuracy"]>=.95 and result["test_exact"]==600)
                yield dict(**entry,**result),dict(**entry,**reader,success=success),extra
            else:
                yield dict(**entry,**result),None,None


def run(out):
    if not __debug__:
        raise ValueError("Enable assertions")
    results(out)
    save(out/"mechanical.json",toy.exhaustive())
    books,stats=trim(reference_texts())
    assert [s["sha256"] for s in stats]==[s["sha256"] for s in read_csv(PREVIOUS/"notices/prefixes.csv")]
    ref=matrix(books)
    texts=[]
    cuts=[]
    scores=[]
    detail={}
    with TemporaryDirectory() as tmp:
        models=prepare(tmp,ref)
        for i,(meta,pair) in enumerate(passages(ref)):
            texts.append(meta)
            for j,family in enumerate(KEYS):
                for a,b,c in fixture(meta["book"],meta["lang"],pair,family,SEED+100*i+j,models[meta["lang"]]):
                    cuts.append(a)
                    if b is not None:
                        scores.append(b)
                        detail[b["id"]]=c
                        print(b["id"],a["types"],a["test_exact"],a["test_uncovered"],b["accuracy"],flush=True)
    allow=[]
    for lang in sorted(models):
        positive=[r for r in scores if (r["lang"],r["case"])==(lang,"positive")]
        shuffled=[r for r in scores if (r["lang"],r["case"])==(lang,"shuffled")]
        assert len(positive)==len(shuffled)==8
        passed=sum(d["success"] for d in positive)
        alerts=sum(d["calls"] for d in shuffled)
        allow.append(dict(lang=lang,cases=8,passed=passed,alerts=alerts,accepted=int(passed==8 and not alerts)))
    rows(out/"sources.csv",texts)
    rows(out/"cuts.csv",cuts)
    rows(out/"reading.csv",scores)
    rows(out/"decisions.csv",allow)
    save(out/"details.json",detail)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    run(**vars(p.parse_args()))
