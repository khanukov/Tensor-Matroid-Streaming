# Reproduction and release

This repository contains the manuscript by Dmitry Khanukov, its LaTeX source and submission archive, and fifteen finite Python suites with reference logs.

## Local checks

Use Python 3.10+ with assertions enabled. The reference logs were produced with CPython 3.12.16. The tests use only the standard library. For the document build, install pdfLaTeX, Latin Modern, the AMS packages, microtype, hyperref, xcolor, pdfinfo and pdftotext. On Ubuntu the dependencies can be installed with the following commands.

~~~sh
sudo apt-get update
sudo apt-get install make python3 texlive-latex-base texlive-latex-recommended texlive-fonts-recommended lmodern poppler-utils
make verify
~~~

| Target | What it checks |
|---|---|
| make check | SHA-256 manifest, source ZIP, metadata consistency, bibliography keys and local README links |
| make test | Fifteen suites compared to the tracked logs. See [coverage](checks/COVERAGE.md). |
| make paper | Three passes of pdfLaTeX for each variant in a temporary directory, author metadata and agreement of every page apart from the byline |
| make verify | All three steps |

The named paper is [paper/Connectivity-All-Fields.pdf](paper/Connectivity-All-Fields.pdf). The build reads [the source archive](paper/Connectivity-arXiv.zip) and [the review wrapper](paper/blind.tex). It writes build/main.pdf and build/blind.pdf. The review copy uses an anonymous byline and omits author metadata. Citations and repository links may still identify the author.

The reference build uses SOURCE_DATE_EPOCH=1798502400 and TeX Live 2025/dev on Debian. Different TeX installations can change line breaks, page counts and binary PDF hashes. The checksum manifest covers the committed files. Recompiled PDFs are tested separately.

## Released files and preprint

[Release v1.0.0](https://github.com/khanukov/Tensor-Matroid-Streaming/releases/tag/v1.0.0) was published from [3249bd0](https://github.com/khanukov/Tensor-Matroid-Streaming/commit/3249bd08ec83c4ced7239c91861850b7da100e26) after [verification](https://github.com/khanukov/Tensor-Matroid-Streaming/actions/runs/52589108024). Its PDF, LaTeX ZIP, original BibTeX and SHA256SUMS were [checked before and after publication](https://github.com/khanukov/Tensor-Matroid-Streaming/actions/runs/52602009812). The release checksum file covers the three attached documents. The repository manifest tracks the current files on main, including the expanded bibliography and deposit metadata.

Zenodo archives the [reproducibility materials, v1.0.0](https://doi.org/10.5281/zenodo.25767683) as software under the MIT license. The root [.zenodo.json](.zenodo.json) describes the software. For a separate preprint, use a [new Zenodo upload](https://zenodo.org/uploads/new) with just the [named PDF](https://github.com/khanukov/Tensor-Matroid-Streaming/releases/download/v1.0.0/Connectivity-All-Fields.pdf). The [form fields](metadata/Zenodo-preprint.txt) and [deposit JSON](metadata/Zenodo-preprint.json) describe the article under CC BY 4.0. Request a new DOI for the article. Under **Related works**, choose **Is supplemented by** with **DOI** and **Software** for the supporting release. The three **Cites** links refer to earlier work.

After the preprint is published, record its DOI in the preferred citation of [CITATION.cff](CITATION.cff), the manuscript entry in [BibTeX](paper/cite-this-work.bib), the README and the deposit metadata. Keep the software and manuscript identifiers separate.

## Verification workflow

Pushes to main and pull requests run verification. The draft job targets v1.0.0 and stops when the release is already public. For a subsequent version, update the release tag and version-specific checks before preparing the next draft.
