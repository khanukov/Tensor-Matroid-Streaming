"""Exact finite checks of exchange, padding, noise and chunk thinning.

Run with Python 3.10+ without -O. Vectors are binary integers. The product
test checks a quadratic-form inequality on every real function for the
specified finite powers. It does not test asymptotic hypercontractivity,
the rank gadget or the communication simulation.
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import prod


def span(vectors):
    points = {0}
    for v in vectors:
        points |= {x ^ v for x in points}
    return points


def check_psd(matrix):
    """Exact symmetric elimination. A zero diagonal forces a zero row."""
    for i, row in enumerate(matrix):
        assert row[i] >= 0
        if not row[i]:
            assert not any(row[i:])
            continue
        for j in range(i+1, len(row)):
            if row[j]:
                scale = row[j] / row[i]
                for k in range(j, len(row)):
                    matrix[j][k] -= scale * row[k]


def exchange(alphabet, rank):
    bases = [b for b in permutations(alphabet, rank) if len(span(b)) == 2**rank]
    mu = {x: F(sum(b[0] == x for b in bases), len(bases)) for x in alphabet}
    law = {(x, y): F(0) for x, y in product(alphabet, repeat=2)}
    pair = law.copy()
    for b in bases:
        extra = set(alphabet) - span(b[1:]) - {b[0]}
        assert extra
        for v in extra:
            mass = F(1, len(bases)*len(extra))
            law[b[0], v] += mass
            for x, y in product((b[0], v), repeat=2):  # independent padding
                pair[x, y] += mass / 4
    for x in alphabet:
        assert all(sum(b[j] == x for b in bases) == mu[x]*len(bases)
                   for j in range(rank))
        assert sum(pair[x, y] for y in alphabet) == mu[x]
        for y in alphabet:
            assert law[x, y] == law[y, x]
            assert 2*pair[x, y] == law[x, y] + (x == y)*mu[x]
    # The pair kernel dominates an independent refresh of mass 1-rho.
    rho = 1 - min(pair[x, y] / (mu[x]*mu[y]) for x, y in pair)
    assert 0 <= rho < 1
    check_psd([[pair[x, y] for y in alphabet] for x in alphabet])
    return mu, pair, rho


def shuffled(mu, pair, rho, t=3, free=2):
    """Compare to noise, with equal or opposite choices at the fixed position."""
    words = list(product(mu, repeat=t))
    choices = list(combinations(range(t), free))
    theta = 1 - F(free, t)*(1-rho)
    fixed = {(x, y): mu[x]*(x == y) for x, y in pair}
    noisy = {(x, y): theta*fixed[x, y] + (1-theta)*mu[x]*mu[y] for x, y in pair}

    exchange_law = {key: 2*pair[key] - fixed[key] for key in pair}

    def difference(x, y, other):
        joint = sum(prod((pair if i in subset else other)[a, b]
                         for i, (a, b) in enumerate(zip(x, y)))
                    for subset in choices) / len(choices)
        return prod(noisy[a, b] for a, b in zip(x, y)) - joint

    for other in (fixed, exchange_law):
        matrix = [[difference(x, y, other) for y in words] for x in words]
        assert all(sum(row) == 0 for row in matrix)
        check_psd(matrix)
    return len(words), theta


def thinning(q, chunks=4):
    """Fractional weights, including unread addresses and repeated chunks."""
    lam = F(1, 2**q)
    visits = {frozenset(w) for n in range(q+1)
              for w in product(range(chunks), repeat=n)}
    colors = list(product((0, 1), repeat=chunks))
    weights = {}
    for a in visits:
        for c in (0, 1):
            weights[a, c] = [lam * 2**len(a) * all(z[i] == c for i in a)
                             for z in colors]
            assert sum(weights[a, c]) == len(colors)*lam
        assert all(x+y <= 1 for x, y in zip(weights[a, 0], weights[a, 1]))
    for a, b in product(visits, repeat=2):
        for c in (0, 1):
            moment = sum(x*y for x, y in zip(weights[a, 0], weights[b, c]))
            factor = (2**len(a & b)) if c == 0 else int(not a & b)
            assert moment == len(colors)*lam**2*factor
    print(f"q={q}, lambda={lam}, {len(visits)} visit sets, {len(colors)} colorings")


if __name__ == "__main__":
    for name, alphabet, rank in [("SPC[3,2]", (1, 2, 3), 2),
                                 ("K4-edge", (1, 2, 3, 4, 5), 3)]:
        mu, pair, rho = exchange(alphabet, rank)
        assert (len(set(mu.values())) == 1) == (rank == 2)
        size, theta = shuffled(mu, pair, rho)
        print(f"{name}: mu={[str(x) for x in mu.values()]}, rho={rho}, "
              f"theta={theta}, PSD for both fixed choices on {size} words")
    for q in (1, 2, 3, 4):
        thinning(q)
