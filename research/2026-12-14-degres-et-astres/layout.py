"""Exact feasibility by intersections of local orientation and placement bitsets."""
from sources110 import *


def bit(m):
    return (m&-m).bit_length()-1


def views(degrees,hole=None,slide=False):
    n=len(degrees)
    for direction in (1,-1):
        for first in range(n):
            v=tuple(degrees[(first+direction*j)%n] for j in range(n))
            if slide and hole is not None:
                for h in range(n-1):
                    w=list(v)
                    w.insert(hole,w.pop(h))
                    yield tuple(w)
            else:
                yield v


def starts(width):
    """All orders modulo cycling the blocks to begin with block zero."""
    total=sum(width)
    for p in itertools.permutations(range(1,len(width))):
        for first in range(total):
            cursor=first
            x=[None]*len(width)
            for j in (0,)+p:
                x[j]=cursor
                cursor=(cursor+width[j])%total
            assert cursor==first
            yield tuple(x)


class Block:
    def __init__(self,path,block,rule,width,hole,slide):
        n=len(rule)
        self.openings=[]
        self.rows=[]
        self.masks=[defaultdict(int) for _ in range(width)]
        self.map=[]
        # Enumerate distinct value strings per start, retaining one witness.
        for start in range(n):
            paths=sum(1<<k for k,t in enumerate(path) if t[block]==start)
            assert paths
            chunk=tuple((start+j)%n for j in range(width))
            seen=set()
            begin=len(self.rows)
            for v in views(chunk,hole,slide):
                val=''.join(rule[d] for d in v)
                if val in seen:
                    continue
                seen.add(val)
                row=1<<len(self.rows)
                self.rows.append(v)
                for j,c in enumerate(val):
                    self.masks[j][c]|=row
            rows=(1<<len(self.rows))-(1<<begin)
            self.openings.append((rows,paths))
        self.all=(1<<len(self.rows))-1
        self.patterns={}

    def options(self,indexes):
        marks=tuple(sorted(indexes))
        if marks not in self.patterns:
            opts=dict(self.masks[marks[0]])
            for x in marks[1:]:
                opts={k:v&self.masks[x].get(k,0) for k,v in opts.items()}
            self.patterns[marks]={c:v for c,v in opts.items() if v}
        return self.patterns[marks]

    @lru_cache(maxsize=20000)
    def supported(self,allowed):
        # Distinct starts partition the rows of one block, but share sign paths.
        return sum(r for r,p in self.openings if p&allowed)

    @lru_cache(maxsize=25000)
    def paths(self,left):
        if left==self.all:
            return -1
        out=0
        for r,p in self.openings:
            if r&left:
                out|=p
        return out


class Board:
    def __init__(self,groups,rules,slide=False):
        self.rules=rules
        self.groups=groups
        self.slide=slide
        self.blocks=[]
        self.by_sign=defaultdict(list)
        self.places={}
        self.index={}
        for s,arm in groups.items():
            widths=tuple(map(len,arm))
            assert len(rules[s])==sum(widths)
            path=list(starts(widths))
            self.places[s]=path
            for i,labels in enumerate(arm):
                b=len(self.blocks)
                for j,q in enumerate(labels):
                    assert q not in self.index
                    self.index[q]=(b,j)
                self.by_sign[s].append(b)
                hole=labels.index(GAP) if GAP in labels else None
                self.blocks.append(Block(path,i,rules[s],len(labels),hole,slide))
        self.all=tuple(b.all for b in self.blocks)
        self.owner={b:s for s,bs in self.by_sign.items() for b in bs}

    def picture(self,rows,paths):
        d={}
        for s,arm in self.groups.items():
            starts_=self.places[s][bit(paths[s])]
            for i,b in enumerate(self.by_sign[s]):
                bl=self.blocks[b]
                selected=bit(bl.openings[starts_[i]][0]&rows[b])
                assert selected>=0
                for q,k in zip(arm[i],bl.rows[selected]):
                    d[q]=k
        return d

    def legal(self,d,groups,assignment):
        for s,arm in self.groups.items():
            n=len(self.rules[s])
            seen=set()
            for seq in arm:
                block=[d[q] for q in seq]
                seen.update(block)
                variants=[block]
                if self.slide and GAP in seq:
                    x=block.pop(seq.index(GAP))
                    variants=[block[:k]+[x]+block[k:] for k in range(len(seq))]
                # There is a cut at which the values increase or decrease by one.
                valid=False
                for u in variants:
                    for direction in (1,-1):
                        broken=sum((j-i)%n!=direction%n for i,j in zip(u,u[1:]+u[:1]))
                        if broken<=1:
                            valid=True
                assert valid,(s,block)
                for q in seq:
                    if q in groups:
                        assert assignment[groups[q]]==self.rules[s][d[q]]
            assert seen==set(range(n))
        return True


class Constraints:
    def __init__(self,board,groups):
        self.board=board
        self.groups=groups
        tmp=defaultdict(lambda:defaultdict(list))
        for q,g in groups.items():
            b,j=board.index[q]
            tmp[g][b].append(j)
        self.axes={}
        self.codes={}
        arr=list(board.all)
        for code,links in tmp.items():
            ops={b:board.blocks[b].options(idx) for b,idx in links.items()}
            vals=sorted(set.intersection(*(set(v) for v in ops.values())))
            self.codes[code]={v:tuple((b,a[v]) for b,a in ops.items()) for v in vals}
            self.axes[code]=tuple(ops)
            for b,opts in ops.items():
                arr[b]&=sum(opts[v] for v in vals)
        counts=Counter(b for indexes in self.axes.values() for b in indexes)
        self.degree={c:sum(counts[b] for b in indexes)+1000*int(
                     len(indexes)>len(set(board.owner[b] for b in indexes)))
                     for c,indexes in self.axes.items()}
        self.begin=arr
        self.simple=all(arr)
        self.initial={}
        if self.simple:
            for s,bs in board.by_sign.items():
                mask=(1<<len(board.places[s]))-1
                for b in bs:
                    mask&=board.blocks[b].paths(arr[b])
                if not mask:
                    self.simple=False
                self.initial[s]=mask

    def find(self,require=None,avoid=None,witness=False):
        if not self.simple:
            return None
        choice={}
        board=self.board
        todo=[]
        for code,options in self.codes.items():
            if require and code in require:
                options={c:entries for c,entries in options.items() if c==require[code]}
            if avoid and code in avoid:
                options={c:entries for c,entries in options.items() if c!=avoid[code]}
            if not options:
                return None
            todo.append((code,options))
        todo.sort(key=lambda x:(len(x[1]),-self.degree[x[0]],-len(self.axes[x[0]])))

        def visit(todo,arr,mask):
            if not todo:
                if witness:
                    d=board.picture(arr,mask)
                    assert board.legal(d,self.groups,choice)
                    return (choice.copy(),d)
                return choice.copy()
            # Remove rows that have no compatible path. Remove values lacking
            # a row in any linked block, and rows that cannot use any such value.
            # No nonempty solution is lost. Stop at a fixed point.
            while True:
                dirty=set()
                next_todo=[]
                for key,options in todo:
                    opts={c:req for c,req in options.items()
                          if all(arr[b]&t for b,t in req)}
                    if not opts:
                        return None
                    if (len(opts)<len(options) or key in (require or {}) or key in (avoid or {})):
                        for b in self.axes[key]:
                            retained=sum(self.codes[key][c][self.axes[key].index(b)][1] for c in opts)
                            if arr[b] & ~retained:
                                arr[b]&=retained
                                dirty.add(b)
                    next_todo.append((key,opts))
                todo=next_todo
                for b in dirty:
                    s=board.owner[b]
                    mask[s]&=board.blocks[b].paths(arr[b])
                    if not mask[s]:
                        return None
                any_change=bool(dirty)
                for s,bs in board.by_sign.items():
                    if mask[s]==(1<<len(board.places[s]))-1:
                        continue
                    for b in bs:
                        supported=board.blocks[b].supported(mask[s])
                        if arr[b] & ~supported:
                            arr[b]&=supported
                            assert arr[b]
                            any_change=True
                if not any_change:
                    break
            # All singleton choices are now guaranteed by the remaining rows.
            forced={k:next(iter(opts)) for k,opts in todo if len(opts)==1}
            choice.update(forced)
            pending=[(k,v) for k,v in todo if len(v)>1]
            if not pending:
                result=visit([],arr,mask)
            else:
                i=min(range(len(pending)),key=lambda i:(
                     -(self.degree[pending[i][0]]//1000),len(pending[i][1])))
                key,options=pending[i]
                reduced=pending[:i]+pending[i+1:]
                result=None
                for c,req in options.items():
                    updated=arr.copy()
                    paths=mask.copy()
                    for b,t in req:
                        if (arr[b]&t)==arr[b]:
                            continue
                        updated[b]&=t
                        s=board.owner[b]
                        paths[s]&=board.blocks[b].paths(updated[b])
                        if not paths[s]:
                            break
                    else:
                        choice[key]=c
                        result=visit(reduced,updated,paths)
                        choice.pop(key)
                        if result is not None:
                            break
            for k in forced:
                choice.pop(k)
            return result
        return visit(todo,self.begin.copy(),self.initial.copy())

    def domains(self):
        out={c:[] for c in self.codes}
        for code,options in self.codes.items():
            for v in options:
                if self.find({code:v}) is not None:
                    out[code].append(v)
        return out

    def forced(self,solution):
        return {k:v for k,v in solution.items() if self.find(avoid={k:v}) is None}
