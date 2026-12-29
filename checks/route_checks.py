"""Finite tests of the split-route description in the graph note.

All routes in a copy share an endpoint permutation across the four copies.
At internal layers the assignments are separate bijections. The two toy
prefixes are fixed sets of addresses, outside the asymptotic parameter range.
"""
from fractions import Fraction
from itertools import permutations, product
from math import ceil, log
from random import Random


def early(c, step, target, h):
    # Copy 0 can break only at step 1 and copy 1 only at step 3.
    if c < 2:
        return step == 1 + 2*c
    if h == 2:
        return step == 1
    if c == 2:
        return ((step == 1 and target == 0) or
                (step == 3 and target == 1) or step == 5)
    return step == 3 and target != 0


def routes(pi, layers):
    # Each route includes the source, all internal vertices and the terminal.
    return tuple(tuple(zip(range(len(pi)), *copy, pi)) for copy in layers)


def read_lists(paths, h):
    """The decoder sees separate arrays, never pairs of split pieces."""
    result = {}
    k = len(paths[0])
    for i in range(k):
        cuts = [next((t for t in range(1, 2*h, 2)
                      if early(c, t, paths[c][i][t], h)), None)
                for c in range(4)]
        for c, t in enumerate(cuts):
            path = paths[c][i]
            if None in cuts:
                result[c, 'whole', i] = path
            else:
                result[c, 'start', i] = path[:t]
                result[c, 'end', path[-1]] = path[t:]
    return result


def late_edges(lists, h):
    # A directed layer index unambiguously identifies the two vertex layers.
    edges = set()
    for (c, side, _), path in lists.items():
        offset = 2*h+1-len(path) if side == 'end' else 0
        for t, (x, y) in enumerate(zip(path, path[1:]), offset+1):
            if not early(c, t, y, h):
                edges.add((c, t, x, y))
    return edges


def predict(lists, h):
    # A fixed predictor matching equal depth profiles in increasing order.
    # Reconstruction works for any fixed predictor on its correct sources.
    pools = {}
    for c, side, j in sorted(lists):
        if c == 0 and side == 'end':
            profile = tuple(2*h+1-len(lists[a, side, j]) for a in range(4))
            pools.setdefault(profile, []).append(j)
    guesses = {}
    for c, side, i in sorted(lists):
        if c == 0 and side == 'start':
            profile = tuple(len(lists[a, side, i]) for a in range(4))
            guesses[i] = pools[profile].pop(0)
    return guesses


def slots(k, t, left, right):
    # True means the slot name is a terminal, False means it is a source.
    names = [(False, i) for i in range(k) if i not in left or t < left[i]]
    names += [(True, j) for j in sorted(right) if t >= right[j]]
    assert len(names) == len(set(names)) == k
    return names


def encode(paths, lists, h):
    pi = tuple(path[-1] for path in paths[0])
    k = len(pi)
    guesses = predict(lists, h)
    good = {i for i in range(k-1) if guesses.get(i) == pi[i]}
    partial = {i: j for i, j in enumerate(pi) if i not in good}
    inv = {j: i for i, j in enumerate(pi)}
    payload = []
    for c, copy in enumerate(paths):
        left = {i: len(lists[c, 'start', i]) for i in sorted(good)}
        right = {j: 2*h+1-len(lists[c, 'end', j])
                 for j in sorted(set(range(k)) - set(partial.values()))}
        assert sorted(left.values()) == sorted(right.values())
        assert all(t in range(1, 2*h, 2) for t in left.values())
        columns = []
        for t in range(1, 2*h):
            column = tuple(copy[inv[x] if terminal else x][t]
                           for terminal, x in slots(k, t, left, right))
            assert sorted(column) == list(range(k))
            columns.append(column)
        payload.append((left, right, columns))
    return partial, payload


def decode(k, h, partial, payload):
    """Only public parameters and transmitted data are available here."""
    lists = {}
    known = []
    for c, (left, right, columns) in enumerate(payload):
        cells = [dict(zip(slots(k, t, left, right), col))
                 for t, col in enumerate(columns, 1)]
        for i, cut in left.items():
            lists[c, 'start', i] = (i,) + tuple(a[False, i] for a in cells[:cut-1])
        for j, cut in right.items():
            lists[c, 'end', j] = tuple(a[True, j] for a in cells[cut-1:]) + (j,)
        known.append(tuple((i,) + tuple(a[False, i] for a in cells) + (j,)
                           for i, j in sorted(partial.items())))
    # Some nonpredicted sources can be hidden too. Reapply the public cut
    # rule to their routes, restoring original source names after enumeration.
    indices = sorted(partial)
    for (c, side, x), path in read_lists(known, h).items():
        lists[c, side, x if side == 'end' else indices[x]] = path
    guesses = predict(lists, h)
    recovered = []
    for c in range(4):
        copy = []
        for i in range(k):
            if (c, 'whole', i) in lists:
                copy.append(lists[c, 'whole', i])
            else:
                j = partial[i] if i in partial else guesses[i]
                copy.append(lists[c, 'start', i] + lists[c, 'end', j])
        recovered.append(tuple(copy))
    return lists, tuple(recovered)


def check(pi, layers, h):
    paths = routes(pi, layers)
    lists = read_lists(paths, h)
    whole = {(c, 'whole', i): row for c, copy in enumerate(paths)
             for i, row in enumerate(copy)}
    assert late_edges(whole, h) == late_edges(lists, h)
    partial, payload = encode(paths, lists, h)
    assert decode(len(pi), h, partial, payload) == (lists, paths)
    return len(pi) - len(partial), lists


def run():
    # All 2 choices for pi and all 2^12 independent internal assignments.
    perms = list(permutations(range(2)))
    seen = {}
    for pi in perms:
        for cols in product(perms, repeat=12):
            layers = [cols[i:i+3] for i in range(0, 12, 3)]
            count, lists = check(pi, layers, 2)
            assert count == (pi[0] == 0)
            key = tuple(sorted(lists.items()))
            seen[key] = seen.get(key, 0) | (1 << pi[0])
    # Negative control: the lists alone cannot identify pi, and there is
    # no single odd step early in all four copies.
    assert len(seen) == 4096 and set(seen.values()) == {3}
    assert not any(all(early(c, t, 0, 2) for c in range(4)) for t in (1, 3))
    print("k=2, h=2: 8192 round trips, 4096 ambiguous lists, no common break")

    rng = Random(195343)
    sizes = set()
    for pi in permutations(range(4)):
        for _ in range(20):
            layers = [[rng.sample(range(4), 4) for _ in range(5)] for _ in range(4)]
            count, _ = check(pi, layers, 3)
            sizes.add(count)
    assert sizes == {0, 1, 2, 3}
    print("k=4, h=3: 480 seeded round trips, decoded-set sizes 0 through 3")

    gamma = Fraction(1, 3)
    theta = gamma/16
    h = ceil(log(32/gamma) / float(theta))
    assert h == 220
    assert 4*(1-theta)**h <= gamma/8
    assert gamma - 9*theta - gamma/8 - gamma/8 == 3*gamma/16
    print("Error 1/3: h=220, 440 steps per route, exact miss and score inequalities")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    run()
