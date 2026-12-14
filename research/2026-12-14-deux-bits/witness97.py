"""Export the suffix permutations already counted, checking the local inventories."""
from paths97 import *

def run(folder):
    folder.mkdir()
    prior=load(HERE/"resultats/03-test/scores.csv")
    ledger=[]
    for k in [1,2]:
        info,=[r for r in prior if r["corpus"]=="ZL" and r["units"]=="benches" and int(r["memory"])==k]
        mode="benches"
        g,orig,training=positions(content("ZL"),k,mode)
        rng=random.Random(974499)
        other=[seq.copy()for seq in orig]
        rows=[]
        for (pg,sheet,ab,role,n,block),items in g.items():
            left=[r[0]for r in items]
            right=[r[1]for r in items]
            if min(len(set(left)),len(set(right)))<2:
                continue
            assert all(split("".join(a+block+b),mode)==a+block+b for a in left for b in right)
            draw=rng.sample(range(len(items)),len(items))
            for j,(a,b,s,p,loc) in enumerate(items):
                _,donor,t,q,locus=items[draw[j]]
                assert orig[s][p]==a+block+b
                alt=a+block+donor
                other[s][p]=alt
                rows.append(dict(memory=k,page=pg,locus=loc,role=role,segment0=s,word1=p+1,pivot=".".join(block),
                               from_locus=locus,from_segment0=t,from_word1=q+1,
                               before="".join(orig[s][p]),after="".join(alt),
                               attested_before=int(orig[s][p]in training),attested_after=int(alt in training)))
        assert len(rows)==int(info["eligible"])
        def inv(words):
            # Preserve page, local place on a segment and length.
            return Counter((r["page"],r["role"],len(seq),i,seq[i:i+k+1])
                           for r in rows for seq in [split(r[words],mode)] for i in range(len(seq)-k))
        assert inv("before")==inv("after")
        before=pairs(t for w in orig for t in parts(w,mode,"space"))
        after=pairs(t for w in other for t in parts(w,mode,"space"))
        assert before==after
        tally=dict(memory=k,eligible=len(rows),space_bigrams=sum(before.values()),
                   changed=sum(r["before"]!=r["after"]for r in rows),
                   hits=sum(r["attested_before"]for r in rows),after=sum(r["attested_after"]for r in rows))
        assert tally["changed"]==int(info["different"])
        assert tally["hits"]==int(info["observed"])
        assert tally["hits"]-tally["after"]==int(info["all_hits"])-int(info["shuffled"])
        ledger.append(tally)
        save(folder/f"transfer-{k}.csv",rows)
    dump(folder/"proof.json",ledger)
    print(ledger)

if __name__=="__main__":
    run(Path(sys.argv[1]))
