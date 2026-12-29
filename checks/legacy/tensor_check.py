"""Finite algebra checks for private directions in tensor powers.

Run with Python 3.10+ (standard library only, without -O). Words use letter
0 for the distinguished basis element. For each base configuration, enumerate
all ordered bases and all admissible exchanges, then sample from them. Check
the actual ground-set labels and compute projections using tensor products
of normalized local coordinates. For small examples also construct all
selected rows in the tensor basis and recompute the rank directly.

This script does not test complement spanning, asymptotic packing, mixing,
or communication lower bounds. The examples deliberately force nonzero
off-diagonal terms and conflicts between potential directions.
"""
from collections import Counter
from itertools import permutations, product
from math import prod
from random import Random


def unit(n, i):
    return tuple(int(j == i) for j in range(n))


def rank(rows, p):
    pivots = {}
    for row in rows:
        v = list(row)
        for j in range(len(v)):
            x = v[j]
            if not x:
                continue
            if j not in pivots:
                inv = pow(x, -1, p)
                pivots[j] = [a*inv % p for a in v]
                break
            v = [(a-x*b) % p for a, b in zip(v, pivots[j])]
    return len(pivots)


def coordinates(base, extra, p):
    """Solve sum x_i base_i = extra, treating base as a list of rows."""
    r = len(base)
    rows = [list(c) + [y] for c, y in zip(zip(*base), extra)]
    for j in range(r):
        pivot = next(i for i in range(j, r) if rows[i][j] % p)
        rows[j], rows[pivot] = rows[pivot], rows[j]
        a = pow(rows[j][j], -1, p)
        rows[j] = [x*a % p for x in rows[j]]
        for i in range(r):
            if i != j:
                rows[i] = [(x-rows[i][j]*y) % p for x, y in zip(rows[i], rows[j])]
    return tuple(row[-1] for row in rows)


def configurations(p):
    for r in (2, 3):
        yield f"SPC[{r+1},{r}]", [unit(r, j) for j in range(r)] + [(p-1,)*r]
    if p >= 3:
        yield "four points on a line", [(1, 0), (0, 1), (1, 1), (1, 2)]
    # Incidence representation with vertex 0 deleted. The shared edge 02
    # lies in two triangles; the other four edges lie in one triangle each.
    yield "K4-edge", [
        tuple((int(j == a)-int(j == b)) % p for j in (1, 2, 3))
        for a, b in [(0, 1), (0, 2), (0, 3), (1, 2), (2, 3)]
    ]


def exchanges(config, p):
    """Return each basis once, with its nonempty list of legal replacements."""
    n, r = len(config), len(config[0])
    catalog = []
    counts, graph = Counter(), set()
    for B in permutations(range(n), r):
        base = [config[j] for j in B]
        if rank(base, p) != r:
            continue
        allowed = []
        counts[B[0]] += 1
        for e, v in enumerate(config):
            if e in B:
                continue
            raw = coordinates(base, v, p)
            if not raw[0]:
                continue
            scale = pow(raw[0], -1, p)
            coeff = tuple(x*scale % p for x in raw)
            assert coeff[0] == 1 and any(coeff[1:])
            assert all(sum(c*b[i] for c, b in zip(coeff, base)) % p == scale*v[i] % p
                       for i in range(r))
            j = next(i for i in range(1, r) if coeff[i])
            allowed.append((e, coeff, j))
            graph.add((B[0], e))
        assert allowed
        catalog.append((B, allowed))
    assert graph == set(permutations(range(n), 2))
    if n == 5:
        assert len(set(counts.values())) > 1
    return catalog


def random_matrix(k, defect, p, rng):
    def gl():
        while True:
            W = [[rng.randrange(p) for _ in range(k)] for _ in range(k)]
            if rank(W, p) == k:
                return W
    X, Y = gl(), gl()
    W = [[sum(X[i][a]*Y[a][j] for a in range(k-defect)) % p
          for j in range(k)] for i in range(k)]
    assert rank(W, p) == k-defect
    return W


def activation(a, p):
    # The alternating sum of these 0/1 entries is a modulo p.
    z = a if a <= p//2 else a-p
    bits = [0]*(p-1)
    for h in range(abs(z)):
        bits[2*h + int(z < 0)] = 1
    assert sum((-1)**j*x for j, x in enumerate(bits)) % p == a
    return bits


def encode(W, p):
    k = len(W)
    m, L = p-1, (p-1)*k
    # Public rows followed by the k actual matrix rows.
    for j in range(k):
        for h in range(m-1):
            a = m*j+h
            yield tuple(int(i in (a, a+1)) for i in range(L))
    for row in W:
        yield tuple(b for x in row for b in activation(x, p))


def swap(T, a, j):
    return T[:a] + (j,) + T[a+1:]


def one_trial(config, catalog, p, k, rng, stats, tiny=False):
    r = len(config[0])
    m, L = p-1, (p-1)*k
    data_size = 2*L + (0 if tiny else 2)
    t = data_size + (1 if tiny else 4)
    factors = []
    for _ in range(t):
        B, moves = rng.choice(catalog)
        e, coeff, j = rng.choice(moves)
        factors.append((B, e, coeff, j))
    letters = [f[3] for f in factors]

    def neighbour(T, a):
        return swap(T, a, letters[a])

    origin = (0,)*t
    centres = [origin]
    if not tiny:
        # A cubic replacement from the origin reaches a removed column of
        # T1. T1 and T2 also share a potential child, which must be avoided.
        T1 = neighbour(neighbour(origin, data_size), data_size+1)
        T2 = neighbour(neighbour(origin, data_size), data_size-1)
        centres.extend([T1, T2])
        if rng.randrange(2):
            centres.append(neighbour(neighbour(T1, data_size+2), data_size+3))
    centres.sort(key=lambda T: -T.count(0))
    assert len({T.count(0) % 2 for T in centres}) == 1
    parents = Counter(swap(T, i, j) for T in centres
                      for i in range(t) if T[i] == 0 for j in range(1, r))
    stats["conflicts"] += sum(v > 1 for v in parents.values())
    dirs = []
    for T in centres:
        private = [i for i in range(data_size) if T[i] == 0
                   and all(parents[swap(T, i, j)] == 1 for j in range(1, r))]
        assert len(private) >= 2*L and 0 in private
        private.remove(0)
        rng.shuffle(private)
        dirs.append([0] + private[:2*L-1])

    targets = [neighbour(T, i) for T, P in zip(centres, dirs) for i in P[:L]]
    assert len(set(targets)) == len(targets) and not set(targets).intersection(centres)
    scalars = [factors[i][2][letters[i]] for P in dirs for i in P[:L]]
    stats["nonunit_scales"] += sum(x != 1 for x in scalars)
    stats["not_signs"] += sum(x not in (1, p-1) for x in scalars)
    D, M = r**t, len(centres)
    dense = D <= 512
    if dense:
        words = list(product(range(r), repeat=t))
        kept = [unit(D, i) for i, U in enumerate(words) if U not in targets]
        assert len(kept) == D-M*L

    for bad in range(-1, M):
        defect = 0 if bad == -1 else 1 + bad % k
        addresses, projected, full_rows = set(), [], []
        for layer, (T, P) in enumerate(zip(centres, dirs)):
            W = random_matrix(k, defect if layer == bad else 0, p, rng)
            if bad == -1 and layer == 0:
                W = [list(unit(k, i)) for i in range(k)]
            encoded = list(encode(W, p))
            assert len(encoded) == L and rank(encoded, p) == L-(defect if bad == layer else 0)
            for slot, bits in enumerate(encoded):
                active = {i for i, x in zip(P[:L], bits) if x}
                active.add(P[L+slot])  # own marker, on every slot including public ones
                for i in range(data_size, t):
                    if T[i] == 0 and (rng.randrange(2) or (bad == -1 and layer == 0)):
                        active.add(i)
                addr = tuple(e if i in active else B[T[i]]
                             for i, (B, e, _, _) in enumerate(factors))
                assert addr not in addresses
                addresses.add(addr)
                assert any(x not in B for x, (B, _, _, _) in zip(addr, factors))
                recovered = tuple(0 if x == e else B.index(x)
                                  for x, (B, e, _, _) in zip(addr, factors))
                assert recovered == T
                assert [i for i, a in enumerate(P[L:]) if addr[a] == factors[a][1]] == [slot]
                local = [coeff if x == e else unit(r, B.index(x))
                         for x, (B, e, coeff, _) in zip(addr, factors)]

                def entry(U):
                    return prod(vec[j] for vec, j in zip(local, U)) % p

                raw = [entry(U) for U in targets]
                row = [x*pow(a, -1, p) % p for x, a in zip(raw, scalars)]
                assert not any(row[:L*layer])
                diag = row[L*layer:L*(layer+1)]
                assert diag == list(bits)
                quotient = [sum((-1)**h*diag[m*j+h] for h in range(m)) % p
                            for j in range(k)]
                assert quotient == ([0]*k if slot < L-k else W[slot-(L-k)])
                for i, x in enumerate(row):
                    if x and i//L != layer:
                        assert T.count(0) > centres[i//L].count(0)
                        assert sum(a != b for a, b in zip(T, targets[i])) >= 3
                        stats["higher_terms"] += 1
                projected.append(raw)
                if dense:
                    v = [1]
                    for u in local:
                        v = [x*y % p for x in v for y in u]
                    assert [v[words.index(U)] for U in targets] == raw
                    full_rows.append(v)
                stats["slots"] += 1
        assert len(addresses) == len(targets)
        assert rank(projected, p) == M*L-defect
        if dense:
            assert rank(kept+full_rows, p) == D-defect
            stats["dense"] += 1
        stats["full" if bad == -1 else "defect"] += 1
        stats["defect_gt_1"] += int(defect > 1)


def main():
    rng = Random(50316)
    for p in (2, 3, 5):
        for x in range(p):
            activation(x, p)
        for name, config in configurations(p):
            catalog = exchanges(config, p)
            stats = Counter()
            one_trial(config, catalog, p, 1, rng, stats, tiny=True)
            for k in (1, 2, 3):
                for _ in range(5):
                    one_trial(config, catalog, p, k, rng, stats)
            assert stats["higher_terms"] and stats["conflicts"] and stats["defect_gt_1"]
            if name == "four points on a line" and p == 5:
                assert stats["not_signs"]
            print(f"F_{p} {name}: {len(catalog)} bases; {dict(stats)}")


if __name__ == "__main__":
    main()
