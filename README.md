# Tensor Matroid Streaming

**Dmitry Khanukov** · Manuscript, 29 December 2026

## One-Pass Space and Decision Diagrams for Tensor Products of Vector Configurations

[Paper · 28 pages](paper/Connectivity-All-Fields.pdf) · [LaTeX](paper/main.tex) · [Source ZIP](paper/Connectivity-arXiv.zip) · [BibTeX](paper/cite-this-work.bib) · [Submission metadata](metadata/arXiv-metadata.txt)

A known vector configuration has rank $d$ and largest connected component rank $h\ge 2$. One bit at each label of its $t$-fold tensor power selects a subset. How much memory does it take to decide whether the subset is a basis?

| One classical pass or one pass with quantum memory | Optimal space |
|---|---|
| Algorithm chooses an input-independent mask order | $\Theta(t h^t)$ bits or qubits |
| Uniformly shuffled mask, including absences | $\Theta(t d^t)$ bits or qubits |
| Uniformly shuffled selected labels, each once, without advance shuffle information | $\Theta(t d^t)$ bits or qubits |

For the direct sum of two triangles, the first cost is $\Theta(t2^t)$ and the second is $\Theta(t4^t)$. Grouping direct summands lets an algorithm reuse its memory. A uniform shuffle forces it to retain information from many summands at once. The gap is exponential when $d>h$.

The bounds apply to bases, independent sets and spanning sets over any field, even at size $d^t$ with rank $d^t$ or $d^t-1$. Error is bounded below one half on every promised input. The representation is public and computation is unrestricted. In the quantum model the stream and order are classical, and retained classical information counts toward the memory bound.

## Results and proofs

| Where to read | Scope |
|---|---|
| Theorem 1, §§2–5.4 | For bounded component ranks and growing $H$, the product of the largest component ranks, every input-independent distribution of mask orders costs $\Omega(H\log H)$. A deterministic order matches it for bounded direction counts per component. The proof encodes a binary row in one selected address. |
| Theorem 9, §5.5 | A common random cut yields the uniform-order bound. The argument also covers uniformly shuffled insertions. |
| Theorem 2, §§6–7 and Appendix A | For fixed numbers of classical passes and reads per address, the lower bound is $\Omega(H)$ over any field and $\Omega(H\log H)$ in fixed positive characteristic. Over a finite field of order $Q$, $2D$ passes suffice with $O_\varepsilon(D\log Q)$ bits for fixed positive error and product dimension $D$. |
| Corollaries 10–11 and Theorem 12, §8 | For fixed powers, the minimum log-size of OBDDs and ZDDs for the three families is $\Theta(t h^t)$. Pathwidth and branch-width are $\Theta(h^t)$. For products of circuits of largest rank $R$ both widths are $\Theta(H/R)$. |
| Proposition 13 and Appendix D | Polynomial dependence on growing ranks for deterministic orders. The unit-defect estimate for sufficiently many factors also holds with randomized or quantum memory if every tape uses the same order. |

The constants in §5.4 and Appendix C are sufficient asymptotic estimates. Open questions include repeated reads in characteristic zero, the optimal dependence on read multiplicity and adaptive orders. The quantum arguments cover one pass.

## Relation to the other papers

- [Streaming Space for Spanning Partitions of Reed–Muller and Grassmann Codes](https://doi.org/10.5281/zenodo.25730014) supplies the squared-gap inequality and earlier row-sampling and information arguments. Section 7 and Appendix A give the changes for random quotients and unequal row counts. The [earlier software archive](https://doi.org/10.5281/zenodo.25722651) contains the historical scheduling argument.
- [Tight Space Bounds for Graph Connectivity in Random-Order Streams](https://doi.org/10.5281/zenodo.25763170) treats two growing circuits in Corollary 11. Its graph proofs and tests are in [One-Cycle-or-Two](https://github.com/khanukov/One-Cycle-or-Two).

## Reproduce and cite

Run **make verify** with the dependencies in [BUILD.md](BUILD.md). The targets verify [SHA-256 digests](SHA256SUMS), compare fourteen finite suites with reference logs and build named and anonymous copies of the manuscript. See [coverage and limitations](checks/COVERAGE.md). The paper discloses AI assistance. The checks do not constitute proof-assistant verification or independent peer review.

Use the [manuscript citation](paper/cite-this-work.bib) or [CITATION.cff](CITATION.cff). The [preprint metadata](metadata/Zenodo-preprint.txt) are separate from the software metadata. The linked DOIs belong to earlier works.

[Release notes](RELEASE_NOTES.md) · [MIT license](LICENSE)
