# What the checks cover

Run `python3 -B checks/verify.py` from the repository root with Python 3.10 or later. Each program is compared with a tracked text log. The first six use the constructions in this manuscript. The next three exercise applications and supporting identities. The last two are historical regression tests.

## Current constructions

| Program | Paper | Scope |
|---|---|---|
| [packing_checks.py](packing_checks.py) | §§3 and 5 | 123 shapes, 7,828 words, 21,020 competing-parent pairs. Common XOR translation in several characteristics. 72 full tensor calculations of dimension 768 over four prime fields. |
| [order_checks.py](order_checks.py) | §§4 and 5.4 | 186 connected binary configurations with a specified basis, 10,370 cuts up to complementation, 8,192 rank queries and 15,360 distinguishable pairs of prefixes. |
| [universal_checks.py](universal_checks.py) | §5 | 1,248 instances each over the rationals and four prime fields. Erasure posteriors on 138,676 word and subset pairs. Exact asymmetric observation channels including degenerate cases. |
| [schedule_checks.py](schedule_checks.py) | §§5 and 7, Appendix C | All Boolean functions on the three-cube at three restriction sizes. Residual flag distributions on 112 fibers, exact inequalities and a separate floating-point check of rounded constants. |
| [rectangle_checks.py](rectangle_checks.py) | §7 and Appendix A | 66,890 block matrices, left relations, fiber counts and orthogonality for 97 frequencies. Exact interpolation moments, including small sizes outside the theorem. |
| [joint_checks.py](joint_checks.py) | §§7.3–7.4 | Joint law for a small binary center with a fixed projection. Exact enumeration of random frame transformations, 27 flag vectors and 32,768 triples of lifted addresses, including fallback. |

The [joint test output](joint_checks.log) gives total variation zero for the full-rank law. A negative control replaces the compensating lift by a uniform draw on fallback. The distance then becomes 5149/172032. The small test has fallback probability 61/64. It checks the sampling identities, including the separate comparison for a deficient target, outside the asymptotic parameter range. It gives no estimate of the large-instance error.

## Supporting checks

| Program | Scope |
|---|---|
| [cycles_check.py](cycles_check.py) | Boundary ranks and complement constraints on 15,360 masks over three prime fields, including seeded samples. |
| [field_check.py](field_check.py) | 7,776 promised examples over the four-element field. Multiple singular blocks can have nonadditive defects outside the promise. |
| [boundary_check.py](boundary_check.py) | Two-color extensions, parallel pairs, circuits, finite squared gaps and a negative control for uncompensated padding. |

## Earlier constructions

[legacy/tensor_check.py](legacy/tensor_check.py) uses an earlier packing with interacting higher terms. [legacy/mixing_check.py](legacy/mixing_check.py) uses earlier availability choices and checks product norms and thinning on finite layouts. Neither is evidence for the new averaging argument.

## Limits

No finite run proves the product estimate for unbounded dimension, the information lower bounds, the full communication protocol or the asymptotic results. These arguments are in the manuscript. There is no proof-assistant verification.
