"""Exact finite checks for the field-independent one-pass construction.

Run python3 -B universal_checks.py with Python 3.10+ and assertions enabled.
These examples check local algebra and conditional laws. They neither simulate
all possible orders nor prove the asymptotic lower bound. No external packages.
"""

from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import comb, prod
from random import Random

if not __debug__:
    raise SystemExit("Run without -O so that assertions are checked")


def rank(matrix, prime):
    """Eliminate with integers over Q (prime=0) or modulo a prime."""
    a = [list(row) for row in matrix]
    h = 0
    for j in range(len(a[0])):
        pivot = next((i for i in range(h, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[h], a[pivot] = a[pivot], a[h]
        p = a[h][j]
        for i in range(h + 1, len(a)):
            u = a[i][j]
            if not u:
                continue
            # Replace row i by p times itself minus u times the pivot row.
            # The pivot is nonzero in the field in which we are working.
            for v in range(j, len(a[0])):
                x = p * a[i][v] - u * a[h][v]
                a[i][v] = x % prime if prime else x
        h += 1
    return h


def logical_matrix(shares, t, query):
    """Build binary equations directly. Columns are ordered y, z, v, u."""
    m, k = len(shares), len(shares[0])
    w = t // 2
    assert t % 2 == 0 and m % t == 0
    n = m + k + 2 * w
    rows = []

    def add(*indices):
        r = [0] * n
        for index in indices:
            assert not r[index]
            r[index] = 1
        rows.append(r)

    for l, values in enumerate(shares):
        add(l, *(m + j for j, x in enumerate(values) if x))
    for h in range(w):
        v = m + k + h
        add(v, *range(m, m + k))
        add(v + w, v)
    for j in range(k):
        if query is None or j != query[1]:
            add(m + j)
        else:
            i = query[0]
            add(*range(i * t, (i + 1) * t), *range(n - w, n))
    assert len(rows) == n
    return rows


def lift(rows, mask, rng):
    first = [1, 0, *mask]
    out = [first, [1-x for x in first]]
    for r in rows:
        candidate = [1, 0, *(x ^ b for x, b in zip(r, mask))]
        if rng.randrange(2):
            candidate = [1-x for x in candidate]
        out.append(candidate)
    assert len(set(map(tuple, out))) == len(out)
    return out


def rank_checks():
    rng = Random(294729)
    fields = (0, 2, 3, 5, 7)
    totals = Counter()
    cases = 0

    def check(shares, t, query, masks):
        nonlocal cases
        w = t // 2
        expected = 0
        if query is not None:
            i, j = query
            bit = sum(row[j] for row in shares[i*t:(i+1)*t]) - w
            assert bit in (-1, 0, 1)
            expected = 1 - abs(bit)
        rows = logical_matrix(shares, t, query)
        candidates = [rows]
        for b in masks:
            assert len(b) == len(rows)
            candidates.append(lift(rows, b, rng))
        for a in candidates:
            assert len(a) == len(a[0])
            for p in fields:
                actual = len(a) - rank(a, p)
                assert actual == expected, (p, t, shares, query, expected, actual)
                totals[actual] += 1
            cases += 1

    # All one-bit inputs and share choices at t=4, with sampled row complements.
    for t in (4,):
        for v in legal(t):
            for query in (None, (0, 0)):
                check([[x] for x in v], t, query, [tuple(rng.randrange(2) for _ in range(2*t+1)) for _ in range(18)])
    # Vary the test location, sharing, masks, dimensions and characteristic.

    for t in (4, 6, 8, 10):
        pool = list(legal(t))
        for _ in range(4):
            m, k = 2, 3
            n = m*t + k + t
            shares = []
            for i in range(m):
                cols = [rng.choice(pool) for _ in range(k)]
                shares.extend(zip(*cols))
            masks = [[0] * n, [1] * n, [rng.randrange(2) for _ in range(n)]]
            for query in [None, *product(range(m), range(k))]:
                check(shares, t, query, masks)
    print(f"rank: {cases} matrix instances x Q, F2, F3, F5, F7")
    print(f"rank: {totals[0]} full, {totals[1]} nullity one")


def legal(t):
    w = t // 2
    return (x for x in product((0, 1), repeat=t) if abs(sum(x)-w) <= 1)


def word_probability(x):
    d = len(x)
    return F(1, (2 if sum(x) == d//2 else 4)*comb(d, sum(x)))


def posterior_checks():
    pairs = masks = observations = 0
    for t in (4, 6, 8):
        w = t//2
        words = [(x, word_probability(x)) for x in legal(t)]
        for mask in range(1 << t):
            e = mask.bit_count()
            keep = [i for i in range(t) if not (mask >> i) & 1]
            counts = defaultdict(lambda: [F(0), F(0)])
            for x, prob in words:
                counts[tuple(x[i] for i in keep)][abs(sum(x)-w)] += 2*prob
            assert [sum(v[b] for v in counts.values()) for b in range(2)] == [1, 1]
            tv = sum(max(0, p-q) for p, q in counts.values())
            assert tv <= F(2*(t-e), t*(e+2))
            for y, (p, q) in counts.items():
                if p:
                    a = w-sum(y)
                    ratio = F(w+1, 2*w)*(F(a, e-a+1)+F(e-a, a+1))
                    assert q == ratio*p
                    assert ratio >= F((w+1)*e, w*(e+2))
            pairs += len(words)
            masks += 1
            observations += len(counts)
    print(f"posterior: {masks} erasure sets, {pairs} word/set pairs, "
          f"{observations} observed strings")


def channel_checks():
    # Conditional on all other columns, a share is either absent (early)
    # or observed together with an extra suffix label sampled given its value.
    # Degenerate and asymmetric probabilities are intentional.
    rates = [(F(1, 5), F(4, 5)), (F(2, 3), F(1, 6)),
             (F(0), F(3, 4)), (F(1), F(1)), (F(1), F(1, 2)), (F(0), F(0))]
    t = len(rates)
    common = [min(row) for row in rates]
    channel = {}
    for i, row in enumerate(rates):
        q = common[i]
        for x in (0, 1):
            r = row[x]
            tag = F(i + x + 1, t + 2)
            direct = {None: r, (x, 0): (1-r) * tag, (x, 1): (1-r) * (1-tag)}
            # First erase at the common rate q. Only if revealed, choose
            # between a second erasure and an actual marked observation.
            residual = (r - q)/(1 - q) if q < 1 else F(0)
            composed = {None: q+(1-q)*residual,
                        (x, 0): (1-q)*(1-residual)*tag,
                        (x, 1): (1-q)*(1-residual)*(1-tag)}
            assert direct == composed and sum(direct.values()) == 1
            channel[i, x] = {a: p for a, p in direct.items() if p}

    # Compute the actual posterior and compare with the idealized channel.
    def posterior_square(ideal):
        law = defaultdict(lambda: [F(0), F(0)])
        words = list(legal(t))
        for x in words:
            laws = []
            for i, bit in enumerate(x):
                if ideal:
                    q = common[i]
                    d = {None: q, (bit, 0): 1-q}
                else:
                    d = channel[i, bit]
                laws.append([(a, p) for a, p in d.items() if p])
            for outcome in product(*laws):
                obs, ps = zip(*outcome)
                law[obs][abs(sum(x) - t//2)] += prod(ps)*word_probability(x)
        assert sum(a+b for a, b in law.values()) == 1
        return sum((a-b)**2 / (a+b) for a, b in law.values())

    ideal, actual = posterior_square(True), posterior_square(False)
    assert 0 < actual < ideal < 1
    # A negative control: conditioning on an asymmetric erasure event
    # without first passing to the common erasure channel leaks information.
    assert rates[0][1] / sum(rates[0]) == F(4, 5)
    print(f"asymmetric channel: posterior bias squared {actual} < {ideal} "
          "(common erasures)")
    print("negative control: first share given its erasure has probability 4/5 of one")


if __name__ == "__main__":
    rank_checks()
    posterior_checks()
    channel_checks()
