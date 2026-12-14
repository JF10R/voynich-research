"""Necessary and sufficient feasibility if order is entirely free."""
from sources110 import *
from functools import cache


def allocation(board,codes):
    needs=defaultdict(Counter)
    for q,tag in codes.items():
        b,_=board.index[q]
        needs[tag][board.owner[b]]+=1
    cap={s:Counter(v) for s,v in board.rules.items()}
    choices={k:[t for t in ASTRA if all(cap[s][t]>=v for s,v in d.items())] for k,d in needs.items()}
    if not all(choices.values()):
        return None
    solution={}
    remaining=sorted(needs,key=lambda k:(len(choices[k]),-sum(needs[k].values())))
    def search(i):
        if i==len(remaining):
            return True
        k=remaining[i]
        d=needs[k]
        for t in choices[k]:
            if all(cap[s][t]>=n for s,n in d.items()):
                for s,n in d.items():
                    cap[s][t]-=n
                solution[k]=t
                if search(i+1):
                    return True
                solution.pop(k)
                for s,n in d.items():
                    cap[s][t]+=n
        return False
    if not search(0):
        return None
    assert len(solution)==len(needs)
    return solution


def check_capacity():
    # Two synthetic signs of three or four places. Enumerate all
    # order-free assignments directly, and compare 120 shuffled patterns.
    from layout import Board
    rng=random.Random(11007)
    tests=admitted=0
    for a,b in [('SJH','HLM'),('JJS','HHM'),('SJMJ','HLSJ'),('LLMV','SSVH')]:
        rules={0:a,1:b}
        groups={i:[[(i,t) for t in range(len(seq))]] for i,seq in rules.items()}
        board=Board(groups,rules)
        values=set((''.join(x)+''.join(y)) for x,y in itertools.product(itertools.permutations(a),itertools.permutations(b)))
        for _ in range(120):
            keys=[rng.randint(1,8) for i in board.index]
            reference=any(len(set(zip(keys,v)))==len(set(keys)) for v in values)
            actual=allocation(board,dict(zip(board.index,keys)))
            assert reference==(actual is not None)
            admitted+=reference
            tests+=1
    return dict(checked=tests,accepted=admitted)
