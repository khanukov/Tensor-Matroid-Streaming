"""Exhaustive joint law for one small binary center in Section 7.

Use b=3, r=s=1 and h=0. Each slot has two extra binary coordinates
for its four lifts. These sizes test the sampling identities only and
do not satisfy the asymptotic size conditions or give a communication
lower bound. No third-party packages are required.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from math import prod

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def span(rows):
    result = {0}
    for row in rows:
        result |= {row ^ x for x in result}
    return result


def combine(mask, rows):
    result = 0
    for j, row in enumerate(rows):
        if mask >> j & 1:
            result ^= row
    return result


def group(n):
    return [rows for rows in product(range(2**n), repeat=n)
            if len(span(rows)) == 2**n]


def frame_law(defective):
    # Fix A0=X=Y=1. The second player has B0=1 on a full instance, 0 otherwise.
    u, v, w = 0b111, 0b011, 0b100 + int(not defective)
    law = Counter()
    # GL(1,2) is trivial. Enumerate GL(2,2) and GL(3,2).
    for g2, g0 in product(group(2), group(3)):
        frames = [u] + [combine(m, (v, w)) for m in g2]
        law[tuple(combine(row, g0) for row in frames)] += 1
    assert sum(law.values()) == 1008
    admissible = {m for m in product(range(8), repeat=3)
                  if len(span(m)) == (4 if defective else 8)
                  and m[0] and len(span(m[1:])) == 4}
    assert set(law) == admissible and len(set(law.values())) == 1
    return law


def color(slot, u, lift):
    # Every address is visited once, in a chunk of the indicated color.
    # P forgets two extra bits. The fiber has 1, 2 or 3 lifts for Alice.
    return int(lift >= 1 + (slot + u) % 3)


def lift_table():
    # Entries are 48 times Pr(flag, lift | target row) in the reference.
    # The minimum mass on every side is 1/4. Flag 2 denotes no flag.
    table = {}
    for j, u in product(range(3), range(8)):
        colors = [color(j, u, w) for w in range(4)]
        masses = []
        for c in colors:
            weights = [0, 0, 0]
            weights[c] = 12 // colors.count(c)
            weights[2] = 12 - weights[c]
            assert min(weights) >= 0
            masses.append(weights)
        assert list(map(sum, zip(*masses))) == [12, 12, 24]
        for flag in range(3):
            choices = [(u * 4 + w, row[flag]) for w, row in enumerate(masses)
                       if row[flag]]
            assert flag == 2 or all(colors[x % 4] == flag for x, _ in choices)
            table[j, u, flag] = choices
    return table


def simulate(full, other, skip_fallback_correction=False):
    # Accumulate integer masses on all triples of lifted addresses.
    # The target law has denominator 1008 conditional on each flag vector.
    table = lift_table()
    result = Counter()
    fallback = 0
    for flags in product(range(3), repeat=3):
        success = flags.count(0) == 1 and flags.count(1) == 2
        law = other if success else full
        order = sorted(range(3), key=flags.__getitem__) if success else range(3)
        before = sum(result.values())
        for rows, count in law.items():
            target = [0] * 3
            for j, row in zip(order, rows):
                target[j] = row
            # The same kernel applies to all flags, even on fallback.
            options = [table[j, target[j], flags[j]] for j in range(3)]
            if not success and skip_fallback_correction:
                # Negative control. Use independent uniform lifts on fallback.
                options = [[(u * 4 + w, (3, 3, 6)[f]) for w in range(4)]
                           for u, f in zip(target, flags)]
            for (x, cx), (y, cy), (z, cz) in product(*options):
                result[x, y, z] += count * cx * cy * cz
        mass = sum(result.values()) - before
        assert mass == 1008 * prod((12, 12, 24)[f] for f in flags)
        if not success:
            fallback += mass
    total = sum(result.values())
    assert total == 1008 * 48**3
    return result, Fraction(fallback, total)


def distance(law, targets):
    # The reference has uniform target and independent uniform lifts.
    total = sum(law.values())
    n = len(targets) * 4**3
    discrepancy = 0
    for triple in product(range(32), repeat=3):
        projected = tuple(x // 4 for x in triple)
        reference = total if projected in targets else 0
        discrepancy += abs(n * law[triple] - reference)
    return Fraction(discrepancy, 2 * n * total)


def main():
    full = frame_law(False)
    defective = frame_law(True)
    shell = {m for m in product(range(8), repeat=3) if len(span(m)) == 4}
    assert (len(full), len(defective), len(shell)) == (168, 126, 294)
    law, fallback = simulate(full, full)
    assert distance(law, full) == 0
    singular_law, same = simulate(full, defective)
    assert fallback == same == Fraction(61, 64)
    tv = distance(singular_law, shell)
    kernel_cost = 1 - Fraction(len(defective), len(shell))
    assert fallback <= tv <= fallback + (1 - fallback) * kernel_cost
    control_law, same = simulate(full, full, skip_fallback_correction=True)
    control_tv = distance(control_law, full)
    assert same == fallback and control_tv > 0
    assert (tv, control_tv) == (Fraction(13481, 14112), Fraction(5149, 172032))
    print("Binary frames: 1008 draws per case, 168 full and 126 eligible singular targets")
    print("Joint law: 27 flag vectors, 32768 lifted triples, full TV=0,"
          f" fallback={fallback}, singular TV={tv}, conditional kernel TV={kernel_cost}")
    print(f"Negative control: uniform lifts on fallback give full TV={control_tv}")


if __name__ == "__main__":
    main()
