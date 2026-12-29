"""Exact finite checks for the rectangular communication reduction.

Run with Python 3.10+ and assertions enabled.  All fields tested are prime.
The tests address local algebra and probability identities only.  They do
not verify the information bound or the asymptotic streaming theorem.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import prod

if not __debug__:
    raise SystemExit("Run without -O")

def matrices(p, m, n):
    return list(product(range(p), repeat=m*n))

def rows(v, n):
    return [v[i:i+n] for i in range(0, len(v), n)]

def inner(v, w, p):
    assert len(v) == len(w)
    return sum(x*y for x, y in zip(v, w)) % p

def mul(x, y, k, n, p):
    """Flat row-major product, inner dimension k and output width n."""
    assert len(y) == k*n and len(x) % k == 0
    return tuple(inner(row, col, p)
                 for row in rows(x, k) for col in zip(*rows(y, n)))

def rank(matrix, p):
    a = [list(row) for row in matrix]
    height = 0
    for j in range(len(a[0])):
        u = next((i for i in range(height, len(a)) if a[i][j]), None)
        if u is None:
            continue
        a[height], a[u] = a[u], a[height]
        v = a[height]
        inverse = pow(v[j], -1, p)
        for i in range(height+1, len(a)):
            if a[i][j]:
                c = a[i][j]*inverse % p
                a[i] = [(x-c*y) % p for x, y in zip(a[i], v)]
        height += 1
    return height

def residual(a, b, xy, p):
    return tuple((u-v-w) % p for u, v, w in zip(a, b, xy))

def stack_test(p, r, s):
    """Exhaust inputs. Check both conditional laws and all left relations."""
    square = matrices(p, r, r)
    rect = matrices(p, r, s)  # Same flat lists for s by r.
    eye = lambda d, i: tuple(int(i == j) for j in range(d))
    private_a = {(a, x): [u+v+eye(r, i) for i, (u, v) in
                           enumerate(zip(rows(a, r), rows(x, s)))]
                 for a, x in product(square, rect)}
    private_b = {(b, y): [v+eye(s, i)+(0,)*r for i, v in enumerate(rows(y, r))]
                          + [u+(0,)*s+eye(r, i) for i, u in enumerate(rows(b, r))]
                 for b, y in product(square, rect)}
    assert all(rank(m, p) == r for m in private_a.values())
    assert all(rank(m, p) == s+r for m in private_b.values())
    left = {z: [u for u in matrices(p, 1, r) if not any(mul(u, z, r, r, p))]
            for z in square}
    by_a, by_b = defaultdict(Counter), defaultdict(Counter)
    defects = Counter()
    for x, y in product(rect, repeat=2):
        xy = mul(x, y, s, r, p)
        for a, b in product(square, repeat=2):
            z = residual(a, b, xy, p)
            by_a[a, x][z] += 1
            by_b[b, y][z] += 1
            stack = private_a[a, x]+private_b[b, y]
            deficit = 2*r+s-rank(stack, p)
            assert deficit == r-rank(rows(z, r), p)
            defects[deficit] += 1
            # (u, -uX, -u) projects injectively onto each private block.
            assert len(left[z]) == p**deficit
            for u in left[z]:
                if not any(u):
                    continue
                v = u+tuple(-c % p for c in mul(u, x, r, s, p)+u)
                assert any(v[:r]) and any(v[r:])
                assert all(inner(v, col, p) == 0 for col in zip(*stack))
    uniform = Counter({z: len(rect) for z in square})
    for side in (by_a, by_b):
        assert len(side) == len(rect)*len(square)
        assert all(c == uniform for c in side.values())
    print(f"Stack p={p} r={r} s={s}: {sum(defects.values())} inputs,"
          f" defect counts {sorted(defects.items())}, both conditional laws uniform")

def lift_test(p):
    """Randomize the stack with r=s=h=1, defect 1, X=Y=A=1, B=0.

    The original left relation is (1, -1, -1). A public row goes first.
    Enumerate the two private row changes and the public offsets.
    The common invertible column change has no effect on this kernel.
    """
    gl2 = [b for b in matrices(p, 2, 2) if rank(rows(b, 2), p) == 2]
    base = [(1, 1, 1), (1, 1, 0), (0, 0, 1)]
    count = Counter()
    for a, b in product(range(1, p), gl2):
        # Use a,b themselves as row changes and undo them for relations.
        det_inv = pow((b[0]*b[3]-b[1]*b[2]) % p, -1, p)
        inv = tuple(w*det_inv % p for w in (b[3], -b[1], -b[2], b[0]))
        relation = (pow(a, -1, p),)+mul((-1, -1), inv, 2, 2, p)
        private = [tuple(a*x % p for x in base[0])]
        private += rows(mul(b, base[1]+base[2], 2, 3, p), 3)
        for offset in matrices(p, 1, 3):
            matrix = [(1, 0, 0, 0)]+[(w,)+v for w, v in zip(offset, private)]
            v = (-inner(relation, offset, p) % p,)+relation
            assert all(inner(v, col, p) == 0 for col in zip(*matrix))
            assert rank(matrix, p) == 3
            assert v[1] and any(v[2:])
            count[v] += 1
    assert len(count) == p*(p-1)*(p**2-1) and len(set(count.values())) == 1
    tv = 1-F(len(count), p**4-1)
    assert tv <= F((p**3-1)+(p**2-1), p**4-1)
    print(f"Lift p={p}: {sum(count.values())} draws, uniform over"
          f" {len(count)} admissible generators, TV={tv}")

def character_test(p, r, s):
    """Compute the normalized Gram norm by exact character orthogonality."""
    sq = matrices(p, r, r)
    rect = matrices(p, r, s)
    phase_args = {x: [mul(x, y, s, r, p) for y in rect] for x in rect}
    for c in sq:
        d = rank(rows(c, r), p)
        # For each pair of rows the Gram entry depends only on x = X-X'.
        # A nonzero functional takes each residue equally often, sum zero.
        equal_rows = 0
        for x in rect:
            hist = Counter(inner(c, xy, p) for xy in phase_args[x])
            if hist[0] == len(rect):
                equal_rows += 1
            else:
                assert [hist[i] for i in range(p)] == [len(rect)//p]*p
        # All row sums of the normalized Gram are equal. It is nonnegative,
        # so the constant vector attains the operator norm squared.
        assert F(equal_rows, len(rect)) == F(1, p**(s*d))
        # Test a nonconstant signed rank function. Characters in the B
        # variable must emerge as the same frequency in the A variable.
        # Each coefficient is rational by invariance under nonzero scaling.
        level = {z: (-1)**rank(rows(z, r), p) for z in sq}
        def transform(shift):
            sums = [0]*p
            for b in sq:
                z = tuple((x-y) % p for x, y in zip(shift, b))
                phase = (inner(c, b, p)-inner(c, shift, p)) % p
                sums[phase] += level[z]
            return sums
        base = transform((0,)*(r*r))
        assert all(transform(v) == base for v in sq)
        assert len(set(base[1:])) == 1
    print(f"Characters p={p} r={r} s={s}: {len(sq)} frequencies,"
          " additive diagonalization and all squared operator norms exact")

def shell_test(p, r):
    """Check low-frequency moments by enumerating uniform rank shells."""
    square = matrices(p, r, r)
    shells = defaultdict(list)
    for z in square:
        shells[rank(rows(z, r), p)].append(z)
    frequencies = {}
    for j in range(r+1):
        for t, shell in shells.items():
            # A diagonal frequency of rank j. Nonzero phases must balance.
            hist = Counter(sum(z[i*(r+1)] for i in range(j)) % p for z in shell)
            assert len({hist[i] for i in range(1, p)}) == 1
            frequencies[j, t] = F(hist[0]-hist[1], len(shell))
    for u in range(1, r+1):
        # Given rank(U)=v, rank(UV) has the rank law of a v by r matrix.
        uv = Counter()
        ranks = {}
        for v in range(1, u+1):
            ranks[v] = Counter(rank(rows(x, r), p) for x in matrices(p, v, r))
        ranks[0] = Counter({0: 1})
        for v, count in ranks[u].items():
            for j, multiplicity in ranks[v].items():
                uv[j] += count*multiplicity*p**((u-v)*r)
        assert sum(uv.values()) == p**(2*r*u) and uv[u] > 0
        for t in range(r+1):
            moment = sum(w*frequencies[j, t] for j, w in uv.items())
            assert moment == F(p**(2*r*u), p**(t*u))
    print(f"Rank shells p={p} r={r}: {(r+1)**2} character averages,"
          " all product moments exact")

def weights_test():
    n = checks = 0
    for a, m in product((2, 3, 5, 7), (0, 1, 7, 15, 16, 20, 32, 48, 96)):
        # m = minimum residual rank. For m < 16 just cancel constants.
        h = m//4 if m >= 16 else 0
        nodes = [m]+[m-11-i for i in range(1, h+1)]
        for delta in (1, 2, 5):
            r = m+delta
            x = [F(1, a**t) for t in nodes]
            target = F(1, a**r)
            weights = {r: F(1)}
            for i, t in enumerate(nodes):
                weights[t] = -F(1)*prod((target-v)/(x[i]-v)
                                   for j, v in enumerate(x) if j != i)
            tail = sum(abs(weights[t]) for t in nodes[1:])
            assert tail <= F(32, a**12) <= F(1, 128)
            assert abs(weights[m]+1) <= tail
            for u in range(h+1):
                assert sum(w/a**(t*u) for t, w in weights.items()) == 0
                checks += 1
            n += 1
    print(f"Weights: {n} cases, {checks} exact vanishing moments, tail bound verified")

if __name__ == "__main__":
    for case in [(2, 2, 2), (3, 1, 2), (5, 1, 1)]:
        stack_test(*case)
    for p in (2, 3):
        lift_test(p)
    for case in [(2, 2, 3), (3, 2, 1)]:
        character_test(*case)
    for case in [(2, 3), (3, 2)]:
        shell_test(*case)
    weights_test()
