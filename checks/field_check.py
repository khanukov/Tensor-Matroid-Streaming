"""Independent mixed-factor tests over F_4. Run Python 3.10+ without -O.

Each placement tests every triple of binary 2-by-2 matrices with at most
one singular matrix. We check the normalized six-column projection and
also eliminate the original, unnormalized tensor rows over F_2 by restriction
of scalars. The second calculation uses no exchange coefficients.

The three centers are hand-picked before choosing any local bases. These
finite tests do not estimate packing density or prove a streaming bound.
"""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import prod
from typing import NamedTuple


# 0, 1, w, 1+w with w^2 = w+1. Addition is XOR.
MUL = ((0, 0, 0, 0), (0, 1, 2, 3), (0, 2, 3, 1), (0, 3, 1, 2))
INV = (None, 1, 3, 2)
LINE = ((1, 0), (0, 1), (1, 1), (1, 2), (1, 3))
PLANE = ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 2, 0), (1, 0, 3), (1, 1, 1))
TYPES = (PLANE, LINE, LINE, LINE, PLANE, LINE, LINE, PLANE)
RANKS = tuple(len(config[0]) for config in TYPES)
DIM = prod(RANKS)

# Zero designates the first basis symbol. Positions 5, 6, 7 are padding.
CENTERS = ((0, 0, 0, 0, 0, 0, 0, 0),
           (0, 0, 0, 0, 1, 1, 0, 0),
           (0, 0, 0, 0, 0, 1, 1, 0))
ENTRIES = ((0, 1), (1, 3), (2, 0))
MARKERS = ((4, 3), (0, 2), (1, 3))


def child(t, i, j):
    return t[:i] + (j,) + t[i+1:]


def check_privacy():
    counts = Counter(child(t, i, j) for t in CENTERS
                     for i, symbol in enumerate(t) if symbol == 0
                     for j in range(1, RANKS[i]))
    for t, entries, markers in zip(CENTERS, ENTRIES, MARKERS):
        assert len(set(entries + markers)) == 4
        for i in entries + markers:
            assert i < 5 and t[i] == 0
            assert all(counts[child(t, i, j)] == 1 for j in range(1, RANKS[i]))
    # At the third center, direction 4 looks private if only symbol 2 is
    # inspected. Symbol 1 reaches a padding child of the second center.
    assert counts[child(CENTERS[2], 4, 2)] == 1
    assert counts[child(CENTERS[2], 4, 1)] == 2


class Move(NamedTuple):
    basis: tuple
    extra: int
    coeff: tuple
    leading: int
    target: int


def combine(vecs, weights):
    ans = [0] * len(weights)
    for vec, weight in zip(vecs, weights):
        for j, x in enumerate(vec):
            ans[j] ^= MUL[weight][x]
    return tuple(ans)


def catalog(config):
    """Brute-force coordinates and check the exact ordered exchange law."""
    r = len(config[0])
    labels = range(len(config))
    moves, first, joint = [], Counter(), Counter()
    for basis in permutations(labels, r):
        vecs = [config[x] for x in basis]
        lookup = {combine(vecs, c): c for c in product(range(4), repeat=r)}
        if len(lookup) != 4**r:
            continue
        first[basis[0]] += 1
        options = [x for x in labels if x not in basis and lookup[config[x]][0]]
        assert options
        for x in options:
            joint[basis[0], x] += Fraction(1, len(options))
            raw = lookup[config[x]]
            c = tuple(MUL[INV[raw[0]]][u] for u in raw)
            assert c[0] == 1 and any(c[1:])
            assert combine(vecs, c) == tuple(MUL[INV[raw[0]]][u] for u in config[x])
            for j in range(1, r):
                if c[j]:
                    moves.append(Move(basis, x, c, raw[0], j))
    for x in labels:
        assert first[x] == sum(joint[x, y] for y in labels) > 0
        assert all(joint[x, y] == joint[y, x] > 0 for y in labels if y != x)
    assert (len(set(first.values())) > 1) == (config == PLANE)
    return moves


def rank4(rows):
    pivots = {}
    for v in rows:
        for j in range(len(v)):
            x = v[j]
            if not x:
                continue
            if j not in pivots:
                pivots[j] = tuple(MUL[INV[x]][y] for y in v)
                break
            v = tuple(y ^ MUL[x][z] for y, z in zip(v, pivots[j]))
    return len(pivots)


def ambient_pair(address):
    """Bit-pack the two binary rows for v and w*v in original coordinates.

    Concatenating scaled copies forms a tensor product. This implementation
    uses only w^2*v = v + w*v and the original address labels.
    """
    row, times_w, width = 1, 2, 2
    for config, label in zip(TYPES, address):
        vector = config[label]
        copies = (0, row, times_w, row ^ times_w)
        multiples = (0, times_w, row ^ times_w, row)
        row = sum(copies[x] << (i*width) for i, x in enumerate(vector))
        times_w = sum(multiples[x] << (i*width) for i, x in enumerate(vector))
        width *= len(vector)
    assert width == 2*DIM
    return row, times_w


def extend(pivots, rows):
    """Ordinary binary elimination on the 2*DIM columns."""
    for x in rows:
        while x:
            j = x.bit_length() - 1
            if j not in pivots:
                pivots[j] = x
                break
            x ^= pivots[j]


def trials():
    matrices = tuple(product(product((0, 1), repeat=2), repeat=2))
    # Reference defects use the binary determinant and zero test alone.
    defect = {}
    for m in matrices:
        (a, b), (c, d) = m
        defect[m] = 0 if a*d != b*c else (1 if a | b | c | d else 2)
    assert Counter(defect.values()) == {0: 6, 1: 9, 2: 1}
    for triple in product(matrices, repeat=3):
        d = [defect[m] for m in triple]
        if d.count(0) >= 2:
            yield triple, sum(d)


def check_placement(moves, order, index, counts):
    assert tuple(TYPES[i] for i in order) == TYPES
    assert len({m.leading for m in moves}) > 1
    goals = [(child(t, i, moves[i].target), moves[i].coeff[moves[i].target])
             for t, entries in zip(CENTERS, ENTRIES) for i in entries]
    assert len({scale for _, scale in goals}) > 1

    def label(t, active):
        return tuple(moves[i].extra if i in active else moves[i].basis[t[i]]
                     for i in order)

    basis = set(product(*(moves[i].basis for i in order)))
    removed = {label(t, ()) for t, _ in goals}
    assert len(removed) == 6 and removed <= basis
    retained = basis - removed
    assert len(retained) == DIM - 6
    # Only the retained rows are shared across trials. Each trial continues
    # elimination with a fresh copy of their original ambient pivots.
    shared = {}
    for addr in sorted(retained):
        extend(shared, ambient_pair(addr))
    assert len(shared) == 2*(DIM-6)

    options, seen = {}, set()
    for h, t in enumerate(CENTERS):
        free = [i for i in (5, 6, 7) if t[i] == 0]
        for slot, bits in product(range(2), product((0, 1), repeat=2)):
            fiber = []
            for pad in product((0, 1), repeat=len(free)):
                active = {MARKERS[h][slot]}
                active.update(i for i, b in zip(ENTRIES[h], bits) if b)
                active.update(i for i, b in zip(free, pad) if b)
                addr = label(t, active)
                assert addr not in basis and addr not in seen
                seen.add(addr)
                row = []
                for goal, scale in goals:
                    v = INV[scale]
                    for i, j in enumerate(goal):
                        coeff = moves[i].coeff[j] if i in active else int(t[i] == j)
                        v = MUL[v][coeff]
                    row.append(v)
                assert tuple(row[2*h:2*h+2]) == bits
                for j, x in enumerate(row):
                    if x and j//2 != h:
                        assert t.count(0) > CENTERS[j//2].count(0)
                        counts['cross'] += 1
                fiber.append((tuple(row), ambient_pair(addr)))
            options[h, slot, bits] = fiber
    counts['options'] += len(seen)

    def check(triple, expected, seed):
        pivots, projected = shared.copy(), []
        for h, m in enumerate(triple):
            for slot, bits in enumerate(m):
                fiber = options[h, slot, bits]
                pick = -1 if seed is None else (seed + 3*h + slot) % len(fiber)
                row, raw_pair = fiber[pick]
                projected.append(row)
                extend(pivots, raw_pair)
        assert rank4(projected) == 6 - expected
        assert len(pivots) == 2*(DIM-expected)

    for number, (triple, defect) in enumerate(trials()):
        check(triple, defect, number + index)
        counts[defect] += 1

    # Outside the promise, two rank-one blocks can have joint defect one.
    # Marker 4 and padding 5 permit a cross term into the second block.
    if moves[4].coeff[1]:
        singular = ((0, 1), (0, 1))
        check((singular, singular, ((1, 0), (0, 1))), 1, None)
        counts['witnesses'] += 1


def main():
    if not __debug__:
        raise RuntimeError('Run without -O to enable all checks')
    check_privacy()
    catalogs = {config: catalog(config) for config in (LINE, PLANE)}
    counts = Counter()
    leading, scales, targets = set(), set(), set()
    for n in range(6):
        moves = []
        order = list(range(len(TYPES)))
        for i, config in enumerate(TYPES):
            choices = catalogs[config]
            moves.append(choices[(97*n + 29*i + 3) % len(choices)])
            positions = [j for j, c in enumerate(TYPES) if c == config]
            order[i] = positions[(positions.index(i)+n) % len(positions)]
        leading.update(move.leading for move in moves)
        for entries in ENTRIES:
            for i in entries:
                scales.add(moves[i].coeff[moves[i].target])
                targets.add(moves[i].target)
        check_placement(moves, order, n, counts)
    assert leading == scales == {1, 2, 3} and targets == {1, 2}
    assert counts['cross'] and counts['witnesses']
    assert [counts[d] for d in range(3)] == [6*216, 6*972, 6*108]
    print(f'F_4, ranks {RANKS}, ambient dimension {DIM}, 6 placements')
    print('Leading and column factors each cover 1, w, 1+w. Child symbols 1 and 2.')
    print(f"{counts['options']} slot options (distinct within each placement), "
          f"{counts['cross']} nonzero off-block coefficients")
    print('Full ambient and projected rank checks by defect:',
          {d: counts[d] for d in range(3)})
    print("Outside the promise, two singular blocks give defect one in",
          counts['witnesses'], "placements.")


if __name__ == '__main__':
    main()
