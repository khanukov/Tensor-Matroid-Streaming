## Tensor Matroid Streaming v1.0.0

First reproducibility package for **Connectivity Determines Streaming Space for Tensor Products of Linear Matroids** by Dmitry Khanukov.

For the tensor powers of a fixed represented matroid with largest component rank h ≥ 2, the paper establishes optimal one-pass space Θ(t h^t) over any field. The lower bound allows arbitrary input-independent distributions of orders.

### Included

- The 17-page paper and its self-contained LaTeX source archive.
- Nine Python test suites, reference outputs and a map of test coverage.
- Build instructions, a citation entry and SHA-256 checksums.

For a direct reading of the one-pass proof see pages 2–8. The repeated-access results and their assumptions are in Theorem 2. Appendix C works through one explicit binary example.

To reproduce from the source archive run `python3 -B checks/verify.py` and `python3 -B scripts/check_artifacts.py` at its root. The finite tests complement the mathematical proofs.

The author describes AI assistance in the paper. This release contains a research manuscript and supporting software. It makes no claim of external peer review or complete formal verification.
