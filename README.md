# Tensor Matroid Streaming

Research manuscripts by **Dmitry Khanukov**. Each has its own proof, source archive and citation.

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

## One Cycle or Two in a Random-Order Edge Stream

[Companion note · 7 pages](graph/One-Cycle-or-Two.pdf) · [LaTeX](graph/main.tex) · [Source ZIP](graph/One-Cycle-or-Two-arXiv.zip) · [BibTeX](graph/cite-this-work.bib) · [Submission metadata](graph/arXiv-metadata.txt)

For a simple bipartite graph with $s$ vertices per side and even $s$, distinguishing one cycle of length $2s$ from two cycles of length $s$ takes **$\Theta_\varepsilon(s\log s)$ bits** in one uniformly random stream of the present edges. A second promise distinguishes a Hamilton path from a path and a disjoint cycle. The note proves a membership-mask bound first and gives the reduction to uniformly random edge insertions. It also treats two growing circuit factors.

Each of four routes can break at a different early edge. The proof explicitly charges the information in the break positions. At error $1/3$ it uses 440 edges per route. The finite lower bound still needs a very large graph.

## Reproduce and cite

Run **make verify** with the dependencies in [BUILD.md](BUILD.md). The targets check [SHA-256 digests](SHA256SUMS), compare fifteen finite suites with reference logs and build named and anonymous copies of both manuscripts. [Coverage and limitations](checks/COVERAGE.md) distinguishes current checks from historical examples. Both papers disclose AI assistance. No proof-assistant verification or independent peer review is claimed.

Use the BibTeX link for the result you cite. [CITATION.cff](CITATION.cff) gives the main citation. The [prior preprint on Reed–Muller and Grassmann codes](https://doi.org/10.5281/zenodo.25730014) and [its software](https://doi.org/10.5281/zenodo.25722651) have separate identifiers.

[Release notes](RELEASE_NOTES.md) · [MIT license](LICENSE)
