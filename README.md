# Tensor Matroid Streaming

**Dmitry Khanukov** · Manuscript, 28 December 2026

## One-Pass Space and Decision Diagrams for Tensor Products of Vector Configurations

[Paper · 28 pages](paper/Connectivity-All-Fields.pdf) · [LaTeX](paper/main.tex) · [Source ZIP](paper/Connectivity-arXiv.zip) · [BibTeX](paper/cite-this-work.bib) · [Submission metadata](metadata/arXiv-metadata.txt)

Fix a vector configuration over any field. A bit at each label of its $t$-fold tensor power selects a subset. How much memory does a one-pass algorithm need to recognize a basis? If the largest connected component has rank $h\ge 2$, the optimal answer is **$\Theta(t h^t)$ bits**. For example, taking a direct sum of two triangles before forming powers doubles the local rank but leaves the exponential base at two.

The entire representation is given for free. The input is the membership mask, including absences. A random tape fixes the order independently of the mask. This gives a distribution over nonuniform oblivious read-once branching programs. The lower bound holds for every such distribution, even at prescribed size and rank gap one. The upper bound uses a chosen deterministic order.

| Where to read | Result and hypotheses |
|---|---|
| Theorem 1 and §§2–5 | With bounded component ranks, $H$ the product of the largest component ranks and $H$ growing, one pass needs $\Omega(H\log H)$ bits. A bounded number of directions per component suffices for a matching upper bound. |
| §8 | For a fixed factor, the minimum log-size of OBDDs and ZDDs for bases, independent sets and spanning sets is $\Theta(t h^t)$. Both matroid widths have order $h^t$. |
| Theorem 2 and §§6–7 | For fixed numbers of reads and passes the lower bound is $\Omega(H)$ over any field and $\Omega(H\log H)$ in fixed positive characteristic. Over a finite field of order $Q$, $2D$ passes suffice with $O_\varepsilon(D\log Q)$ bits for fixed positive error and dimension $D$. |
| §8 and Appendix D | For products of circuits with largest rank $R$, pathwidth and branch-width have order $H/R$. Appendix D gives a separate deterministic lower bound when ranks grow. |

**Proof guide.** Sections 2–5 prove the one-pass result independently of the communication appendix. A single selected address encodes a binary row. The four lemmas in §5 track how much of that row remains hidden from the suffix. Symmetric weights and random row complements improve the estimates. In the rank-two one-pass example with error $1/3$, the proof gives $S\ge 2^{-79}D_0t$ for $t\ge120000$ remaining factors of product rank $D_0$. Appendix C concerns a different, repeated-read example.

The bounds are asymptotic. We do not characterize arbitrary growing component ranks or unbounded direction counts, prove that an exponential penalty in read multiplicity is necessary, or cover adaptive orders. The logarithmic gap for repeated reads in characteristic zero remains open.

## Reproduce and cite

Run **make verify** with the dependencies in [BUILD.md](BUILD.md). The targets check [SHA-256 digests](SHA256SUMS), compare thirteen finite suites with reference logs and build named and anonymous copies of the manuscript. [Coverage and limitations](checks/COVERAGE.md) distinguishes current checks from historical examples. The paper discloses AI assistance. No proof-assistant verification or independent peer review is claimed.

Use the [BibTeX entry](paper/cite-this-work.bib) for this result. [Zenodo preprint metadata](metadata/Zenodo-preprint.txt) are also available. [CITATION.cff](CITATION.cff) gives the main citation. The [prior preprint on Reed–Muller and Grassmann codes](https://doi.org/10.5281/zenodo.25730014) and [its software](https://doi.org/10.5281/zenodo.25722651) have separate identifiers.

## Related graph paper

[One Cycle or Two in a Random-Order Edge Stream](https://github.com/khanukov/One-Cycle-or-Two) now has its own repository, citation and checks. It treats degree-two graphs in random insertion order and two growing circuit factors. The [original standalone copy](https://github.com/khanukov/Tensor-Matroid-Streaming/tree/2d7f8ded07fa7f84765233ccf44bd12529758813/graph) remains in the history of this repository. Neither manuscript relies on the other for its proof.

[Release notes](RELEASE_NOTES.md) · [MIT license](LICENSE)
