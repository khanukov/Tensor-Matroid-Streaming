## Tensor Matroid Streaming v1.0.0

**One-Pass Space and Decision Diagrams for Tensor Products of Vector Configurations** by Dmitry Khanukov.

For a fixed represented matroid of rank d and largest connected component rank h ≥ 2, a basis test on the t-th tensor power has two different optimal one-pass costs.

- An input-independent order chosen by the algorithm needs Θ(t h^t) bits or qubits.
- A uniform shuffle needs Θ(t d^t) bits or qubits. This also holds for a uniform shuffle of the selected labels alone when each is inserted once and the shuffle is unknown in advance.

Both results hold over any field with classical access to the stream, even for a fixed size and rank gap one. The same bounds apply to independence and spanning.

### Reading guide

- Sections 2–5.4 prove Theorem 1 for classical and quantum memory. Section 5.5 proves Theorem 9 for uniform order with a single random cut.
- Sections 6–7 and Appendix A cover classical repeated reads and the communication estimate for unequal row counts.
- Section 8 determines the minimum log-size of OBDDs and ZDDs for fixed powers and bounds pathwidth and branch-width. Appendix D treats fixed orders with growing ranks.

The manuscript cites the [spanning-partition paper](https://doi.org/10.5281/zenodo.25730014) for the squared-gap bound. The [graph paper](https://doi.org/10.5281/zenodo.25763170) contains the two-growing-circuit result.

### Files and checks

The four assets are the 28-page PDF, a single-file LaTeX archive, a BibTeX entry and SHA-256 checksums for the three files. Run **make verify** in the repository to rebuild the named and anonymous copies and run fourteen finite suites. These include exact prefix and erasure laws, small quantum registers and tensor cuts. The manuscript describes AI assistance. Finite tests do not certify the general proofs or constitute external peer review.
