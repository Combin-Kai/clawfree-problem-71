"""Supplementary exhaustive checks on all natural posets through order 5.
The first set of tests does not assume (3+1)-freeness.
The second relabels every naturally labelled (3+1)-free order in reverse.
"""
from problem71 import *
from enumerate71 import orders
def descent_test(n):
    V=tuple(range(1,n+1));E=tuple(combinations(V,2));num=ct=0
    for mask in range(1<<len(E)):
        g=adj(n,(e for i,e in enumerate(E) if mask>>i&1))
        if any(k in g[i] and j not in g[i] and k not in g[j] for i,j,k in combinations(V,3)):continue
        num+=1;lt=rel(g,V)
        for w in permutations(V):
            z=descent_map(g,V,w)
            assert orient(g,w)==orient(g,z)
            assert pdes(lt,w)==cgdes(g,z)
            assert descent_map(g,V,z,True)==w
            ct+=1
    return num,ct
def transport_test(n):
    ct=pt=0
    for h in orders(n):
        ext=tuple(reversed(tuple(h)))
        g={n+1-u:{n+1-v for v in h[u]} for u in reversed(tuple(h))}
        lt=rel(g,ext);N=tuple(g)
        for a in range(1,n):
            for b in range(1,min(a,n-a)+1):
                S=set(states(g,a,b))
                def sign(t):return (-1)**(t[0]+len(t[1])+len(t[2])-a-b)
                for t in S:
                    ct+=1
                    for order in (ext,N):
                        z=step(g,a,b,t,order)
                        assert z in S and step(g,a,b,z,order)==t
                        if t!=z:assert sign(t)==-sign(z)
                        else:assert sign(t)==1 and t[0]==0 and len(t[2])==b
                for w in permutations(N):
                    if ptable(lt,a,b,w):
                        pt+=1
                        z=bridge(g,ext,a,b,w)
                        assert cover(g,a,b,z)==2 and bridge(g,ext,a,b,z,True)==w
                    if cover(g,a,b,w)==2:
                        z=bridge(g,ext,a,b,w,True)
                        assert ptable(lt,a,b,z) and bridge(g,ext,a,b,z)==w
    return ct,pt
if __name__=='__main__':
    for n in range(2,6):
        print(n,'posets, permutations',descent_test(n),'states, tableaux',transport_test(n),flush=True)
