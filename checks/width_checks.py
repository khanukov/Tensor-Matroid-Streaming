"""Exact small examples for the two coupled bases and fixed-order arguments."""
from itertools import combinations, product


def positions(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def rank(rows):
    pivots = {}
    for row in rows:
        while row:
            pivot = row.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = row
                break
            row ^= pivots[pivot]
    return len(pivots)


def coupled(rows):
    """Supply a common tail for every ordered pair, including equal labels."""
    r = rank(rows)
    labels = range(len(rows))
    bases = {frozenset(b) for b in combinations(labels, r)
             if rank(rows[i] for i in b) == r}
    for e, f in product(labels, repeat=2):
        tail = next(b for b in combinations(labels, r - 1)
                    if frozenset((e,) + b) in bases and frozenset((f,) + b) in bases)
        yield ((e, f),) + tuple((i, i) for i in tail)


def widths(cuts):
    # Prefix DP deletes the last leaf. A rooted binary subtree splits its
    # leaves in two. Suppressing its degree-two root preserves the cut value.
    path = [0] * len(cuts)
    branch = [0] * len(cuts)
    for mask in range(1, len(cuts)):
        path[mask] = max(cuts[mask], min(path[mask ^ (1 << i)] for i in positions(mask)))
        branch[mask] = cuts[mask]
        if mask.bit_count() == 1:
            continue
        # Each unordered split has exactly one side missing the lowest bit.
        rest = mask & (mask - 1)
        part = rest
        best = len(cuts)
        while part:
            best = min(best, max(branch[part], branch[mask ^ part]))
            if best <= cuts[mask]:
                break
            part = (part - 1) & rest
        branch[mask] = max(cuts[mask], best)
    return branch[-1], path[-1]


def check_product(left, right):
    r, s = rank(left), rank(right)
    h, cap = r * s, max(r, s)
    rows = [sum(y << (s * j) for j in positions(x)) for x, y in product(left, right)]
    n = len(rows)
    masks = range(1 << n)
    ranks = [rank(rows[i] for i in positions(mask)) for mask in masks]
    assert ranks[-1] == h
    cuts = [ranks[mask] + ranks[mask ^ (len(ranks) - 1)] - h for mask in masks]

    # Count the joint distribution directly, without computing eigenvalues.
    joint = [[0] * n for _ in rows]
    for a, b in product(coupled(left), coupled(right)):
        pairs = [(i * len(right) + j, u * len(right) + v)
                 for (i, u), (j, v) in product(a, b)]
        for i, j in pairs:
            joint[i][j] += 1
        for choice in product(*pairs):
            assert len(set(choice)) == h
            assert ranks[sum(1 << i for i in choice)] == h

    mass = list(map(sum, joint))
    total = sum(mass)
    assert total == n * n * h
    assert max(mass) * h <= total
    assert joint == list(map(list, zip(*joint)))
    for mask in masks:
        side = list(positions(mask))
        weight = sum(mass[i] for i in side)
        cross = 2 * (weight - sum(joint[i][j] for i in side for j in side))
        assert cuts[mask] * total >= h * cross
        assert cross * total * (2 * cap - 1) >= 2 * weight * (total - weight)
    bw, pw = widths(cuts)
    assert 4 * h <= 9 * (2 * cap - 1) * bw and bw <= pw <= h
    if len(left) == r + 1 and len(right) == s + 1:
        assert bw * cap <= h and pw * cap <= 2 * h
    print(f"{len(left)} x {len(right)} labels, H={h}, {len(cuts)} cuts, bw={bw}, pw={pw}")


def cube(d):
    # Every two-coloring, then every family of patterns on d-1 positions.
    size = 1 << d
    halves = [sum(1 << v for v in range(size) if not v & (1 << i))
              for i in range(d)]
    for mask in range(1 << size):
        early = mask.bit_count()
        edges = [((mask ^ (mask >> (1 << i))) & half).bit_count()
                 for i, half in enumerate(halves)]
        assert size * sum(edges) >= 2 * early * (size - early)
    for mask in range(1 << (size // 2)):
        words = list(positions(mask))
        shattered = sum(len({x & subset for x in words}) == 1 << subset.bit_count()
                        for subset in range(size // 2))
        assert shattered >= len(words)
    print(f"Cube d={d}: {1 << size} colorings and {1 << (size // 2)} projection families")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    triangle = (1, 2, 3)
    for other in (triangle, (1, 2, 4, 7), (1, 2, 4, 3, 6)):
        check_product(triangle, other)
    cube(4)
