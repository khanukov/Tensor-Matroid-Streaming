# Finite checks

Use Python 3.10+ without -O and run python3 -B checks/verify.py from the package root. The first four suites were developed for the present proof. The last five exercise identities and edge cases retained from the earlier draft. The older tensor and mixing tests use different sample packings and availability choices from the new averaging proof.

| Test | Scope |
|---|---|
| packing_checks.py | 123 small shapes, 7,828 words, 21,020 competing-parent pairs. Multi-field checks of the common XOR translation. 72 full ambient tensor calculations of dimension 768 over four prime fields. |
| universal_checks.py | 1,248 instances each over the rationals and four prime fields. The erasure posterior calculation on 138,676 word and subset pairs. Exact asymmetric observation channels including degenerate cases. |
| schedule_checks.py | All three-cube Boolean functions at three restriction sizes. Residual flag distributions on 112 small fibers. Exact inequalities and a separate floating-point check of the rounded constants in Appendix C. |
| rectangle_checks.py | 66,890 block matrices, rectangular left relations and fiber counts. Orthogonality for 97 frequencies. Exact interpolation moments, including sizes outside the theorem as sanity checks. |
| tensor_check.py | Prime-field tensor embeddings with interacting higher terms and nontrivial column scales. |
| field_check.py | 7,776 promised examples over the four-element field. Multiple singular blocks can have nonadditive defects outside the promise. |
| boundary_check.py | Two-color extensions, parallel pairs, circuits, finite squared gaps and a negative control for uncompensated padding. |
| mixing_check.py | Local exchange kernels, product norm comparisons for specific finite layouts, and thinning identities with empty or overlapping visits. |
| cycles_check.py | Direct boundary ranks and complement constraints on 15,360 masks over three prime fields, including seeded samples. |

These calculations do not certify hypercontractivity for unbounded products, the information lower bounds, the complete communication protocol, or the asymptotic statements. The models and scripts are not a proof assistant. There is no claim of complete Lean verification.
