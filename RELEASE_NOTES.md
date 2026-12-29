## Tensor Matroid Streaming v1.0.0

First reproducibility package for **Connectivity Determines Streaming Space for Tensor Products of Linear Matroids** by Dmitry Khanukov.

For a fixed represented matroid whose largest component has rank h ≥ 2, the paper establishes optimal one-pass space Θ(t h^t) over any field. The lower bound permits any input-independent distribution of orders. The minimum log-size of an OBDD or ZDD for the bases, independent sets or spanning sets has the same order of growth.

### Guide to the paper

- Pages 2–9 give the randomized one-pass proof and an explicit sufficient exponent for the dependence on local rank.
- Section 5.4 gives a direct deterministic proof by counting distinguishable prefixes.
- Section 7 separates flag selection, matrix randomization, conditional lifting and simulation. Appendix A supplies the communication bounds.

### Files and checks

The four release assets are the 21-page PDF, a single-file LaTeX archive for arXiv, a BibTeX citation and SHA-256 checksums. The full repository archive also includes the test scripts, reference logs and build instructions.

From the full repository run `make verify` to check the package, run eleven finite suites and rebuild the named and anonymous manuscripts. Two historical suites are identified separately. The joint sampling test includes a negative control for the fallback distribution.

The paper describes AI assistance. These checks do not establish formal verification or external peer review.
