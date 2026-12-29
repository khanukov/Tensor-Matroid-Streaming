"""Check top-cycle nullity = deficiency on complementary addresses.
Independent dense constructions over prime fields. Python 3.10+, no -O.
"""
from itertools import product
from math import prod
from random import Random
from collections import Counter
from packing_checks import sparse_rank as rank


def check(sizes, q):
    n = prod(sizes)
    d = prod(b-1 for b in sizes)
    rng = Random(8409 + n + 100*q)
    facets = list(product(*(range(b) for b in sizes)))
    faces = [(i, x) for i in range(len(sizes)) for x in
             product(*(range(b) for j,b in enumerate(sizes) if i!=j))]
    boundary = []
    generator = []
    for x in facets:
        boundary.append(tuple(((-1)**i * (x[:i]+x[i+1:]==y)) % q for i,y in faces))
        row=[1]
        for s,b in zip(x,sizes):
            coeff = [q-1]*(b-1) if s==b-1 else [int(s==j) for j in range(b-1)]
            row=[a*c % q for a in row for c in coeff]
        generator.append(row)
    assert rank(boundary,q)==n-d and rank(generator,q)==d
    for f in range(len(faces)):
        for i in range(d):
            assert sum(boundary[j][f]*generator[j][i] for j in range(n))%q==0
    if n <= 12:
        masks=range(1<<n)
    else:
        masks=[rng.getrandbits(n) for _ in range(128)]
        masks += [sum(1<<j for j in rng.sample(range(n),n-d)) for _ in range(128)]
    ans=Counter()
    for mask in masks:
        columns=[b for j,b in enumerate(boundary) if (mask>>j)&1]
        rows=[g for j,g in enumerate(generator) if not (mask>>j)&1]
        cycles=len(columns)-rank(columns,q)
        assert d-rank(rows,q)==cycles
        if len(rows)==d:
            ans[cycles]+=1
    print(f'q={q} parts={sizes} N={n} D={d} masks={len(masks)} size-N-D={dict(sorted(ans.items()))}')
    return len(masks)


if __name__ == '__main__':
    print('PASS: total masks =',sum(check(sizes,q) for q in (2,3,5)
          for sizes in ((3,3),(3,4),(3,3,3),(3,3,4))))
