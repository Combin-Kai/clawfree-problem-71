"""A direct check of BCC v1, Theorem 1.1 and Problem 7.1 at n=6.

Runs independently of the bijection and corrected definition.  Every induced
component of this graph is a singleton, an edge, or the path 3-5-6.
"""
from itertools import permutations, combinations
V = (1, 2, 3, 4, 5, 6)
edges = {(1,4), (3,5), (5,6)}
extension = (2, 1, 4, 3, 5, 6)
def edge(i,j):
    return (min(i,j),max(i,j)) in edges
def lt(i,j):
    return extension.index(i)<extension.index(j) and not edge(i,j)

def tableau(w):
    a,b,c,d,e,f = w
    return (lt(a,b) and lt(c,d) and not lt(c,a) and not lt(d,b)
            and not lt(e,c) and not lt(f,e))

def keylist(w):
    # Definition 3.1, by listing all subsequences ending at each position.
    keys = []
    for i,x in enumerate(w):
        r = 1
        for size in range(1,i+1):
            for left in combinations(w[:i],size):
                seq = left+(x,)
                if all(edge(p,q) for p,q in zip(seq,seq[1:])):
                    r = size+1
        keys.append((r,x))
    return keys

def priority(v,H):
    # 1 = least odd endpoint, 2 = even endpoint, 3 = other.
    if all(not edge(v,x) for x in H):
        return 1
    if v in {3,5,6} and {3,5,6} <= H:
        return 1 if v==3 else 3
    return 2

def original(w):
    # Reverse the first two rows to read a tunnel word. w already is that word.
    R = keylist(w)
    if not (R[0]>R[1] and R[2]>R[3] and R[4]<R[5]):
        return False
    H = set(w[:4])
    B = set(w[2:4])
    d = 0
    for x in sorted(H):
        if priority(x,H)==1:
            d += 1 if x in B else -1
            if d>0:
                return False
    Z = set(B)
    for x in w[4:]:
        if any(edge(x,y) for y in Z):
            break
        Z.add(x)
    s = min(Z,key=lambda x:(priority(x,H|{x}),x))
    return s in B

def show(w):
    a,b,c,d,e,f=w
    return f"{a}{b}|{c}{d}|{e}|{f}"
if __name__=="__main__":
    P = [w for w in permutations(V) if tableau(w)]
    T = [w for w in permutations(V) if original(w)]
    print("P-tableau row words",len(P))
    print(*map(show,P))
    print("Theorem 1.1 tunnel words",len(T))
    print(*map(show,T))
    assert (len(P),len(T))==(20,21)
    assert (5,2,6,4,1,3) in T
