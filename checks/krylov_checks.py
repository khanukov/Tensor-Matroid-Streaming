"""Exhaust the shifted Hankel test over small binary matrices."""
from itertools import product


def rank(rows):
    pivots = {}
    for row in rows:
        while row:
            key = row.bit_length()
            if key not in pivots:
                pivots[key] = row
                break
            row ^= pivots[key]
    return len(pivots)


def iterate(rows, x):
    while True:
        yield x
        x = sum(((r & x).bit_count() % 2) << i for i, r in enumerate(rows))


def test(d):
    q = range(1 << d)
    count = cyclic_full = 0
    for rows in product(q, repeat=d):
        vals = []
        for v in q:
            seq = iterate(rows, v)
            vals.append([next(seq) for _ in range(2*d)])
        cyclic = [rank(xs[:d]) == d for xs in vals]
        ok = rank(rows) == d
        cyclic_full += ok * sum(cyclic)
        wins = 0
        for u, xs in product(q, vals):
            scalar = [(u & x).bit_count() % 2 for x in xs]
            shifted = [sum(scalar[i+j+1] << j for j in range(d)) for i in range(d)]
            wins += rank(shifted) == d
        assert wins == ok * sum(cyclic)**2
        count += wins
    assert cyclic_full * 64 >= (9 << (d*d+d))
    assert count * 64**2 >= (81 << (d*d+2*d))
    print(f"d={d}: {count} accepting triples out of {1 << (d*d+2*d)}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Checks require assertions")
    for d in (1, 2, 3):
        test(d)
