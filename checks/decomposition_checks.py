"""Exhaust the labelled trees of a tensor square without a width recurrence.

The factor is a triangle over F_3. Compute all three families by minors,
and the two directions of each cut by their completion truth tables.
The sample is finite and lies below the many-row threshold.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product
from math import prod

if not __debug__:
    raise SystemExit("Assertions required")

TRIANGLE = ((1, 0), (0, 1), (1, 1))
ROWS = [tuple(u*v for u in a for v in b) for a, b in product(TRIANGLE, repeat=2)]
N = len(ROWS)
FULL = (1 << N) - 1
LEAVES = tuple(1 << i for i in range(N))


def determinant(matrix):
    if not matrix:
        return 1
    return sum((-1)**j * x * determinant([r[:j] + r[j+1:] for r in matrix[1:]])
               for j, x in enumerate(matrix[0]) if x) % 3


def tables():
    # Each nonzero 4-minor gives a basis. Rank is the size of the
    # largest intersection with a basis by independent-set extension.
    bases = {sum(1 << i for i in q) for q in combinations(range(N), 4)
             if determinant([ROWS[i] for i in q])}
    ranks = [max((s & b).bit_count() for b in bases) for s in range(FULL+1)]
    assert len(bases) == 81 and all((s in bases) == (r == s.bit_count() == 4)
                                    for s, r in enumerate(ranks))
    return ranks, {
        "independent": [s.bit_count() == r for s, r in enumerate(ranks)],
        "basis": [s in bases for s in range(FULL+1)],
        "spanning": [r == 4 for r in ranks],
    }


def counts(ranks, tests):
    classes = {name: [] for name in tests}
    balanced = 0
    for x in range(FULL+1):
        # In this example the leaf measure is uniform. For each balanced
        # side explicitly seek two partial sets of equal size separated
        # by the same completion at rank 4 versus 3.
        early = [s for s in range(FULL+1) if s & x == s]
        late = [s for s in range(FULL+1) if not s & x]
        for name, accept in tests.items():
            answers = {tuple(accept[a | y] for y in late) for a in early}
            classes[name].append(len(answers))
        if 3 <= x.bit_count() <= 6:
            for y in late:
                candidates = {ranks[a | y]: a for a in early if (a | y).bit_count() == 4}
                if 3 in candidates and 4 in candidates:
                    u, v = candidates[4], candidates[3]
                    assert u.bit_count() == v.bit_count()
                    assert all(bits[u | y] and not bits[v | y] for bits in tests.values())
                    break
            else:
                raise AssertionError(x)
            balanced += 1
    assert balanced == 420
    # A row of the 3 by 3 grid exhibits the orientation issue.
    assert (classes["spanning"][7], classes["spanning"][FULL ^ 7]) == (5, 6)
    print(f"Triangle square over F_3: 81 bases, {balanced} balanced sides with unit-gap completions")
    return classes


@lru_cache(None)
def trees(s):
    """Internal clades of labelled full binary trees on s, including s."""
    if s.bit_count() == 1:
        return ((),)
    # Distinguish the child containing the least label, to exclude mirror copies.
    result = []
    a = (s - 1) & s
    while a:
        if a & (s & -s):
            for left, right in product(trees(a), trees(s ^ a)):
                result.append((s,) + left + right)
        a = (a - 1) & s
    return tuple(result)


def main():
    ranks, tests = tables()
    classes = counts(ranks, tests)
    peaks = {name: Counter() for name in tests}
    both = {name: [max(c[s], c[FULL ^ s]) for s in range(FULL+1)]
            for name, c in classes.items()}
    # Root the unrooted tree at the neighbour of the last leaf and
    # detach that leaf. The root clade then duplicates its pendant edge.
    shapes = trees(FULL ^ LEAVES[-1])
    assert len(shapes) == prod(range(1, 2*N-4, 2)) == 135135
    seen = set()
    for clades in shapes:
        key = tuple(sorted(clades[1:]))
        assert len(key) == N-3 and key not in seen
        seen.add(key)
        assert any(3 <= s.bit_count() <= 6 for s in key)
        edges = LEAVES + key
        for name, costs in both.items():
            peaks[name][max(costs[s] for s in edges)] += 1
    # Count one-sided prefix classes separately for all linear orders.
    best = {name: FULL for name in tests}
    orders = 0
    for order in permutations(LEAVES):
        prefix = [0]
        for leaf in order:
            prefix.append(prefix[-1] | leaf)
        for name, c in classes.items():
            best[name] = min(best[name], max(c[s] for s in prefix))
        orders += 1
    assert orders == 362880
    print(f"{len(seen)} labelled subcubic trees, {orders} linear orders")
    for name, hist in peaks.items():
        assert sum(hist.values()) == len(seen)
        assert min(hist) == 6 and best[name] == 14
        print(f"{name}: decomposition-width {min(hist)}, optimal trees {hist[6]}, "
              f"minimum peak prefix count {best[name]}")


if __name__ == "__main__":
    main()
