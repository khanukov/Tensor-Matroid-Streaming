"""Finite checks for the checksum packing and the affine mask trick.

Run python3 -B packing_checks.py, Python 3.10+ and standard library only.
Symbols and positions in checksums start at one. A zero label is an exchange.
These examples test algebraic identities, not asymptotics or communication.
"""
from collections import defaultdict
from itertools import product, permutations
from math import prod

if not __debug__:
    raise SystemExit("Run without -O")


def color(T):
    return sum(i for i, x in enumerate(T, 1) if x == 1) % (len(T)+1)


def change(T, i, x):
    return T[:i] + (x,) + T[i+1:]


def verify_packing():
    shapes = [r for t in range(1, 5) for r in product((2, 3, 4), repeat=t)]
    shapes += [(2, 3, 2, 4, 2), (2, 2, 3, 2, 2, 2), (2,)*8]
    words = edges = overlaps = higher = 0
    for shape in shapes:
        all_words = list(product(*(range(1, r+1) for r in shape)))
        by_color = defaultdict(list)
        for T in all_words:
            by_color[color(T)].append(T)
        assert len(by_color) <= len(shape)+1
        assert max(map(len, by_color.values())) * 2*len(shape) >= prod(shape)
        for U in all_words:
            parents = [change(U, i, 1) for i, x in enumerate(U) if x != 1]
            assert len({color(T) for T in parents}) == len(parents)
            assert all(color(T) != color(U) for T in parents)
            edges += len(parents)
            overlaps += len(parents)*(len(parents)-1)//2
        for group in by_color.values():
            child_owner = {}
            for T in group:
                for i, x in enumerate(T):
                    if x == 1:
                        for j in range(2, shape[i]+1):
                            U = change(T, i, j)
                            assert U not in child_owner and U not in group
                            child_owner[U] = T
            # Each feasible term corresponds to changing any subset of 1s.
            # All possible local nonzero coefficients are permitted here.
            for T in group:
                words += 1
                for U in product(*(range(1, r+1) if x == 1 else [x]
                                   for x, r in zip(T, shape))):
                    if U in child_owner:
                        P = child_owner[U]
                        depth = sum(x != y for x, y in zip(T, U))
                        assert depth >= 1
                        if depth == 1:
                            assert P == T
                        else:
                            assert depth >= 2 and P.count(1) < T.count(1)
                            higher += 1
    assert overlaps and higher
    # With modulus t the final position would have residue zero.
    assert (1+2)%2 == 1%2
    assert color((1,1)) != color((1,2))
    print("Packing: shapes=%d words=%d edges=%d competing-parent pairs=%d higher terms=%d"
          % (len(shapes), words, edges, overlaps, higher))


def rank(A, p):
    """Fraction-free elimination. p=0 uses ordinary integer arithmetic."""
    a = [list(row) for row in A]
    k = 0
    for j in range(len(a[0])):
        h = next((i for i in range(k, len(a)) if a[i][j]), None)
        if h is None:
            continue
        a[k], a[h] = a[h], a[k]
        for i in range(k+1, len(a)):
            if a[i][j] == 0:
                continue
            x, y = a[k][j], a[i][j]
            for u in range(j, len(a[i])):
                z = x*a[i][u] - y*a[k][u]
                a[i][u] = z % p if p else z
        k += 1
    return k


def bits(n):
    return product((0, 1), repeat=n)


def affine(A, b):
    return [(1,) + tuple(b)] + [(1,) + tuple(x ^ y for x, y in zip(r, b)) for r in A]


def verify_affine():
    for p in (0, 2, 3, 5):
        count = 0
        for n in (1, 2, 3):
            for A in permutations(list(bits(n))[1:], n):
                d = rank(A, p)
                for b in bits(n):
                    Z = affine(A, b)
                    assert len(set(Z)) == n+1
                    assert rank(Z, p) == d+1
                    count += 1
        print("Affine masks: characteristic=%d distinct-row cases=%d" % (p, count))


def unit(i, n):
    return tuple(int(i == j) for j in range(n))


def index_matrix(X, query):
    # In the left and right groups use two rows each, plus one fixed
    # extra pivot to keep the query distinct even on an all-zero data row.
    A = [unit(i, 2)+row+(0,) for i, row in enumerate(X)]
    A += [unit(j, 5) for j in (2, 3, 4)]
    if query is not None:
        i, j = query
        A[2+j] = unit(i, 2)+(0, 0, 1)
    assert len(set(A)) == 5 and all(any(row) for row in A)
    return A


def verify_index():
    for p in (0, 2, 3, 5):
        full = deficient = 0
        for X in product(list(bits(2)), repeat=2):
            for query in [None, *product(range(2), repeat=2)]:
                A = index_matrix(X, query)
                loss = 0 if query is None else 1-X[query[0]][query[1]]
                for b in bits(5):
                    assert rank(affine(A, b), p) == 6-loss
                    full += 1-loss
                    deficient += loss
        print("INDEX: characteristic=%d full=%d unit defect=%d" % (p, full, deficient))


def raw_tensor(address, exchanges, p):
    # Full ambient coordinates by Kronecker multiplication. No projection
    # or simplifying assumption about the degree of an expansion term.
    v = [1]
    for x, extra in zip(address, exchanges):
        f = extra if x == 0 else unit(x-1, len(extra))
        v = [a*b % p for a in v for b in f]
    return v


def sparse_rank(rows, p):
    piv = {}
    for row in rows:
        d = {j: a for j, a in enumerate(row) if a}
        while d:
            j = min(d)
            if j not in piv:
                inv = pow(d[j], -1, p)
                piv[j] = {i: x*inv % p for i, x in d.items()}
                break
            z = d[j]
            for i, x in piv[j].items():
                d[i] = (d.get(i, 0)-z*x) % p
                if not d[i]:
                    del d[i]
    return len(piv)


def endpoint(X, query):
    # One group, three shares, one data column. Variable order y1,y2,y3,z,v,u.
    # Equations y_i+X_i z=0, z+v=0, u+v=0, and either z=0 or sum(y_i)+u=0.
    A = [unit(i, 3)+(x, 0, 0) for i, x in enumerate(X)]
    A += [(0, 0, 0, 1, 1, 0), (0, 0, 0, 0, 1, 1)]
    A.append((1, 1, 1, 0, 0, 1) if query else unit(3, 6))
    assert len(set(A)) == 6 and all(any(row) for row in A)
    return A


def verify_products():
    # Positions 1 and 9 have sum 0 mod 10. Their simultaneous change
    # preserves the checksum. All seven remaining positions can carry
    # the anchor and six data columns with no slot markers.
    shape = (2, 3, 2, 2, 2, 2, 2, 2, 2)
    N = prod(shape)
    centers = [(1,)*9, (2, 1, 1, 1, 1, 1, 1, 1, 2)]
    assert color(centers[0]) == color(centers[1])
    data = (1, 2, 3, 4, 5, 6, 7)
    basis = list(product(*(range(1, r+1) for r in shape)))
    columns = [change(T, i, shape[i]) for T in centers for i in data]
    assert len(set(columns)) == 14
    at = [basis.index(w) for w in columns]
    for p in (2, 3, 5, 7):
        V = [(1,) + tuple(1+((2*i+j) % (p-1)) for j in range(1, r))
             for i, r in enumerate(shape)]
        kept = [raw_tensor(w, V, p) for w in basis if w not in columns]
        hit = full = deficient = 0
        for z, X in enumerate(bits(3)):
            if sum(X) not in (1, 2):
                continue
            for target in (0, 1, None):
                loss = 0 if target is None else 2-sum(X)
                added = []
                for h, T in enumerate(centers):
                    A = endpoint(X, h == target)
                    b = tuple(((7*z+11*h) >> i) & 1 for i in range(6))
                    for r, row in enumerate(affine(A, b)):
                        address = list(T)
                        for i, bit in zip(data, row):
                            if bit:
                                address[i] = 0
                        if h == 0 and r % 2 == 0:
                            address[0] = address[8] = 0
                        added.append(tuple(address))
                assert len(set(added)) == len(added) == 14
                assert all(0 in a for a in added)
                rows = [raw_tensor(a, V, p) for a in added]
                proj = [[v[j]*pow(V[data[c % 7]][-1], -1, p) % p
                         for c, j in enumerate(at)] for v in rows]
                for h in (0, 1):
                    A = endpoint(X, h == target)
                    b = tuple(((7*z+11*h) >> i) & 1 for i in range(6))
                    assert [tuple(v[7*h:7*h+7]) for v in proj[7*h:7*h+7]] == affine(A, b)
                assert all(not any(v[:7]) for v in proj[7:])
                hit += sum(bool(x) for v in proj[:7] for x in v[7:])
                assert rank(proj, p) == 14-loss
                assert sparse_rank(kept+rows, p) == N-loss
                full += 1-loss
                deficient += loss
        assert full and deficient and hit
        print("Full tensor: p=%d D=%d full=%d unit defect=%d nonzero cross terms=%d"
              % (p, N, full, deficient, hit))


if __name__ == "__main__":
    verify_packing()
    verify_affine()
    verify_index()
    verify_products()
