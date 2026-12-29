"""Exhaustive and negative controls for reductions and promises. Python 3.10+."""
from itertools import product, combinations
from fractions import Fraction as F
from collections import Counter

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

def gaps():
    # Every event D in the 2x2 message patterns for a two-pair
    # disjointness test with deterministic one-bit messages: f(x), g(y) and
    # arbitrary output decider. Include the output in the cost.
    n=2; N=1<<n
    laws=[Counter() for _ in range(n+1)]
    for bits in product(((0,0),(0,0),(0,1),(1,0)),repeat=n):
        for law in range(n+1):
            z=[(1,1) if i==law else v for i,v in enumerate(bits)]
            x,y=(sum(v[j]<<i for i,v in enumerate(z)) for j in (0,1))
            laws[law][x,y]+=1
    checked=maximum=0
    for f,g in product(range(1<<N),repeat=2):
        counts=[[0]*4 for _ in laws]
        for c,law in zip(counts,laws):
            for (x,y),w in law.items():
                c[2*((f>>x)&1)+((g>>y)&1)]+=w
        for decision in range(16):
            numerator=[sum(w for i,w in enumerate(c) if decision>>i&1) for c in counts]
            cost=sum(F(d-numerator[-1],4**n)**2 for d in numerator[:-1])
            assert cost <= 25*3
            maximum=max(maximum,cost)
            checked+=1
    print(f'gap check: {checked} simultaneous bit protocols, max sum of squared gaps {maximum}')

def padding():
    # Good row: two red choices, one blue. Select no flag OR either flag.
    # If one forgets to compensate unflagged rows the table depends on colors.
    base=[F(1,3)]*3
    bias=[]
    omega=F(1,16)
    for flags in ((0,0,1),(0,1,1)):
        ua,ub=([F(c==j,flags.count(j)) for c in flags] for j in (0,1))
        naive=[omega*(x+y)+(1-2*omega)*v for x,y,v in zip(ua,ub,base)]
        rest=[(v-omega*(x+y))/(1-2*omega) for x,y,v in zip(ua,ub,base)]
        assert min(rest)>=0 and sum(rest)==1
        assert [omega*(x+y)+(1-2*omega)*v for x,y,v in zip(ua,ub,rest)] == base
        assert naive != base
        bias.append(naive)
    assert bias[0]!=bias[1]
    print('uncompensated first padding masses:',*(str(b[0]) for b in bias),'vs 1/3 corrected')

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled')
    prefix(); orders(); gaps(); padding()
