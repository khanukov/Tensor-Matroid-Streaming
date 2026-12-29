# Connectivity Determines Streaming Space for Tensor Products of Linear Matroids

**[Dmitry Khanukov](https://orcid.org/0000-0002-2693-4835)** · Manuscript of 28 December 2026 · 17 pages

[Read the paper](paper/Connectivity-All-Fields.pdf) · [LaTeX source](paper/main.tex) · [arXiv source archive](paper/Connectivity-arXiv.zip) · [Cite](paper/cite-this-work.bib) · [Reproduce the checks](checks/COVERAGE.md)

A stream contains one bit for each vector in a known tensor product. A one selects the vector. How much memory is needed to decide whether the selected vectors form a basis?

For a fixed represented matroid whose largest connected component has rank $h\ge 2$, the optimal one-pass space on its $t$-th tensor power is

$$
\Theta(t h^t) \quad \text{bits}.
$$

This holds over **any field**. For example, a five-element circuit and a direct sum of two three-element circuits both have rank four. The optimal costs for their tensor powers are respectively $\Theta(t4^t)$ and $\Theta(t2^t)$.

## Results and assumptions

Let $H$ be the product of the largest component ranks of the factors. All component ranks have a common constant bound. The test has worst-case error below one half by a fixed constant.

| Result | Claim | Where to read |
|---|---|---|
| One pass | $S+1=\Omega(H\log(2H))$ even for a rank gap of one at fixed size. A deterministic order matches this when each component has a bounded number of directions. | Theorem 1, sections 2–5 |
| Repeated reads | $p(S+1)=\Omega(H/(16^q q^{b_R}))$ over any field. The paper proves a stronger bound in fixed positive characteristic in the range of Theorem 2. | Sections 6–7 and Appendix A |
| Tensor powers | The exponential space growth rate remains $h$ for sublinear read multiplicity and subexponentially many repetitions. | Corollary 5 |
| Applications | Ordered decision diagrams, zero-suppressed diagrams and top cycles in complete colorful complexes. | Section 8 and Appendix B |

The lower bounds cover every distribution of orders independent of the input. The upper bound chooses the order. A word with at most $q$ visits per address is repeated $p$ times. The model allows unrestricted computation and does not cover adaptive addressing.

The proof of Theorem 1 ends on page 8 and can be read independently of the communication estimates. Appendix C gives explicit sufficient parameters for powers of the three-element binary circuit.

## Reproduce

From the repository root, run the following with Python 3.10 or newer. The finite checks use only the standard library.

~~~sh
python3 -B checks/verify.py
python3 -B scripts/check_artifacts.py
~~~

The first command runs nine finite test suites and compares the output with the tracked logs. The second checks file integrity, the source archive, metadata and bibliography. [Coverage and limitations](checks/COVERAGE.md) identifies which steps are tested. The proofs of the general results are in the paper. There is no claim of full formal verification.

With pdfLaTeX, Latin Modern, the AMS packages, microtype, hyperref and Poppler installed, run the following to rebuild both the named and the anonymous PDFs from the archived source.

~~~sh
make paper
~~~

The outputs are in the ignored build directory. For the complete run use `make verify`. See [BUILD.md](BUILD.md) for dependencies and reproduction details.

## Citation and attribution

Please cite the [manuscript](paper/cite-this-work.bib) for the results. [CITATION.cff](CITATION.cff) also records the software and the preferred paper citation. The paper describes AI assistance in its methodology statement on page 13.

The author's earlier work on [Reed–Muller and Grassmann codes](https://doi.org/10.5281/zenodo.25730014) and its [software archive](https://doi.org/10.5281/zenodo.25722651) are separate records. Their identifiers belong to those earlier works.

The repository includes the author's [MIT license](LICENSE).
