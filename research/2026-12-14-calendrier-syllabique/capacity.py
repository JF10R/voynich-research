"""Decide whether any placement of coded labels in the supplied months is possible.

No data-dependent training. Unit IDs are anonymous, valid separately for each book.
Months are integers and graphies hashable. A singleton can fill any free day.
"""
from collections import Counter,defaultdict
from itertools import product,permutations
import re,subprocess


def solve_z3(domain,needs,supply):
    # Each code chooses one compatible syllable. Multiple codes may consume
    # the same syllable's days until the separate monthly capacities run out.
    spec=['(set-logic QF_FD)']
    names={}
    demand=defaultdict(list)
    for w,opts in domain.items():
        row=[]
        for u in opts:
            name='b'+str(len(names))
            names[name]=w,u
            spec.append('(declare-const '+name+' Bool)')
            row.append(name)
            for m,n in needs[w].items():
                demand[u,m].append((name,n))
        s=' '.join(row)
        spec.append('(assert (or '+s+'))')
        if len(row)>1:
            spec.append('(assert ((_ at-most 1) '+s+'))')
    for (u,m),pairs in demand.items():
        limit=supply[u][m]
        if sum(n for tag,n in pairs)>limit:
            coeffs=' '.join(str(n) for tag,n in pairs)
            variables=' '.join(tag for tag,n in pairs)
            spec.append(f'(assert ((_ pble {limit} {coeffs}) {variables}))')
    spec.extend(['(check-sat)','(get-value ('+' '.join(names)+'))'])
    p=subprocess.run(['z3','-in'],input='\n'.join(spec)+'\n',capture_output=True,text=True,
                     timeout=30)
    if p.stdout.startswith('unsat\n'):
        assert '(error' not in p.stdout or ('model is not available' in p.stdout
                                             and p.stdout.count('(error')==1)
        return None
    assert p.returncode==0 and p.stdout.startswith('sat\n') and '(error' not in p.stdout,p.stdout[:240]
    true_vars=re.findall(r'\((b\d+) true\)',p.stdout)
    mapping=dict(names[v] for v in true_vars)
    assert len(mapping)==len(needs)==len(true_vars)
    return mapping


def by_label(rows):
    counts=defaultdict(Counter)
    for m,vs in rows.items():
        for v in vs:
            counts[v][m]+=1
    return counts


def contains(mass,required):
    return all(mass[d]>=n for d,n in required.items())


def valid(cert,requirements,bank):
    limit=by_label(bank)
    uses=defaultdict(Counter)
    for w,need in requirements.items():
        if sum(need.values())>1:
            if w not in cert:
                return False
            uses[cert[w]].update(need)
    return all(contains(limit[x],need) for x,need in uses.items())


def decide(rows,bank):
    if any(len(v)>len(bank[m]) for m,v in rows.items()):
        return 'length',{},[]
    units=by_label(rows)
    needs={w:r for w,r in units.items() if sum(r.values())>=2}
    supply=by_label(bank)
    domain={w:[k for k,cap in supply.items() if contains(cap,r)] for w,r in needs.items()}
    if not all(domain.values()):
        return 'single',domain,[]
    # State equivalence is by unused monthly capacity, independent of syllable.
    def search(pending,cap):
        if not pending:
            return {}
        eligible={}
        for w in pending:
            opts=[k for k in domain[w] if contains(cap[k],needs[w])]
            if not opts:
                return None
            eligible[w]=opts
        w=min(pending,key=lambda j:(len(eligible[j]),-sum(needs[j].values()),str(j)))
        others=[v for v in pending if v!=w]
        seen=set()
        # Spend the least flexible values first.
        for k in sorted(eligible[w],key=lambda x:sum(cap[x].values())):
            signature=tuple(sorted((m,q) for m,q in cap[k].items() if q))
            if signature in seen:
                continue
            seen.add(signature)
            u=search(others,{**cap,k:cap[k]-needs[w]})
            if u is not None:
                u[w]=k
                return u
        return None
    mapping=search(list(needs),supply) if len(needs)<=8 else solve_z3(domain,needs,supply)
    if mapping is not None:
        assert valid(mapping,needs,bank)
        return 'ok',domain,mapping
    return 'joint',domain,[]


def brute(rows,bank):
    if any(len(v)>len(bank[m]) for m,v in rows.items()):
        return False
    codes=[w for m in rows for w in rows[m]]
    ways=[permutations(bank[m],len(v)) for m,v in rows.items()]
    for seq in product(*ways):
        table={}
        pairs=zip(codes,(u for part in seq for u in part),strict=True)
        if all(table.setdefault(w,x)==x for w,x in pairs):
            return True
    return False
