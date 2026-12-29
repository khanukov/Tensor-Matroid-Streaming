"""Exact finite checks for the cut estimate and the deterministic query.

The local calculation ranges over simple connected binary restrictions
containing a specified basis. The query calculation checks an explicit
small arrangement. Neither is a test of an asymptotic statement.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product

from packing_checks import affine, bits, rank, unit

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def connected(r, extra):
    # The fundamental circuits join each extra label to its support.
    component = 1
    for _ in range(r):
        for v in extra:
            if component & v:
                component |= v
    return component == (1 << r) - 1


def exchange_cuts(r):
    standard = tuple(1 << i for i in range(r))
    other = [x for x in range(1, 1 << r) if x not in standard]
    samples = cuts = 0
    for length in range(1, r):
        for extra in combinations(other, length):
            if not connected(r, extra):
                continue
            samples += 1
            labels = standard + extra
            rows = {x: tuple(x >> j & 1 for j in range(r)) for x in labels}
            bases = {frozenset(b) for b in combinations(labels, r)
                     if rank([rows[v] for v in b], 2) == r}
            mu, flow = Counter(), Counter()
            for basis in bases:
                for x in basis:
                    options = [y for y in labels if y not in basis
                               and (basis - {x}) | {y} in bases]
                    assert options
                    weight = F(1, r * len(bases))
                    mu[x] += weight
                    for y in options:
                        flow[x, y] += weight / (2 * len(options))
            assert sum(mu.values()) == 1 and min(mu.values()) >= F(1, r*r)
            assert all(flow[x, y] == flow[y, x] for x, y in product(labels, repeat=2))
            # Exactly one of each pair of complementary cuts contains labels[0].
            for mask in range((1 << (len(labels)-1)) - 1):
                a = {labels[0]} | {x for j, x in enumerate(labels[1:]) if (mask >> j) & 1}
                cross = sum(w for (x, y), w in flow.items() if x in a and y not in a)
                assert cross >= F(1, 4*r*(r-1))
                cuts += 1
    print(f"Binary restrictions r={r}: {samples} connected configurations, {cuts} cuts")


def count_prefixes():
    # Two y rows, three z columns, only the first two z columns usable.
    # Discard x=0, keeping a witness even for projection 00.
    variants = [x + (int(not any(x)),) for x in bits(2)]
    cases = separated = 0
    for p in (0, 2, 3, 5):
        for shift in bits(5):
            answers = {}
            suffix = [unit(2+j, 5) for j in range(3)]
            for data in product(variants, repeat=2):
                early = [unit(i, 2)+x for i, x in enumerate(data)]
                default = affine(early + suffix, shift)
                assert rank(default, p) == 6
                prefix = frozenset(default[1:3])
                assert prefix not in answers
                pattern = []
                for i, j in product(range(2), repeat=2):
                    late = suffix.copy()
                    late[j] = unit(i, 5)
                    rows = affine(early + late, shift)
                    assert len(set(rows)) == 6 and rows[1:3] == default[1:3]
                    assert rank(rows, p) == 5 + data[i][j]
                    pattern.append(rank(rows, p) == 6)
                    cases += 1
                answers[prefix] = tuple(pattern)
            assert len(set(answers.values())) == len(answers) == 16
            separated += len(list(combinations(answers, 2)))
    print(f"Deterministic cut: {cases} rank queries, {separated} prefix pairs distinguished")


def direct_queries():
    """Appendix C with no anchor. All six data bits vary independently."""
    g, trials = 3, 0
    for p in (0, 2, 3, 5):
        replies = set()
        for message in bits(g*(g-1)):
            early = [unit(i, g) + message[i*(g-1):(i+1)*(g-1)] + (1,)
                     for i in range(g)]
            suffix = [unit(g+j, 2*g) for j in range(g)]
            assert rank(early + suffix, p) == 2*g
            observed = []
            for i, j in product(range(g), range(g-1)):
                late = suffix.copy()
                late[j] = unit(i, 2*g)
                assert len(set(early + late)) == 2*g and all(map(any, early + late))
                value = rank(early + late, p) - (2*g-1)
                observed.append(value)
                trials += 1
            assert tuple(observed) == message
            replies.add(tuple(observed))
        assert len(replies) == 64
    print(f"Untranslated rows: {trials} unit-gap queries on 64 messages over each of four fields")


if __name__ == "__main__":
    for r in (2, 3, 4):
        exchange_cuts(r)
    count_prefixes()
    direct_queries()
