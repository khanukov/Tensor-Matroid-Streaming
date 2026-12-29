# Reproduction and release

The responsible author is Dmitry Khanukov. The versioned inputs are two named PDFs, their LaTeX sources and single-file arXiv ZIPs, together with fifteen Python test suites and their reference outputs.

## Local checks

Use Python 3.10+ with assertions enabled. The reference logs were produced with CPython 3.12.16. The tests use only the standard library. For the document build, install pdfLaTeX, Latin Modern, the AMS packages, microtype, hyperref, xcolor, pdfinfo and pdftotext. On Ubuntu the dependencies can be installed with the following commands.

~~~sh
sudo apt-get update
sudo apt-get install make python3 texlive-latex-base texlive-latex-recommended texlive-fonts-recommended lmodern poppler-utils
make verify
~~~

| Target | What it checks |
|---|---|
| make check | SHA-256 manifest, both source ZIPs, metadata consistency, bibliography keys and local README links |
| make test | Fifteen suites compared to the tracked logs. See [coverage](checks/COVERAGE.md). |
| make paper | Three passes of pdfLaTeX for each variant in a temporary directory, author metadata and agreement of the body text |
| make verify | All three steps |

The named paper is [paper/Connectivity-All-Fields.pdf](paper/Connectivity-All-Fields.pdf). The build reads the exact source from [the source archive](paper/Connectivity-arXiv.zip) and the small review wrapper. It writes build/main.pdf and build/blind.pdf. The [graph note](graph/One-Cycle-or-Two.pdf) builds from its [own source archive](graph/One-Cycle-or-Two-arXiv.zip) into build/graph/main.pdf and build/graph/blind.pdf. Both blind copies omit the byline and author metadata, though the citations can identify the author. A link to this repository identifies the author.

The reference build uses SOURCE_DATE_EPOCH=1798502400 and TeX Live 2025/dev on Debian. Different TeX installations can change line breaks, page counts and binary PDF hashes. The checksum manifest covers the committed files. Recompiled PDFs are tested separately.

## Release v1.0.0

The [release notes](RELEASE_NOTES.md) describe this version. The verification workflow checks pushes to main and pull requests. A maintainer can request a draft by choosing the draft input on a manual run on main or ending a push commit message on main with [draft v1.0.0]. The draft job runs only after successful verification. It targets the verified commit on main and attaches the main paper’s named PDF, the arXiv both source ZIPs, the BibTeX entry and a checksum file for those three assets. An explicit request also refreshes an existing draft when the old files and notes still match its recorded commit. The script stops on published releases and unexpected edits. It downloads the resulting assets and compares them byte for byte. Publishing is a separate maintainer action. The companion note is linked from the notes and included in the repository source archive. It has a separate BibTeX entry in graph/.

The [software metadata](.zenodo.json) describe a GitHub software archive. A separate preprint deposit can use the [paper metadata](metadata/Zenodo-preprint.txt) and named PDF. The two cited earlier DOIs are references. After the new paper receives its own DOI, update the preferred citation in CITATION.cff and the BibTeX entry. Keep the software archive identifier separate.
