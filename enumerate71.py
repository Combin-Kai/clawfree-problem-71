"""Exhaustive check of natural orders, n=2..6.
Multiprocessing is optional. Call: python3 enumerate71.py 6 4
"""
import sys
from multiprocessing import Pool
from problem71 import *
def orders(n):
    V=tuple(range(1,n+1));E=tuple(combinations(V,2))
    for mask in range(1<<len(E)):
        g=adj(n,(e for i,e in enumerate(E) if mask>>i&1))
        if any(k in g[i] and j not in g[i] and k not in g[j] for i,j,k in combinations(V,3)):continue
        if any(y not in g[x] and z not in g[x] and z not in g[y] for u in g for x,y,z in combinations(g[u],3)):continue
        yield g
def test(g):
    n=len(g);V=tuple(g);lt=rel(g,V);ct=0;changed=0;count=0
    words=list(permutations(V))
    data=[]
    for w in words:
        r=ranks(orient(g,w))
        asc=tuple((r[x],x)<(r[y],y) for x,y in pairs(w))
        inc=tuple((x,y) in lt for x,y in pairs(w))
        nod=tuple((y,x) not in lt for x,y in pairs(w))
        data.append((w,asc,inc,nod))
    for a in range(1,n):
        for b in range(1,min(a,n-a)+1):
            count+=1
            P=set();H=set()
            for w,asc,inc,nod in data:
                if all(inc[:a-1]) and all(inc[a:a+b-1]) and all(nod[a+b:]) and (a+b==n or (w[a+b],w[a]) not in lt) and all((w[a+j],w[j]) not in lt for j in range(b)):P.add(w)
                if not any(asc[:a-1]) and not any(asc[a:a+b-1]) and all(asc[a+b:]):
                    flags=cover(g,a,b,w)
                    assert flags!=1
                    if flags==2:H.add(w)
            assert len(P)==len(H),(g,a,b,P,H)
            for w in P:
                t=forward(g,a,b,w)
                assert t in H and backward(g,a,b,t)==w,(g,a,b,w,t)
                if set(w[a:a+b])!=set(t[a:a+b]):changed+=1
            for t in H:
                w=backward(g,a,b,t)
                assert w in P and forward(g,a,b,w)==t
            ct+=len(P)
    return 1,count,ct,changed
if __name__=='__main__':
    up=int(sys.argv[1]) if len(sys.argv)>1 else 5
    workers=int(sys.argv[2]) if len(sys.argv)>2 else 2
    with Pool(workers) as p:
        print('n, posets, shapes with multiplicity, tableaux, exchanges',flush=True)
        for n in range(2,up+1):
            data=p.imap_unordered(test,orders(n),chunksize=10)
            print(n,*map(sum,zip(*data)),flush=True)
