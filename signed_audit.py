"""Independent six-vertex audit of the signed cancellation in BCC v1.

Enumerate the geometric tunnel hooks by tiling, then use the definition of
rank by subsequences from six_vertices.py. Neither script calls the proposed
repair. Run as a script to write a CSV of C and the surviving words.
"""
import csv
from collections import Counter
from itertools import permutations
from pathlib import Path
from six_vertices import V, keylist, priority, edge, original

shape = (2, 2, 1, 1)
diagram = {(i, c) for i, width in enumerate(shape, 1)
           for c in range(1, width+1)}

def paths(p, available):
    if p not in available:
        return
    yield (p,)
    r, c = p
    for q in ((r+1, c), (r, c-1)):
        for tail in paths(q, available):
            yield (p,)+tail

def tilings(i=1, left=diagram):
    if i == len(shape)+1:
        if not left:
            yield ()
        return
    options = [(), *paths((i, shape[i-1]), left)]
    for hook in options:
        rest = left.difference(hook)
        if any(r <= i for r, c in rest):
            continue
        for other in tilings(i+1, rest):
            yield (hook,)+other

def details(hooks):
    sig = tuple(h[-1][0]-h[-1][1]+1 if h else i-shape[i-1]
                for i, h in enumerate(hooks, 1))
    assert sorted(sig) == [1, 2, 3, 4]
    drops = sum(h[-1][0]-h[0][0] for h in hooks if h)
    return sig, (-1)**drops

def digits(seq):
    return ''.join(map(str, seq))

def examine(hooks, sig, w, keys):
    blocks, p = [], 0
    for hook in hooks:
        q = p + len(hook)
        if any(keys[i] < keys[i+1] for i in range(p,q-1)):
            return None
        blocks.append(w[p:q])
        p = q
    A, B = map(set, blocks[:2])
    H = A | B
    endpoints = [v for v in sorted(H) if priority(v, H) == 1]
    eword = [1 if v in A else 2 for v in endpoints]
    delta = 0
    for bit in eword:
        delta += 1 if bit == 2 else -1
        if (sig[0] < sig[1] and delta > sig[1]-sig[0]-1 or
                sig[0] > sig[1] and -delta > sig[0]-sig[1]-1):
            return ('A',)
    if any(keys[i] > keys[i+1] for i in range(len(H), len(w)-1)):
        return ('B',)
    Z = B.copy()
    for block in blocks[2:]:
        enlarged = Z.union(block)
        if any(edge(x,y) for x in enlarged for y in enlarged):
            break
        Z = enlarged
    s = min(Z, key=lambda v: (priority(v,H|{v}),v))
    group = 'C' if s not in B or sig[1] > 2 else 'survivor'
    return (group, '|'.join(digits(h) or '-' for h in blocks),
            digits(r for r,v in keys), digits(eword), digits(sorted(Z)),s)

def run():
    hs = list(tilings())
    assert len(set(details(h)[0] for h in hs)) == len(hs)
    sums, counts = Counter(), Counter()
    rows, kept = [], set()
    words = [(w, keylist(w)) for w in permutations(V)]
    for hooks in hs:
        sig, sign = details(hooks)
        for w, keys in words:
            row = examine(hooks,sig,w,keys)
            if row is None:
                continue
            group = row[0]
            sums[group] += sign
            if group in ('C','survivor'):
                counts[group,digits(sig),sign] += 1
                rows.append((group, digits(sig), sign, *row[1:]))
            if group == 'survivor':
                assert sig == (1,2,3,4)
                kept.add(w)
    assert kept == {w for w, _ in words if original(w)}
    assert counts == {('C','1234',1):15, ('C','1324',-1):18,
                      ('C','1423',1):2, ('survivor','1234',1):21}
    assert sums == {'A':0, 'B':0,'C':-1,'survivor':21}
    assert ('C','1324',-1,'52|634|-|1','112212','122','346',3) in rows
    assert ('survivor','1234',1,'52|64|1|3','112122','12','46',4) in rows
    assert keylist((5,2,6,4,3,1))[-2:] == [(2,3),(2,1)]
    print('Geometric tilings:',len(hs),'  words per tiling:',len(words))
    for key,n in sorted(counts.items()):
        print(*key, 'count',n)
    print('Signed totals:',sorted(sums.items()))
    print('Signed grand total:',sum(sums.values()))
    with Path('signed_words.csv').open('w',encoding='utf-8',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['group','sigma','sign','blocks','ranks','endpoint_word','prefix_set','selected'])
        out.writerows(sorted(rows))

if __name__ == '__main__':
    run()
