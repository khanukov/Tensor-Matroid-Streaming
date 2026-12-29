"""Finite checks for two circuits, including a suffix with hidden path edges.

All sets below consist of graph edges F. The tensor selection is its complement.
These checks do not bound the space of an arbitrary randomized algorithm.
"""
from collections import Counter, defaultdict
from itertools import permutations, product

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def component_sizes(m, n, edges):
    adj = [set() for _ in range(m + n)]
    for i, j in edges:
        adj[i].add(m + j)
        adj[m + j].add(i)
    unseen = set(range(m + n))
    sizes = []
    while unseen:
        before = len(unseen)
        stack = [unseen.pop()]
        while stack:
            new = adj[stack.pop()] & unseen
            unseen.difference_update(new)
            stack.extend(new)
        sizes.append(before - len(unseen))
    return sorted(sizes)


def components(m, n, edges):
    return len(component_sizes(m, n, edges))


def stars(m, n, edges):
    if m > n:
        return stars(n, m, {(j, i) for i, j in edges})
    label = list(range(m))
    empty = cycle = False
    for j in range(n):
        first = None
        for i in range(m):
            if (i, j) not in edges:
                continue
            if first is None:
                first = i
            elif label[i] == label[first]:
                cycle = True
            else:
                label = [label[first] if x == label[i] else x for x in label]
        empty |= first is None
    return not empty and len(set(label)) == 1, not cycle


def tensor(m, n):
    # Each circuit consists of the standard basis and its sum over GF(2).
    left = [1 << i for i in range(m - 1)] + [(1 << (m - 1)) - 1]
    right = [1 << j for j in range(n - 1)] + [(1 << (n - 1)) - 1]
    return {(i, j): sum(x << ((m - 1) * b) for b in range(n - 1) if y >> b & 1)
            for i, x in enumerate(left) for j, y in enumerate(right)}


def rank(columns, edges):
    pivots = {}
    for edge, x in columns.items():
        if edge in edges:
            continue
        while x:
            b = x.bit_length()
            if b not in pivots:
                pivots[b] = x
                break
            x ^= pivots[b]
    return len(pivots)


def all_masks(m, n):
    columns = tensor(m, n)
    dimension = (m - 1) * (n - 1)
    for mask in range(1 << (m * n)):
        edges = {e for i, e in enumerate(columns) if mask >> i & 1}
        c = components(m, n, edges)
        r = rank(columns, edges)
        size = m * n - len(edges)
        assert r == size + 1 - c
        connected, forest = stars(m, n, edges)
        assert connected == (c == 1) == (r == size)
        assert forest == (len(edges) == m + n - c) == (r == dimension)
        assert (connected and forest) == (r == size == dimension)
    print(f"K({m},{n}) binary tensor ranks and star tests: {1 << (m*n)} masks")


def layered():
    # Layers [0,3) and [3,6) on each side. Include leaves on both sides.
    k, m, n = 3, 9, 8
    columns = tensor(m, n)
    w = 6
    fixed = {(6, w), (8, w), (6, 7)}
    query = [(i, w) for i in range(k)]
    hub = [[(6 + bit, k + j) for bit in range(2)] for j in range(k)]
    # The first matching is entirely early, so a blank list really loses
    # information. A second cut splits all matchings and some hub choices.
    cuts = [set(product(range(k), repeat=2)) | {hub[0][0], query[0]},
            {(i, j) for i, j in columns if (i + 2*j) % 5 < 2}]
    groups = defaultdict(Counter)
    queries = simulations = 0
    for a, b, c in product(permutations(range(k)), repeat=3):
        match = [tuple((i, a[i]) for i in range(k)),
                 tuple((k + b[j], j) for j in range(k)),
                 tuple((k + i, k + c[i]) for i in range(k))]
        paths = [c[b[a[i]]] for i in range(k)]
        for bits in product(range(2), repeat=k):
            base = fixed | {hub[j][bits[j]] for j in range(k)}
            default = base.union(*match)
            assert len(default) == m + n - 2 and components(m, n, default) == 2
            for i, terminal in enumerate(paths):
                graph = default | {query[i]}
                assert len(graph) == m + n - 1
                assert components(m, n, graph) == 2 - bits[terminal]
                assert rank(columns, graph) == (m-1)*(n-1) - 1 + bits[terminal]
                queries += 1
            for index, early in enumerate(cuts):
                lists = tuple(tuple(None if e in early else e for e in row) for row in match)
                suffix = (base - early) | {e for row in lists for e in row if e is not None}
                assert suffix == default - early
                for i, edge in enumerate(query):
                    if edge not in early:
                        graph = (default & early) | suffix | {edge}
                        assert graph == default | {edge}
                        simulations += 1
                # Test conditional independence for a deliberately lossy
                # state W (prefix parity), retaining all other permutations.
                signs = tuple(bits[j] for j in range(k) if early.isdisjoint(hub[j]))
                visible = tuple(bits[j] for j in range(k) if not early.isdisjoint(hub[j]))
                state = len(default & early) % 2
                for layer, perm in enumerate((a, b, c)):
                    others = (a, b, c)[:layer] + (a, b, c)[layer+1:]
                    z = index, layer, lists, others, visible, state
                    groups[z][perm, signs] += 1
    ambiguous = 0
    for counts in groups.values():
        marginal = Counter()
        for (perm, signs), count in counts.items():
            marginal[perm] += count
        ambiguous += len(marginal) > 1
        for (perm, signs), count in counts.items():
            assert count * (1 << len(signs)) == marginal[perm]
    assert ambiguous > 0
    print(f"Three matchings, k=3: {queries} queries, {simulations} late-edge simulations")
    print(f"Fair hidden signs: {len(groups)} conditional tables, {ambiguous} with multiple permutations")


def paths():
    # Four copies P0,P1,Q0,Q1. Two matchings per copy, k=3.
    # s=48 gives k=3, u=20 at h=1.
    k, s = 3, 48
    start = lambda copy, i: k * copy + i
    end = lambda copy, j: 4 * k + k * copy + j
    # Right vertices 0..11 are internal, 12..17 join terminals,
    # 18..20 join q-pairs, 21..22 join consecutive routes.
    # Extend the main path with 4 left and 5 right vertices.
    fixed = {(start(0, 0), 23)}
    for i in range(24, 28):
        fixed.update([(i, i-1), (i, i)])
    # Separate path from left 28 to right 47.
    fixed.update((i, i) for i in range(28, s))
    fixed.update((i+1, i) for i in range(28, s-1))
    closing = {(start(1, k-1), 27)}
    for i in range(k):
        fixed.update((start(copy, i), 18+i) for copy in (2, 3))
        if i+1 < k:
            fixed.update([(start(1, i), 21+i), (start(0, i+1), 21+i)])
    queries = blanks = 0
    for a, b in product(permutations(range(k)), repeat=2):
        groups = [[{(start(c, i), k*c+a[i]) for c in range(4)} for i in range(k)],
                  [{(end(c, b[i]), k*c+i) for c in range(4)} for i in range(k)]]
        matching = set.union(*groups[0], *groups[1])
        for signs in product((0, 1), repeat=k):
            terminals = set()
            for j, sign in enumerate(signs):
                for bit in range(2):
                    right = 12 + 2*j + bit
                    terminals.add((end(bit, j), right))
                    terminals.add((end(2 + (bit ^ sign), j), right))
            default = fixed | matching | terminals
            assert component_sizes(s, s, default) == [40, 56]
            # Arrange one entire bundle early and only three of another.
            early = groups[0][0] | set(sorted(groups[1][0])[:3])
            revealed = [g for row in groups for g in row if not g <= early]
            assert len(revealed) == 2*k-1
            assert set.union(*revealed) - early == matching - early
            blanks += 1
            for i in range(k-1):
                q, p = start(3, i), start(1, i)
                delta = {(q, 18+i), (p, 21+i), (28, 18+i), (p, 47), (q, 21+i)}
                assert len(delta) == 5 and len(default & delta) == 2
                for closed in (0, 1):
                    graph = default ^ delta
                    if closed:
                        graph |= closing
                    assert len(graph) == 2*s-1+closed
                    for side in (0, 1):
                        degrees = Counter(e[side] for e in graph)
                        assert sorted(degrees.values()) == [1]*(1-closed) + [2]*(s-1+closed)
                    want = [s, s] if signs[b[a[i]]] else [2*s]
                    assert component_sizes(s, s, graph) == want
                    queries += 1
    print(f"Four copies, maximum degree two: {queries} queries and {blanks} bundle checks")


if __name__ == "__main__":
    for sizes in ((3, 3), (3, 4), (4, 3)):
        all_masks(*sizes)
    layered()
    paths()
