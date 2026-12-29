"""Exact tests of template-dependent mixing and cut continuations.

Uses direct enumeration of address laws and subset ranks. No imports from
the other check suites. These examples do not verify any asymptotic claim.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import prod

if not __debug__:
    raise SystemExit("Assertions required")


def rank(vectors):
    space = {0}
    k = 0
    for x in vectors:
        if x not in space:
            space |= {x ^ y for y in space}
            k += 1
    assert len(space) == 1 << k
    return k


def local(factor):
    """Use a common tail that can depend on the ordered exchange."""
    r = rank(factor)
    n = len(factor)
    choices = []
    for e, f in permutations(factor, 2):
        tails = [u for u in combinations(factor, r-1)
                 if rank((e,)+u) == rank((f,)+u) == r]
        choices.append((e, f, tails[(e+2*f) % len(tails)]))
    assert len(choices) == n*(n-1)
    states = {}
    for t in range(r):
        for transition in ("same", "opposite", "free"):
            counts = Counter()
            for e, f, tail in choices:
                if t:
                    counts[tail[t-1], tail[t-1]] += 4
                elif transition == "same":
                    counts[e, e] += 4
                elif transition == "opposite":
                    counts[e, f] += 4
                else:
                    counts.update(product((e, f), repeat=2))
            assert sum(counts.values()) == 4*len(choices)
            states[t, transition] = counts
    return states


def templates():
    # Connected rank two and three factors. Their averaged basis marginals
    # need not be uniform. Integrate all flag patterns with zeta=1/5.
    factors = ((1, 2, 3), (1, 2, 4, 3, 6))
    choices = [local(f) for f in factors]
    addresses = list(product(*factors))
    size = len(addresses)
    denominator = prod(5*rank(f)*4*len(f)*(len(f)-1) for f in factors)
    law = [Counter(), Counter()]
    for t in product(range(2), range(3)):
        for flags in product(range(2), repeat=2):
            weight = 4**(2-sum(flags))
            for mode in (0, 1):
                rows = []
                for i in range(2):
                    # The available bit in one coordinate depends on the
                    # other index and flag, without looking at the placement.
                    jump = mode and (t[1-i]+flags[1-i]+i) % 2
                    move = ("opposite" if jump else "same") if flags[i] else "free"
                    rows.append(choices[i][t[i], move])
                for ((a, b), x), ((c, d), y) in product(rows[0].items(), rows[1].items()):
                    law[mode][(a, c), (b, d)] += weight*x*y
    assert law[0] != law[1]
    assert all(sum(p.values()) == denominator for p in law)
    mat = [[[p[x, y] for y in addresses] for x in addresses] for p in law]
    marginals = [[sum(row) for row in p] for p in mat]
    assert marginals[0] == marginals[1] and len(set(marginals[0])) > 1
    assert all(p[i][j] == p[j][i] for p in mat
               for i, j in product(range(size), repeat=2))
    # sigma = .8 / (8*(3+ln(15))) > 1/64. Check the weaker rational
    # exponent using integers. The first inequality checks PSD domination.
    mass = [0]*(1 << size)
    joint = [[0]*(1 << size) for _ in mat]
    for subset in range(1, 1 << size):
        i = subset.bit_length()-1
        rest = subset ^ (1 << i)
        mass[subset] = mass[rest]+marginals[0][i]
        for p, table in zip(mat, joint):
            table[subset] = table[rest]+p[i][i]+2*sum(
                p[i][j] for j in range(i) if rest >> j & 1)
        assert joint[1][subset] <= joint[0][subset]
        assert joint[0][subset]**64 * denominator <= mass[subset]**65
    assert all(j[-1] == denominator for j in joint)
    print("Template law: 32768 subsets of 15 labels, nonuniform marginal,"
          " averaged domination and exponent 1/64")


def submasks(mask):
    current = mask
    while True:
        yield current
        if current == 0:
            return
        current = (current - 1) & mask


def cuts():
    """Residual functions on each side of every cut of two triangles."""
    labels = [sum(b << (2*i) for i in range(2) if a >> i & 1)
              for a, b in product((1, 2, 3), repeat=2)]
    full = (1 << len(labels))-1
    ranks = [rank(x for i, x in enumerate(labels) if s >> i & 1)
             for s in range(full+1)]
    assert ranks[full] == 4
    tests = {
        "independent": [r == s.bit_count() for s, r in enumerate(ranks)],
        "basis": [r == 4 == s.bit_count() for s, r in enumerate(ranks)],
        "spanning": [r == 4 for r in ranks],
    }
    assert sum(tests["basis"]) == 81
    widths = {}
    for name, accept in tests.items():
        classes = [len({tuple(accept[x | y] for y in submasks(full ^ s))
                        for x in submasks(s)}) for s in range(full+1)]
        # Minimize peak residual count over orders (all levels, no skips).
        linear = [1]*(full+1)
        # For a subcubic decomposition, both orientations of an edge count.
        tree = [1]*(full+1)
        for s in range(1, full+1):
            linear[s] = max(classes[s], min(linear[s ^ (1 << i)]
                            for i in range(len(labels)) if s >> i & 1))
            edge = max(classes[s], classes[full ^ s])
            if s.bit_count() == 1:
                tree[s] = edge
            else:
                tree[s] = max(edge, min(max(tree[u], tree[s ^ u])
                              for u in submasks(s) if 0 < u < s))
        widths[name] = classes
        print(f"{name}: 512 cuts, peak residual count minimized on"
              f" a path {linear[full]}, on a tree {tree[full]}")
    # Compare counts on this example only. No equality is assumed for
    # arbitrary cuts of other configurations.
    assert all(len(c) == 512 for c in widths.values())
    assert all(max(c) >= 14 for c in widths.values())


if __name__ == "__main__":
    templates()
    cuts()
