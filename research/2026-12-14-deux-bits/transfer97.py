"""Transfer the fixed stopping criterion. No change of alphabet after scoring."""
from paths97 import *


def run(out,cont):
    assert all(y["passed"] for y in json.loads((cont/"gate.json").read_text()))
    out.mkdir(parents=True,exist_ok=False)
    board=[];all_details=[];ex=[];support=[]
    for ed in ('ZL','IT'):
        for code in ('benches','EVA','runs'):
            for k in (1,2):
                key=f"{ed}_{code}_{k}"
                v,d,q,t=compute(content(ed),k,code,trace=True)
                board.append(dict(corpus=ed,**v))
                for dest,src in ((all_details,d),(ex,q),(support,t)):
                    dest.extend(dict(test=key,**r)for r in src)
                print(key,v['eligible'],v['observed'],v['expected'],v['p'],v['positive_sheets'],v['sheets'],
                       v['A'],v['B'],flush=True)
    save(out/'scores.csv',board)
    save(out/'cells.csv',all_details)
    save(out/'sheets.csv',support)
    save(out/'pairs.csv',ex)
    decisions=[]
    for k in (1,2):
        a,b=[r for r in board if r["units"]=="benches" and r["memory"]==k]
        assert a["corpus"]=="ZL" and b["corpus"]=="IT"
        conditions={'p_ZL':Fraction(a['tail_ratio'])<=Fraction(1,200),
                    'IT':b['gain']>0,'A':a['A']>0,'B':a['B']>0,
                    'spread':3*a['positive_sheets']>=2*a['sheets']>0}
        decisions.append(dict(memory=k,conditions=conditions,reject=all(conditions.values())))
    dump(out/'decision.json',decisions)


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
