"""Exhaustive checks of the two-color reduction and edge cases. Python 3.10+."""
from itertools import product, combinations

def rank(cols):
    pivots = {}
    for c in cols:
        while c:
            i = c.bit_length()
            if i not in pivots:
                pivots[i] = c
                break
            c ^= pivots[i]
    return len(pivots)

def tensor(x,y,d):
    return sum((y << (j*d)) for j in range(x.bit_length()) if (x >> j)&1)

def prefix():
    P = [tensor(x,y,2) for x,y in product([1,2,3],repeat=2)]
    for mask in range(512):
        A=[x for i,x in enumerate(P) if mask>>i&1]
        assert 2*(4-rank(A)) <= len(P)-len(A)
    bases=[b for b in combinations(P,4) if rank(b)==4]
    count=0
    for B in bases:
        # The lemma needs some disjoint pair, not a partner for every basis.
        for C in bases:
            if set(B)&set(C):
                continue
            # Suffix of rank 2 with one parallel pair and one loop.
            S=[1,2,3,1,0]
            for ij in combinations(range(len(S)),2):
                U=[tensor(B[0],S[i],2) for i in ij]
                U.extend(tensor(x,y,2) for x in B[1:] for y in (1,2))
                V=[tensor(x,y,2) for x in C for y in S]
                assert len(U)==8 and rank(V)==8 and rank(U)==6+rank([S[i] for i in ij])
                count+=1
    assert count>0
    print(f'prefix: 512 dual-rank constraints, {len(bases)} bases, {count} extensions')

def orders():
    # Direct sum of s labeled parallel pairs. All 2^s prefixes give different
    # residual functions for both spanning and bases. Grouping costs one flag.
    s=7
    full=2**s-1
    residuals=[set(),set()]
    for x in range(2**s):
        span=[]; basis=[]
        for y in range(2**s):
            cols=[1<<i for bits in (x,y) for i in range(s) if not (bits>>i&1)]
            span.append(rank(cols)==s)
            basis.append(span[-1] and len(cols)==s)
            assert span[-1] == (x&y==0)
            assert basis[-1] == (x^y==full)
        residuals[0].add(tuple(span)); residuals[1].add(tuple(basis))
    assert all(len(f)==2**s for f in residuals)
    print('split order: 16384 masks, 128 distinct residuals per predicate (deterministic)')
    for d in range(2,15):
        circuit=[1<<i for i in range(d)]+[(1<<d)-1]
        assert all(rank(b)==d for b in combinations(circuit,d))
    print('no rank cap: all d-subsets of a (d+1)-circuit are bases, d=2..14')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled')
    prefix()
    orders()
