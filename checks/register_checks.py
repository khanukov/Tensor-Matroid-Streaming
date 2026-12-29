"""Small real qubit examples for the auxiliary prefix encoding.

Exact matrix calculations over rational numbers. Entropy comparisons
use floats with slack. Nothing here certifies the Holevo bound.
"""
from fractions import Fraction as F
from itertools import product
from math import sqrt, log2

if not __debug__:
    raise SystemExit("Assertions required")


def transpose(a):
    return tuple(zip(*a))


def multiply(a, b):
    return tuple(tuple(sum(x*y for x, y in zip(r, c)) for c in transpose(b))
                 for r in a)


def mix(a, b, p):
    return tuple(tuple((1-p)*x+p*y for x, y in zip(u, v)) for u, v in zip(a, b))


def tensor(a, b):
    return tuple(tuple(x*y for x in r for y in s) for r in a for s in b)


def marginal(t, keep):
    ix = lambda i, k: (2*i+k if keep == 0 else 2*k+i)
    return tuple(tuple(sum(t[ix(i,k)][ix(j,k)] for k in range(2))
                       for j in range(2)) for i in range(2))


def entropy(p):
    return -sum(float(x)*log2(float(x)) for x in (p, 1-p) if x > 0)


def von_neumann(a):
    assert a[0][0] + a[1][1] == 1 and transpose(a) == a
    det = a[0][0]*a[1][1]-a[0][1]*a[1][0]
    assert 0 <= det <= F(1, 4)
    return entropy((1-sqrt(1-4*float(det)))/2)


def update(state, bit):
    # A rotation controlled by the classical symbol followed by dephasing.
    x, y = (F(3, 5), F(4, 5)) if bit else (F(5, 13), F(12, 13))
    u = ((x, -y), (y, x))
    a = multiply(multiply(u, state), transpose(u))
    return mix(a, ((a[0][0], 0), (0, a[1][1])), F(1, 3))


def run(state, word):
    for bit in word:
        state = update(state, bit)
    return state


def test():
    start = ((1, 0), (0, 0))
    suffixes = list(product(range(2), repeat=3))
    states = [run(start, x) for x in suffixes]
    cases = 0
    for mask in product(range(2), repeat=4):
        first, second = run(start, mask[:1]), run(start, mask[:3])
        w = tensor(first, second)
        for index, cut in enumerate((1, 3)):
            state = marginal(w, index)
            assert state == run(start, mask[:cut])
            for suffix in suffixes:
                assert run(state, suffix) == run(start, mask[:cut]+suffix)
                cases += 1
    print(f"Registers: {cases} exact marginal and suffix comparisons")
    cases = 0
    for a, b, p in product(states, states, (F(1, 5), F(1, 2), F(4, 5))):
        average = mix(a, b, p)
        chi = von_neumann(average)-(1-p)*von_neumann(a)-p*von_neumann(b)
        assert -1e-12 <= chi <= 1+1e-12
        for suffix in suffixes:
            u, v = run(a, suffix)[0][0], run(b, suffix)[0][0]
            info = entropy((1-p)*u+p*v)-(1-p)*entropy(u)-p*entropy(v)
            assert -1e-12 <= info <= chi+1e-12
            cases += 1
    print(f"Measurements: {cases} numerical information comparisons, tolerance 1e-12")


if __name__ == "__main__":
    test()
