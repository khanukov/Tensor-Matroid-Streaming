# What the checks cover

Run `python3 -B checks/verify.py` from the repository root with Python 3.10 or later. Each program is compared with a tracked text log. Twelve suites check the constructions and three check applications or supporting identities.

The [proof audit](PROOF_AUDIT.md) traces the arguments separately. The [numerical examples](PARAMETERS.md) give sufficient parameters for the two triangle calculations.

## Current constructions

| Program | Paper | Scope |
|---|---|---|
| [packing_checks.py](packing_checks.py) | §3 and Appendix C | 123 shapes, 7,828 words, 21,020 competing-parent pairs. Common XOR translation with a single anchor in several characteristics. 72 full tensor calculations of dimension 768 over four prime fields. |
| [order_checks.py](order_checks.py) | §4 and Appendix C | 186 connected binary configurations with a specified basis, 10,370 cuts up to complementation (including a conductance check), 8,192 translated rank queries and 15,360 distinguishable pairs of prefixes. The final construction in Appendix C is checked directly on 1,536 more queries, with no anchor and a fixed last bit. |
| [universal_checks.py](universal_checks.py) | §5 | 980 matrix instances with symmetric weights and two anchors, each over the rationals and four prime fields. Erasure posteriors on 50,016 word and subset pairs. Exact asymmetric observation channels including degenerate cases. |
| [schedule_checks.py](schedule_checks.py) | §§5 and 7, numerical examples | 2,063 tests of complemented restrictions on three and four coordinates, including all Boolean functions on the three-cube. Also retains the earlier uniform-restriction test. Residual flag distributions on 112 fibers, exact inequalities and a separate floating-point check of rounded constants. |
| [rectangle_checks.py](rectangle_checks.py) | §7 and Appendix A | 66,890 block matrices, left relations, fiber counts and orthogonality for 97 frequencies. Exact interpolation moments, including small sizes outside the theorem. |
| [joint_checks.py](joint_checks.py) | §§7.3–7.4 | Joint law for a small binary center with a fixed projection. Exact enumeration of random frame transformations, 27 flag vectors and 32,768 triples of lifted addresses, including fallback. |
| [width_checks.py](width_checks.py) | §8.1 and Appendix C | All 37,376 cuts across three small binary products, all paired-basis choices for the indicated coupling, exact minimum widths by subset dynamic programming, 65,536 four-cube colorings and 256 projection families. |
| [krylov_checks.py](krylov_checks.py) | §7, many-pass upper bound | All 33,032 binary matrix and vector triples in dimensions 1 through 3. Shifted Hankel invertibility and the exact count of accepting pairs of vectors at each matrix. |
| [cuts_checks.py](cuts_checks.py) | §§4 and 8 | Direct enumeration of both joint laws on a mixed rank-two and rank-three example. All 32,768 sets satisfy the averaged domination and the weaker exponent 1/64. On two triangles all 512 cuts are evaluated for three predicates, with dynamic programming over orders and trees. |
| [decomposition_checks.py](decomposition_checks.py) | §8.2, Proposition 13 and Corollary 14 | Over $\mathbb F_3$, ranks from 4-minors and all 420 balanced sides of the triangle square. Enumerates 135,135 reduced labelled trees, checking both orientations, and 362,880 linear orders. Each family gives 6 and 14 respectively. |
| [shuffle_checks.py](shuffle_checks.py) | Theorem 9, §5.5 | All 40,320 permutations of eight labels and their prefix sets, with 16 possible erasure sets and six induced insertion orders. Exact posterior comparisons and rank-weighted counts on 61,090 labelled summands. |
| [register_checks.py](register_checks.py) | Lemma 8, §5.4 | 256 exact comparisons of reduced states and suffix outputs for qubit channels with dephasing. 1,536 numerical checks of accessible information against the Holevo quantity for binary ensembles. A further 54 conditional entropy chains check charging a different boundary per bit with public side information. |

The [joint test output](joint_checks.log) gives total variation zero for the full-rank law. A negative control replaces the compensating lift by a uniform draw on fallback. The distance then becomes 5149/172032. The small test has fallback probability 61/64. It checks the sampling identities, including the separate comparison for a deficient target, outside the asymptotic parameter range. It gives no estimate of the large-instance error.

## Supporting checks

| Program | Scope |
|---|---|
| [cycles_check.py](cycles_check.py) | Boundary ranks and complement constraints on 15,360 masks over three prime fields, including seeded samples. |
| [field_check.py](field_check.py) | 7,776 promised examples over the four-element field. Multiple singular blocks can have nonadditive defects outside the promise. |
| [boundary_check.py](boundary_check.py) | Spanning complements of the selected basis, split versus consecutive parallel pairs and the growing-circuit example. |

## Limits

The path counts use residual functions at all levels of an order. Tree counts include both orientations of every edge. Neither enumerator tests the large-factor threshold of Proposition 13. They are distinct from the dimension-based matroid widths. The qubit check uses real rotations and a particular measurement. It gives no proof of a quantum information inequality.

No finite run proves the product estimate for unbounded dimension, the information lower bounds, the full communication protocol or the asymptotic results. These arguments are in the manuscript. Matching a tracked log is a regression check. It is not an independent derivation. There is no proof-assistant verification.
