"""Exact checks of the common cut and direct-sum accounting for uniform order."""
from collections import Counter
from itertools import permutations, product
from fractions import Fraction as F
from math import comb, factorial, prod

if not __debug__:
    raise SystemExit("Assertions required")


def shuffle():
    # Eight addresses, four possible share pairs. Mark three labels present.
    n = 8
    rho = F(1, 3)
    cuts = Counter()
    insertion = Counter()
    for perm in permutations(range(n)):
        prefix = 0
        cuts[prefix] += 1
        for i in perm:
            prefix |= 1 << i
            cuts[prefix] += 1
        insertion[tuple(i for i in perm if i in (1, 4, 7))] += 1
    assert len(insertion) == 6 and set(insertion.values()) == {factorial(n)//6}
    masses = [F(comb(n, k), factorial(n))*rho**k*(1-rho)**(n-k)
              for k in range(n+1)]
    assert len(cuts) == 1 << n
    erasures = Counter()
    for mask, count in cuts.items():
        k = mask.bit_count()
        probability = masses[k]*count
        assert probability == rho**k*(1-rho)**(n-k)
        erased = sum(((mask >> (2*j)) & 3 == 3) << j for j in range(4))
        erasures[erased] += probability
    assert len(erasures) == 16 and sum(erasures.values()) == 1
    for mask, probability in erasures.items():
        e = mask.bit_count()
        assert probability == (rho**2)**e*(1-rho**2)**(4-e)
    print("Shuffle: 40320 permutations, 256 prefix sets, 16 erasure sets,"
          " 6 induced insertion orders, exact laws")


def hidden_shares():
    # For every prefix and either message, enumerate reports of individual
    # labels or erasures. Compare with revealing each share unless both
    # of its possible addresses are in the prefix.
    d = 4
    rho = F(1, 3)
    masses = [Counter(), Counter()]
    for i in range(1 << d):
        w = i.bit_count()
        if w == 2:
            masses[0][i] = F(1, 6)
        elif w in (1, 3):
            masses[1][i] = F(1, 8)
    assert all(sum(m.values()) == 1 for m in masses)
    total = F(0)
    for mask in range(1 << (2*d)):
        early = [mask >> (2*j) & 3 for j in range(d)]
        e = early.count(3)
        tv = []
        for stronger in (False, True):
            laws = [Counter(), Counter()]
            for b in (0, 1):
                for word, weight in masses[b].items():
                    y = tuple((word >> j) & 1 for j in range(d))
                    report = tuple(-1 if (a == 3 if stronger else a >> bit & 1)
                                   else bit for a, bit in zip(early, y))
                    laws[b][report] += weight
            tv.append(sum(abs(laws[0][x]-laws[1][x])
                          for x in set(laws[0]) | set(laws[1]))/2)
        assert tv[0] <= tv[1] <= F(2*(d-e), d*(e+2))
        k = mask.bit_count()
        total += tv[0]*rho**k*(1-rho)**(2*d-k)
    # The asymptotic 2/mean bound is vacuous at four shares. Evaluate the
    # integral estimate at a parameter choice within the theorem as well.
    assert 0 < total < 1
    for inv_gamma in (1, 2, 3, 10):
        gamma = F(1, inv_gamma)
        d0 = 512*inv_gamma**3
        p = gamma/8
        assert 2/(d0*p*p)+2*p == gamma/2
    print(f"Posterior: all 256 prefix observations, averaged bias {total},"
          " four exact parameter checks")


def summands():
    checked = 0
    for ranks in [(1, 2), (2, 2), (1, 1, 3), (1, 2, 4)]:
        d = sum(ranks)
        nontrivial = sum(r for r in ranks if r > 1)
        for t in range(1, 10):
            masses = Counter()
            for indices in product(range(len(ranks)), repeat=t):
                r = [ranks[j] for j in indices]
                masses[sum(x > 1 for x in r)] += prod(r)
                checked += 1
            assert sum(masses.values()) == d**t
            for k in range(t+1):
                assert masses[k] == comb(t, k)*nontrivial**k*(d-nontrivial)**(t-k)
    print(f"Direct sums: {checked} labelled summands, exact rank-weighted binomial laws")


if __name__ == "__main__":
    shuffle()
    hidden_shares()
    summands()
