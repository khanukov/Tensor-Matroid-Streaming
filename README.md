# Tensor Matroid Streaming

**Dmitry Khanukov** · 29 December 2026 · [Release v1.0.0](https://github.com/khanukov/Tensor-Matroid-Streaming/releases/tag/v1.0.0)

[Zenodo preprint](https://zenodo.org/records/25769773) · **[Preprint DOI 10.5281/zenodo.25769773](https://doi.org/10.5281/zenodo.25769773)** · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

[Zenodo software archive](https://zenodo.org/records/25767683) · **[Software DOI 10.5281/zenodo.25767683](https://doi.org/10.5281/zenodo.25767683)** · [MIT](LICENSE)

## One-Pass Space and Decision Diagrams for Tensor Products of Vector Configurations

[Paper · 20 pages](https://github.com/khanukov/Tensor-Matroid-Streaming/releases/download/v1.0.0/Connectivity-All-Fields.pdf) · [LaTeX](paper/main.tex) · [Source ZIP](paper/Connectivity-arXiv.zip) · [BibTeX](paper/cite-this-work.bib) · [Submission metadata](metadata/arXiv-metadata.txt)

A known vector configuration has rank $d$ and largest connected component rank $h\ge 2$. One bit at each label of its $t$-fold tensor power selects a subset. How much memory does it take to decide whether the subset is a basis?

| One classical pass or one pass with quantum memory | Optimal space |
|---|---|
| Algorithm chooses an input-independent mask order | $\Theta(t h^t)$ bits or qubits |
| Uniformly shuffled mask, including absences | $\Theta(t d^t)$ bits or qubits |
| Uniformly shuffled selected labels, each once, without advance shuffle information | $\Theta(t d^t)$ bits or qubits |

For the direct sum of two triangles, the first cost is $\Theta(t2^t)$ and the second is $\Theta(t4^t)$. Grouping direct summands lets an algorithm reuse its memory. A uniform shuffle forces it to retain information from many summands at once. The gap is exponential when $d>h$.

The bounds apply to bases, independent sets and spanning sets over any field, even at size $d^t$ with rank $d^t$ or $d^t-1$. Error is bounded below one half on every promised input. The representation is public and computation is unrestricted. In the quantum model the stream and order are classical, and retained classical information counts toward the memory bound.

## Decomposition-width

Consider a cut of the label set. Two partial selections on one side are equivalent when every common completion on the opposite side gives the same answer. Decomposition-width minimizes the maximum number of such classes over all edges and both sides of a tree of maximum degree three.

For bases, independent sets and spanning sets, **Corollary 14** gives $\log_2\operatorname{dw}(\mathcal F)=\Theta(H\log H)$ for bounded component ranks and bounded numbers of directions per component as $H$ grows. Here $H$ is the product of the largest component ranks. On powers of a fixed factor with $h\ge 2$, this is $\Theta(t h^t)$. The lower bound from Proposition 13 uses no direction cap.

On the tensor square of a triangle over $\mathbb F_3$, the [exhaustive check](checks/decomposition_checks.log) finds decomposition-width 6 and minimum peak prefix count 14 for each family. These counts measure distinct continuations. Pathwidth and branch-width measure the dimension of a shared span.

## Results and proofs

| Where to read | Scope |
|---|---|
| Theorem 1, §§2–5.4 | For bounded component ranks and growing $H$, every input-independent distribution of mask orders costs $\Omega(H\log H)$. A deterministic order matches it for bounded direction counts per component. The proof encodes a binary row in one selected address. |
| Theorem 9, §5.5 | A common random cut yields the uniform-order bound. The argument also covers uniformly shuffled insertions. |
| Theorem 2, §§6–7 and Appendix A | For fixed numbers of classical passes and reads per address, the lower bound is $\Omega(H)$ over any field and $\Omega(H\log H)$ in fixed positive characteristic. Over a finite field of order $Q$, $2D$ passes suffice with $O_\varepsilon(D\log Q)$ bits for fixed positive error and product dimension $D$. |
| Corollaries 10–11 and Theorem 12, §8 | For powers of a fixed factor, the minimum log-size of OBDDs and ZDDs for the three families is $\Theta(t h^t)$. Pathwidth and branch-width are $\Theta(h^t)$. For products of circuits of largest rank $R$ both widths are $\Theta(H/R)$. |
| Proposition 13, Corollary 14, §8.2 and Appendix C | Balanced cuts, decomposition-width and polynomial dependence on growing ranks for deterministic orders. The unit-defect estimate for sufficiently many factors also holds with randomized or quantum memory if every tape uses the same order. |

See the [proof audit](checks/PROOF_AUDIT.md) for assumptions and delicate steps. Two [numerical examples](checks/PARAMETERS.md) give sufficient parameter choices for the binary triangle. Open questions include repeated reads in characteristic zero, the optimal dependence on read multiplicity and adaptive orders. The quantum arguments cover one pass.

## Relation to the other papers

- [Streaming Space for Spanning Partitions of Reed–Muller and Grassmann Codes](https://doi.org/10.5281/zenodo.25730014) supplies the squared-gap inequality and earlier row-sampling and information arguments. Section 7 and Appendix A give the changes for random quotients and unequal row counts. The [earlier software archive](https://doi.org/10.5281/zenodo.25722651) contains the historical scheduling argument.
- [Tight Space Bounds for Graph Connectivity in Random-Order Streams](https://doi.org/10.5281/zenodo.25763170) treats two growing circuits in Corollary 11. Its graph proofs and tests are in [One-Cycle-or-Two](https://github.com/khanukov/One-Cycle-or-Two).

## Reproduce and cite

Run **make verify** with the dependencies in [BUILD.md](BUILD.md). The targets verify [SHA-256 digests](SHA256SUMS), compare fifteen finite suites with reference logs and build named and anonymous copies of the manuscript. See [coverage and limitations](checks/COVERAGE.md). The paper discloses AI assistance. The checks do not constitute proof-assistant verification or independent peer review.

Cite the [preprint](https://doi.org/10.5281/zenodo.25769773) for the results. Cite the [software archive](https://doi.org/10.5281/zenodo.25767683) for the source, finite tests and reference outputs. The preprint and software have separate citation entries.

[Both BibTeX entries](paper/cite-this-work.bib) · [Citation File Format](CITATION.cff) · [Preprint metadata](metadata/Zenodo-preprint.txt) · [All preprint versions](https://doi.org/10.5281/zenodo.25769772) · [Zenodo JSON](metadata/Zenodo-preprint.json)

[Release notes](RELEASE_NOTES.md) · [MIT license](LICENSE)
