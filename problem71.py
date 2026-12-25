"""Python 3.10+. Exact checks and explicit bijections for BCC Problem 7.1 (v1).
An order is its tuple of elements in increasing order. G has vertex set 1..n.
Edges point to the earlier vertex of a word. The rows of a tableau are tuples.
Use without python -O to keep all verification checks.
"""
from itertools import permutations, combinations, product
from functools import lru_cache
from collections import Counter
from math import factorial
def pairs(t):
    return zip(t,t[1:])
def components(g,S):
    todo=set(S)
    while todo:
        x=todo.pop(); comp={x}; queue=[x]
        for u in queue:
            for v in g[u]&todo:
                todo.remove(v);comp.add(v);queue.append(v)
        yield frozenset(comp)
def adj(n,edges):
    g={i:set() for i in range(1,n+1)}
    for u,v in edges:
        g[u].add(v);g[v].add(u)
    return g
def rel(g,order):
    # order must be a linear extension of the poset with this incomparability graph
    assert set(order)==set(g) and len(order)==len(g)
    lt={(i,j) for i,j in combinations(order,2) if j not in g[i]}
    assert all((i,k) in lt for i,j in lt for v,k in lt if j==v)
    return lt
def orient(g,w):
    seen=set();o={}
    for x in w:
        o[x]=g[x]&seen
        seen.add(x)
    return o
def ranks(o):
    @lru_cache(None)
    def f(x):return 1+max((f(y) for y in o[x]),default=0)
    return {x:f(x) for x in o}
def sinks(o):
    return frozenset(x for x in o if not o[x])
def cut(o,S):
    return {x:o[x]-S for x in o if x not in S}
def endpoint(g,H):
    ends=[x for x in H if len(g[x]&H)<=1]
    return min(ends) if ends else None
def word12(g,A,B):
    return tuple(1 if x in A else 2 for x in sorted(endpoint(g,H)
            for H in components(g,A|B) if len(H)%2))
def ballot(w,j=0):
    for t in w:
        j+=1 if t==1 else -1
        if j<0:return False
    return True
def pick(g,A,B,D):
    def priority(v):
        H=next(Q for Q in components(g,A|B|{v}) if v in Q)
        if len(g[v]&H)<=1:
            if len(H)%2 and endpoint(g,H)==v:return (1,v)
            if not len(H)%2:return (2,v)
        return (3,v)
    return min(map(priority,D))
def prefix(g,B,T):
    Z=set(B)
    for x in T:
        if g[x]&Z:break
        Z.add(x)
    return frozenset(Z)
def ptable(lt,a,b,w):
    return (all((x,y) in lt for w0 in [w[:a],w[a:a+b]] for x,y in pairs(w0))
            and all((y,x) not in lt for x,y in zip(w[:a],w[a:a+b]))
            and all((y,x) not in lt for x,y in pairs((w[a],)+w[a+b:])))
def cover(g,a,b,w):
    """0 rejected, 1 original only, 2 accepted by both definitions."""
    A=frozenset(w[:a]);B=frozenset(w[a:a+b]);T=w[a+b:]
    o=orient(g,w);r=ranks(o);key=lambda x:(r[x],x)
    if any(key(x)<=key(y) for X in [w[:a],w[a:a+b]] for x,y in pairs(X)):return 0
    if any(key(x)>=key(y) for x,y in pairs(T)):return 0
    if not ballot(word12(g,A,B)):return 0
    D=sinks(cut(o,A));Z=prefix(g,B,T)
    assert Z<=D
    old=pick(g,A,B,Z)[1] in B
    new=pick(g,A,B,D)[1] in B
    assert old or not new
    return int(old)+int(new)
def pivot(g,A,B,D):
    s=pick(g,A,B,D)[1];m=min(D)
    if (m in B)==(s in B):return B
    C=B^{m,s}
    assert s==pick(g,A,C,D)[1]
    return C
def forward(g,a,b,w):
    A=frozenset(w[:a]);B=frozenset(w[a:a+b])
    o=orient(g,w);D=sinks(cut(o,A)); r=ranks(o)
    C=pivot(g,A,B,D)
    key=lambda x:(r[x],x)
    return tuple(sorted(A,key=key,reverse=True)+sorted(C,key=key,reverse=True)+sorted(set(g)-A-C,key=key))
def backward(g,a,b,w):
    A=frozenset(w[:a]);C=frozenset(w[a:a+b])
    o=orient(g,w[a:]);D=sinks(o)
    B=pivot(g,A,C,D)
    t=cut(o,B);z=sorted(A)+sorted(B)
    while t:
        v=min(sinks(t));z.append(v);t=cut(t,{v})
    return tuple(z)
def tally(g,extension,a,b,details=False):
    lt=rel(g,extension)
    nat=list(extension)==list(g)
    P=set();old=set();new=set()
    for w in permutations(g):
        if ptable(lt,a,b,w):P.add(w)
        status=cover(g,a,b,w)
        if status:old.add(w)
        if status==2:new.add(w)
    assert len(P)==len(new)
    if nat:
        assert old==new
        assert {forward(g,a,b,w) for w in P}==old
        for w in P:assert backward(g,a,b,forward(g,a,b,w))==w
        for w in old:assert forward(g,a,b,backward(g,a,b,w))==w
    if details:
        print('P, old, new',len(P),len(old),len(new))
        print('excess words',sorted(old-new)[:5])
        for A in sorted({tuple(sorted(w[:a])) for w in P|old|new}):
            print(A,*[sum(tuple(sorted(w[:a]))==A for w in X) for X in [P,old,new]])
    return len(P),len(old),len(new)
def states(g,a,b):
    # State: (sign type, tuple of first sets A and B, tuple of outgoing sets of T)
    # type 0 has |A|=a, |B|=b+j. type 1 has |A|=a+j+1, |B|=b-1.
    for j in range(len(g)-a-b+1):
        for e in (0,1):
            for X in combinations(g,a if e==0 else a+j+1):
                A=frozenset(X)
                if any(g[v]&A for v in A):continue
                for Y in combinations(set(g)-A,b+j if e==0 else b-1):
                    B=frozenset(Y)
                    if any(g[v]&B for v in B):continue
                    for t in {pack(orient(g,w)) for w in permutations(set(g)-A-B)}:
                        yield e,A,B,t
def pack(o):
    return tuple(sorted((v,frozenset(x)) for v,x in o.items()))
def step(g,a,b,state,order):
    """Switch for one numerical order, preserving the original vertex names."""
    e,A,B,t=state
    idx={x:i for i,x in enumerate(order)}
    j=len(A)+len(B)-a-b
    def first(H):
        return min((v for v in H if len(g[v]&H)<=1),key=idx.get)
    z=0;flips=set()
    for H in sorted((H for H in components(g,A|B) if len(H)%2),key=lambda H:idx[first(H)]):
        flips.update(H)
        z+=1 if first(H) in B else -1
        if z==(-1 if e else 1)*(j+1):
            return 1-e,A^flips,B^flips,t
    assert not e
    o={x:Z|(g[x]&B) for x,Z in t}
    o.update({x:frozenset() for x in B})
    D=sinks(o)
    def score(v):
        Q=next(H for H in components(g,A|B|{v}) if v in H)
        if len(g[v]&Q)<2:
            if not len(Q)%2:return (2,idx[v])
            if first(Q)==v:return (1,idx[v])
        return (3,idx[v])
    s=min(D,key=score)
    if j==0 and s in B:return state
    C=B^{s}
    return 0,A,C,pack(cut(o,C))
def transport(g,a,b,state,start,end):
    assert step(g,a,b,state,start)==state
    while True:
        mid=step(g,a,b,state,end)
        if mid==state:return state
        state=step(g,a,b,mid,start)
        assert state!=mid
def state_word(g,a,b,w):
    return 0,frozenset(w[:a]),frozenset(w[a:a+b]),pack(orient(g,w[a+b:]))
def encode(g,state,order):
    e,A,B,t=state;assert e==0
    o={x:Z|(g[x]&(A|B)) for x,Z in t}
    o.update({x:g[x]&A for x in B})
    o.update({x:set() for x in A})
    rank=ranks(o);key=lambda x:(rank[x],order.index(x))
    return tuple(sorted(A,key=key,reverse=True)+sorted(B,key=key,reverse=True)+sorted(dict(t),key=key))
def bridge(g,extension,a,b,w,reverse=False):
    """Forward from a P-tableau (row word) to a corrected tunnel word.
    reverse=True: corrected tunnel word to row word. Labels 1,...,n."""
    n=len(g);ext=tuple(extension);canonical=tuple(range(1,n+1))
    to={v:i+1 for i,v in enumerate(ext)}
    h={to[v]:{to[u] for u in g[v]} for v in ext}
    def as_nat(w):return tuple(to[x] for x in w)
    def as_old(w):return tuple(ext[i-1] for i in w)
    if not reverse:
        w1=as_old(forward(h,a,b,as_nat(w)))
        return encode(g,transport(g,a,b,state_word(g,a,b,w1),ext,canonical),canonical)
    w1=encode(g,transport(g,a,b,state_word(g,a,b,w),canonical,ext),ext)
    return as_old(backward(h,a,b,as_nat(w1)))
def descent_map(g,extension,w,reverse=False):
    """Footnote 3. Forward direction is P-descents to CG-descents."""
    o=orient(g,w);r=ranks(o)
    cg=sorted(g,key=lambda x:(r[x],x))
    order=[];rem=o
    while rem:
        v=min(sinks(rem),key=extension.index)
        order.append(v);rem=cut(rem,{v})
    swaps=[]
    for i,x in enumerate(cg):
        j=order.index(x)
        while j>i:
            y=order[j-1];swaps.append((y,x))
            order[j-1],order[j]=x,y
            j-=1
    w=list(w)
    for x,y in (reversed(swaps) if reverse else swaps):
        i,j=w.index(x),w.index(y)
        if abs(i-j)==1:w[i],w[j]=w[j],w[i]
    return tuple(w)
def cgdes(g,w):
    r=ranks(orient(g,w))
    return tuple(i for i,(x,y) in enumerate(pairs(w),1) if (r[x],x)>(r[y],y))
def pdes(lt,w):return tuple(i for i,(x,y) in enumerate(pairs(w),1) if (y,x) in lt)
def audit(g,ext,a,b):
    P,old,new=tally(g,ext,a,b,True)
    lt=rel(g,ext);N=tuple(sorted(g))
    for w in permutations(g):
        if ptable(lt,a,b,w):
            z=bridge(g,ext,a,b,w)
            assert cover(g,a,b,z)==2 and bridge(g,ext,a,b,z,True)==w
        if cover(g,a,b,w)==2:
            z=bridge(g,ext,a,b,w,True)
            assert ptable(lt,a,b,z) and bridge(g,ext,a,b,z)==w
        z=descent_map(g,ext,w)
        assert pdes(lt,w)==cgdes(g,z) and descent_map(g,ext,z,True)==w
    S=set(states(g,a,b))
    def sign(t):return (-1)**(t[0]+len(t[1])+len(t[2])-a-b)
    assert sum(map(sign,S))==P
    for order in [ext,N]:
        for t in S:
            u=step(g,a,b,t,order)
            assert u in S and step(g,a,b,u,order)==t
            if t!=u:assert sign(t)==-sign(u)
            else:assert t[0]==0 and len(t[3])==len(g)-a-b and len(t[2])==b
    print('checked states',len(S))
    return P,old,new

if __name__=='__main__':
    for e,want in [([(1,4),(3,5),(5,6)],(20,21,20)),([(1,4),(1,2),(3,5),(5,6)],(25,26,25))]:
        print('edges',e);assert audit(adj(6,e),(2,1,4,3,5,6),2,2)==want
    ext=(3,5,6,7,4,1,2)
    assert audit(adj(7,pairs(ext)),ext,2,2)==(88,89,88)
    g=adj(6,pairs(range(1,7)))
    w=(1,3,2,4,6,5)
    assert forward(g,2,2,w)==(3,1,4,6,2,5)
    print('P6',w,'->',forward(g,2,2,w))
    print('all checks passed')
