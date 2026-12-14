"""Cross-check tables and space upper bounds by literal concatenation and substring DP."""
from proof import *
BASE=OUT/'05-espaces'


def test():
    banks=defaultdict(dict)
    for path in [OUT/'02-lectures',OUT/'03-feuillets']:
        for row in read(path/'sets.csv'):
            banks[row['sample']][row['word']]=int(row['count'])
    for path in sorted((OUT/'04-constructions/solutions').glob('*.json')):
        target=load(path)
        u,p,s=(set(target['table'][k]) for k in 'UPS')
        direct=u|{a+b for a in p for b in s}
        assert set(target['absent'])==set(banks[target['sample']])-direct
        assert target['observed']['tokens_lost']==sum(banks[target['sample']][w] for w in target['absent'])
    report={}
    for name in ['fixed','free']:
        bank=banks['all-lines']
        r=load(BASE/(name+'-table.json'))
        u,p,s=(set(r['table'][k]) for k in 'UPS')
        code=Counter(u)
        for a,b in itertools.product(p,s):
            code[a+b]+=1
        costs=[]
        types=Counter()
        count=Counter()
        evidence=read(BASE/(name+'-restored.csv'))
        assert sorted(bank)==sorted(z['word'] for z in evidence)
        for z in evidence:
            w=z['word']
            n=bank[w]
            parts=z['restored'].split()
            assert ''.join(parts)==w and all(code[t] for t in parts)
            d=[-1]+[10**6]*len(w)
            for i in range(len(w)):
                for j in range(i+1,len(w)+1):
                    if code[w[i:j]]:
                        d[j]=min(d[j],d[i]+1)
            assert len(parts)-1==d[-1] and d[-1]*n==int(z['inserted'])
            costs.append(n*d[-1])
            types[code[w]]+=1
            count[code[w]]+=n
        assert sum(costs)==r['report']['blanks']
        examples={}
        for x in ['daiin','chedy','qokeedy']:
            examples[x]=[x]*int(x in u)+[x[:j]+'+'+x[j:] for j in range(1,len(x)) if x[:j] in p and x[j:] in s]
        report[name]=dict(types=types,tokens=count,blanks=sum(costs),examples=examples)
    print(report)
    dump(BASE/'crosscheck.json',report)


if __name__=='__main__':
    test()
