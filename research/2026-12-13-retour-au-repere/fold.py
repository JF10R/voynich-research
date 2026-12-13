"""Identify forced equalities of states. No assumption that the common end is the start."""
from __future__ import annotations

from collections import defaultdict, deque, Counter
from itertools import permutations, product


def complete(states,edges):
    # For each letter match rows without a target to the missing preimages in order.
    table=defaultdict(dict)
    for v,a,w in edges:
        if v in table[a]:
            assert table[a][v]==w
        table[a][v]=w
    out={}
    for a,row in sorted(table.items()):
        assert len(set(row.values()))==len(row)
        missing=iter(sorted(set(range(states))-set(row.values())))
        out[a]=[row[i] if i in row else next(missing) for i in range(states)]
        assert sorted(out[a])==list(range(states))
    return out


def follow(words,table,start=0):
    ends=[]
    covered={start}
    for word in words:
        state=start
        for a in word:
            state=table[a][state]
            covered.add(state)
        ends.append(state)
    return ends,covered


def fold(words):
    """Worklist algorithm on the forward and backward edges, merging by size."""
    parent=[0,1]
    size=[1,1]
    adj=[{},{}]
    requests=deque()
    before=2
    edges=[]
    origins=[]
    def find(v):
        while parent[v]!=v:
            parent[v]=parent[parent[v]]
            v=parent[v]
        return v
    def add(v,a,w,back):
        key=(a,back)
        old=adj[v].setdefault(key,w)
        if old!=w:
            requests.append((old,w))
    for word in words:
        assert word
        v=0
        for j,a in enumerate(word):
            if j<len(word)-1:
                w=before
                before+=1
                parent.append(w)
                size.append(1)
                adj.append({})
            else:
                w=1
            add(v,a,w,0)
            add(w,a,v,1)
            edges.append((v,a,w))
            v=w
    while requests:
        left,right=requests.popleft()
        u,v=find(left),find(right)
        if u==v:
            continue
        if size[v]>size[u]:
            u,v=v,u
        parent[v]=u
        size[u]+=size[v]
        for edge,dest in adj[v].items():
            prev=adj[u].setdefault(edge,dest)
            if prev!=dest:
                requests.append((prev,dest))
        adj[v].clear()
    canon={}
    mapping=[canon.setdefault(find(i),len(canon)) for i in range(before)]
    assert mapping[0]==0
    partial=sorted({(mapping[v],a,mapping[w]) for v,a,w in edges})
    states=len(canon)
    table=complete(states,partial)
    ends,visited=follow(words,table)
    assert set(ends)=={mapping[1]} and len(visited)==states
    return dict(states=states,start=0,end=mapping[1],edges=partial,initial_vertices=before)


def independent(words):
    """Literal partition refinement, rescanning all observed arcs after every round.

    A map of every edge's pair of endpoints in a deterministic reverse-deterministic
    automaton must factor through every round. This implementation is only for audit.
    """
    current=[0,1]
    edges=[]
    for w in words:
        a=0
        for i,x in enumerate(w):
            b=1 if i+1==len(w) else len(current)
            if b>1:
                current.append(b)
            edges.append((a,x,b))
            a=b
    rounds=0
    while True:
        eqs=defaultdict(set)
        for a,k,b in edges:
            eqs[0,k,current[a]].add(current[b])
            eqs[1,k,current[b]].add(current[a])
        links=defaultdict(list)
        for s in eqs.values():
            if len(s)>1:
                t=min(s)
                for i in s:
                    if i!=t:
                        links[t].append(i)
                        links[i].append(t)
        if not links:
            break
        group={}
        for x in sorted(links):
            if x not in group:
                queue=[x]
                while queue:
                    y=queue.pop()
                    if y not in group:
                        group[y]=x
                        queue.extend(links[y])
        current=[group.get(i,i) for i in current]
        rounds+=1
    d={}
    vals=[d.setdefault(i,len(d)) for i in current]
    return dict(states=len(d),end=vals[1],rounds=rounds,
                edges=sorted({(vals[a],x,vals[b]) for a,x,b in edges}))


def explain(words,ambient):
    """Trace a subset of paths which return forced one-state behavior on all units."""
    remaining=set(ambient)
    chosen=[]
    # A sufficient one-state subset is monotonic in added rows using the same alphabet.
    # A lower granularity pass keeps the proof independently checkable without huge ledgers.
    take=list(range(len(words)))
    if fold(words)["states"]>1:
        return []
    for chunk in [max(1,len(take)//3),max(1,len(take)//12),max(1,len(take)//50)]:
        if chunk<2:
            continue
        i=0
        while i<len(take):
            candidate=take[:i]+take[i+chunk:]
            seq=[words[j] for j in candidate]
            if candidate and set("".join(seq))==remaining and fold(seq)["states"]==1:
                take=candidate
            else:
                i+=chunk
    if len(take)<=160:
        for j in take[:]:
            small=[k for k in take if k!=j]
            seq=[words[k] for k in small]
            if small and set("".join(seq))==remaining and fold(seq)["states"]==1:
                take=small
    assert fold([words[k] for k in take])["states"]==1
    return take
