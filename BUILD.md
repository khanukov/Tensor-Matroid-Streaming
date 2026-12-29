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

## Release v1.0.0

The [release notes](RELEASE_NOTES.md) describe this version. The verification workflow checks pushes to main and pull requests. A maintainer can request a draft by choosing the draft input on a manual run on main or ending a push commit message on main with [draft v1.0.0]. The draft job runs only after successful verification. It targets the verified commit on main and attaches Connectivity-All-Fields.pdf, Connectivity-arXiv.zip, cite-this-work.bib and SHA256SUMS. The release checksum file covers the three attached documents. The repository manifest covers all tracked inputs except itself.

A new draft request updates an existing draft only when its assets and notes match the previous target commit. The script stops on a published release or unexpected manual edits. It downloads the resulting files and compares them byte for byte. Publishing is a separate maintainer action.

[Software metadata](.zenodo.json) describe the GitHub software archive. A separate preprint deposit can use the [preprint metadata](metadata/Zenodo-preprint.txt) and the named PDF. Record any future preprint DOI in the preferred citation and [BibTeX entry](paper/cite-this-work.bib). Keep the software DOI separate.
