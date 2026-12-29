# Connectivity Determines Streaming Space for Tensor Products of Linear Matroids

**[Dmitry Khanukov](https://orcid.org/0000-0002-2693-4835)** · Manuscript of 28 December 2026 · 29 pages

[Read the paper](paper/Connectivity-All-Fields.pdf) · [LaTeX source](paper/main.tex) · [arXiv source archive](paper/Connectivity-arXiv.zip) · [Cite](paper/cite-this-work.bib) · [Reproduce the checks](checks/COVERAGE.md)

A stream contains one bit for each vector in a known tensor product. A one selects the vector. How much memory is needed to decide whether the selected vectors form a basis?

For a fixed represented matroid whose largest connected component has rank $h\ge 2$, the optimal one-pass space on its $t$-th tensor power is

$$
\Theta(t h^t) \quad \text{bits}.
$$

This holds over **any field**. For example, a five-element circuit and a direct sum of two three-element circuits both have rank four. The optimal costs for their tensor powers are respectively $\Theta(t4^t)$ and $\Theta(t2^t)$.

## Results and assumptions

Let $H$ be the product of the largest component ranks of the factors. Theorems 1 and 2 assume a common constant bound on component ranks. The width theorem and the two-circuit result allow growing ranks. The test has worst-case error below one half by a fixed constant.

| Result | Claim | Where to read |
|---|---|---|
| One pass | $S+1=\Omega(H\log(2H))$ even for a rank gap of one at fixed size. A deterministic order matches this when each component has a bounded number of directions. | Theorem 1, sections 2–5 |
| Repeated reads | $p(S+1)=\Omega(H/(16^q q^{b_R}))$ over any field. The paper proves a stronger bound in fixed positive characteristic in the range of Theorem 2. | Sections 6–7 and Appendix A |
| Tensor powers | The exponential space growth rate remains $h$ for sublinear read multiplicity and subexponentially many repetitions. | Corollary 5 |
| Applications | Ordered decision diagrams, zero-suppressed diagrams and top cycles in complete colorful complexes. | Section 8 and Appendix B |

## Growing ranks

Write $R$ for the largest local component rank and $m$ for the number of factors with component rank at least two.

| Regime | Result | Proof |
|---|---|---|
| Arbitrary ranks, $R\ge 2$ | $\frac{4H}{9(2R-1)}\le\operatorname{bw}\le\operatorname{pw}\le H$. Both widths are $\Theta(H/R)$ for products of circuits of rank at least two. | Theorem 7 |
| Deterministic algorithms in a fixed order | $S+1=\Omega(H/R+Hm/R^3)$ at fixed size. The unit-defect strengthening has an additional size threshold on $m$. | Proposition 8, Appendix D |
| Two circuits, smaller size $s$ | $\Theta_\varepsilon(s\log s)$ bits in one pass, even for a rank gap of one at fixed size. | Theorem 12, Appendix E |

**A graph consequence.** On two given sides of even size $s$ each, distinguishing one cycle of length $2s$ from two disjoint cycles of length $s$ each requires $\Theta_\varepsilon(s\log s)$ bits in one pass. Corollary 13 covers both a mask of the potential edges and a uniformly random insertion stream of only the present edges. The same bound holds for a Hamilton path versus a path and a disjoint cycle. These are sequential streaming results. They do not resolve the parallel round complexity of the cycle problem.

The randomized mask lower bounds cover every distribution of orders independent of the input. The upper bound chooses the order. A word with at most $q$ visits per address is repeated $p$ times. The model allows unrestricted computation and does not cover adaptive addressing.

## Reading guide

- **Randomized one pass, pages 2–10.** A disjointness reduction gives a baseline of $\Omega(H)$. Section 5 encodes a whole row per selected address, gaining the logarithmic factor. The proof does not require Appendix A.
- **Decision diagrams, pages 10–11 and 16.** Section 5.4 counts distinguishable prefixes at one fixed cut. Corollary 6 translates the result into optimal log-size for OBDDs and ZDDs. The counting proof depends on the chosen order, which explains the additional argument needed for randomized orders.
- **Repeated reads, pages 11–16.** Section 7 separates the choice of flags from the choice of the target matrix. Sections 7.3 and 7.4 show why full-rank centers exactly preserve the reference distribution. Appendix A proves both communication estimates.
- **Widths, pages 16–18 and 23–24.** Section 8.1 bounds both widths by pairing bases. Section 8.2 explains when the resulting space comparison holds and gives a counterexample to a universal rule.
- **Graph result, pages 24–28.** Read Appendix E directly after the model. The proof bounds how well a prefix state can remember a missing permutation image. Section E.1 gives the maximum-degree-two construction.
- **Constants.** Section 4 gives a sufficient exponent $b_R=8R^2(R-1)^2(3+2\ln R)$. Section 5.3 gives explicit one-pass parameters. Appendix C gives sufficient parameters for one binary example. They are not claimed to be necessary.

## Reproduce

From the repository root, run the following with Python 3.10 or newer. The finite checks use only the standard library.

~~~sh
python3 -B checks/verify.py
python3 -B scripts/check_artifacts.py
~~~

The first command compares thirteen finite suites with tracked logs. Eight cover the current constructions, three cover applications or supporting identities, and two in [checks/legacy](checks/legacy) only check earlier constructions. The second checks file integrity, the source archive, metadata and bibliography. [Coverage and limitations](checks/COVERAGE.md) identifies which steps are tested. The proofs of the general results are in the paper. There is no claim of full formal verification.

With pdfLaTeX, Latin Modern, the AMS packages, microtype, hyperref and Poppler installed, run the following to rebuild both the named and the anonymous PDFs from the archived source.

~~~sh
make paper
~~~

The outputs are in the ignored build directory. For the complete run use `make verify`. See [BUILD.md](BUILD.md) for dependencies and reproduction details.

## Citation and attribution

Please cite the [manuscript](paper/cite-this-work.bib) for the results. [CITATION.cff](CITATION.cff) also records the software and the preferred paper citation. The paper describes AI assistance in its methodology statement on page 19.

The author's earlier work on [Reed–Muller and Grassmann codes](https://doi.org/10.5281/zenodo.25730014) and its [software archive](https://doi.org/10.5281/zenodo.25722651) are separate records. Their identifiers belong to those earlier works.

The repository includes the author's [MIT license](LICENSE).
