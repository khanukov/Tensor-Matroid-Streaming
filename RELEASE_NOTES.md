## Tensor Matroid Streaming v1.0.0

**One-Pass Space and Decision Diagrams for Tensor Products of Vector Configurations** by Dmitry Khanukov.

For a fixed represented matroid whose largest component has rank h ≥ 2, one pass over a membership mask of the t-th tensor power requires Θ(t h^t) bits. The lower bound covers every input-independent distribution of orders. The minimum log-size of an OBDD or ZDD for bases, independent sets or spanning sets has the same order.

### Reading guide

- Sections 2–5 give the one-pass argument over any field. The rank-two example uses symmetric weights and independent row complementation.
- Sections 6–7 treat repeated reads. For component ranks at most two, the polynomial factor in read multiplicity can use exponent 7.4. A finite-field algorithm with 2D passes provides a comparison at high pass counts.
- Section 8 gives the decision-diagram and width consequences. Appendix D treats deterministic orders with growing ranks.

### Files and checks

The four standalone assets are the 28-page PDF, its single-file LaTeX archive, a BibTeX entry and SHA-256 checksums for the three files. The repository contains the manuscript, scripts and reference logs. Run **make verify** from the repository root to rebuild named and anonymous copies and run thirteen finite suites, including two historical regression suites.

The manuscript describes AI assistance. The tests cover finite examples and arithmetic checks. They do not certify the general proofs or constitute external peer review.

The companion paper [One Cycle or Two in a Random-Order Edge Stream](https://github.com/khanukov/One-Cycle-or-Two) and its two graph test suites are now maintained and released separately.
