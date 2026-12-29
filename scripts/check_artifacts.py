"""Check packaging, cross-references and the file manifest, not theorems."""
import hashlib
from html import escape
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def require(test, description):
    if not test:
        raise SystemExit(description)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def check_paper(folder, archive, metadata, citations):
    tex = read(f"{folder}/main.tex")
    title = re.search(r"\\newcommand\{\\PaperTitle\}\{([^}]+)\}", tex)[1]
    abstract = tex.split("% BEGIN ABSTRACT\n", 1)[1].split("\n% END ABSTRACT", 1)[0]
    require(abstract in read(metadata), f"Abstract mismatch in {folder}")
    for name in ["README.md", "RELEASE_NOTES.md", metadata, f"{folder}/cite-this-work.bib", *citations]:
        require(title in read(name), "Title mismatch in " + name)
    with ZipFile(ROOT / folder / archive) as z:
        require(z.namelist() == ["main.tex"] and
                z.read("main.tex") == (ROOT / folder / "main.tex").read_bytes(),
                "Packaged TeX does not match the source")
    bib = re.findall(r"\\bibitem\{([^}]+)\}", tex)
    cited = {key.strip() for group in re.findall(r"\\cite(?:\[[^\]]*\])?\{([^}]+)\}", tex)
             for key in group.split(",")}
    require(bool(bib) and len(bib) == len(set(bib)) and cited == set(bib),
            "Unresolved, repeated or unused bibliography key")
    print(f"{folder} archive, metadata and {len(bib)} bibliography keys agree")


def check_deposit(archive, cff, pdf):
    """Check the preprint deposit against the versioned paper and software."""
    fields = read("metadata/Zenodo-preprint.txt")
    paper = json.loads(read("metadata/Zenodo-preprint.json"))["metadata"]
    software_doi = "10.5281/zenodo.25767683"
    software_url = "https://doi.org/" + software_doi
    release = "https://github.com/khanukov/Tensor-Matroid-Streaming/releases/download/v1.0.0/"
    software, preferred = cff.split("preferred-citation:", 1)
    manuscript_bib, archive_bib = read("paper/cite-this-work.bib").split("@misc{", 1)
    require(archive["upload_type"] == "software" and archive["license"] == "mit"
            and f'doi: "{software_doi}"' in software and f"doi = {{{software_doi}}}" in archive_bib
            and software_url in archive_bib and software_doi not in preferred
            and software_doi not in manuscript_bib, "The archive DOI belongs to the software")
    require("doi" not in paper and "doi:" not in preferred and "doi =" not in manuscript_bib
            and "Digital Object Identifier\nNo." in fields, "The preprint needs a separate DOI")
    require(paper["upload_type"] == "publication" and paper["publication_type"] == "preprint"
            and paper["license"] == "cc-by-4.0" and paper["access_right"] == "open"
            and paper["language"] == "eng" and paper["creators"] == archive["creators"]
            and paper["title"] in preferred and paper["title"] in manuscript_bib
            and paper["version"] == "1.0.0" and paper["publication_date"] == "2026-12-29",
            "Preprint metadata mismatch")
    supplement = {"identifier": software_doi, "relation": "isSupplementedBy", "resource_type": "software"}
    require(paper["related_identifiers"] == [supplement, *archive["related_identifiers"]]
            and all(r["relation"] == "cites" and "Cites · DOI · " + r["identifier"] in fields
                    for r in archive["related_identifiers"]), "Related works mismatch")
    description = fields.split("\nDescription\n", 1)[1].split("\n\nLicense\n", 1)[0]
    require(software_url in description and paper["description"] == "\n".join(
        f"<p>{escape(p, quote=False)}</p>" for p in description.split("\n\n")
    ), "Preprint descriptions differ")
    data = (ROOT / pdf).read_bytes()
    for item in (paper["title"], paper["creators"][0]["orcid"], "Visibility\nPublic", "CC BY 4.0",
                 "Publication date\n" + paper["publication_date"], "Version\n" + paper["version"],
                 "Keywords and subjects\n" + "\n".join(paper["keywords"]),
                 "Is supplemented by\nIdentifier scheme: DOI\nIdentifier: " + software_doi,
                 release + Path(pdf).name, f"{len(data)} bytes",
                 "MD5  " + hashlib.md5(data, usedforsecurity=False).hexdigest(),
                 "SHA-256  " + hashlib.sha256(data).hexdigest()):
        require(item in fields, f"Missing or outdated Zenodo form value {item}")
    for name in ("README.md", "RELEASE_NOTES.md", "BUILD.md", "metadata/arXiv-metadata.txt"):
        require(software_url in read(name), f"Missing archive DOI in {name}")
    print("Preprint metadata, software citation and named PDF checksums agree")


def main():
    seen = set()
    for line in read("SHA256SUMS").splitlines():
        digest, name = line.split("  ", 1)
        require(name not in seen and not Path(name).is_absolute() and
                ".." not in Path(name).parts, f"Invalid or repeated path {name}")
        seen.add(name)
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        require(actual == digest, f"Checksum mismatch for {name}")
    required = {p.relative_to(ROOT).as_posix() for sub in ("checks", "paper", "metadata", "scripts")
                for p in (ROOT / sub).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in (".aux", ".out")
                and not (sub == "paper" and p.name in {"main.pdf", "blind.pdf", "main.log", "blind.log"})}
    require(required <= seen, "Missing checksums for " + str(sorted(required - seen)))
    print(f"Verified {len(seen)} SHA-256 checksums")

    check_paper("paper", "Connectivity-arXiv.zip", "metadata/arXiv-metadata.txt",
                ["CITATION.cff", "metadata/Zenodo-preprint.txt",
                 "metadata/Zenodo-preprint.json", ".zenodo.json"])
    cff = read("CITATION.cff")
    pdf = "paper/Connectivity-All-Fields.pdf"
    url = "https://github.com/khanukov/Tensor-Matroid-Streaming/blob/v1.0.0/" + pdf
    require(pdf in seen and url in cff and url in read("paper/cite-this-work.bib"),
            "Check the paper path in both citations")
    require((ROOT / pdf).read_bytes().startswith(b"%PDF-"), "Missing PDF header")
    record = json.loads(read(".zenodo.json"))
    require(record["title"] in cff and len(record["creators"]) == 1 and
            record["creators"][0]["orcid"] in cff, "Creator or archive title mismatch")
    check_deposit(record, cff, pdf)
    for link in re.findall(r"\]\(([^)]+)\)", read("README.md")):
        if not link.startswith(("https://", "#")):
            require((ROOT / link.split("#")[0]).exists(), "Missing README link " + link)
    for link in re.findall(r"\]\(([^)]+)\)", read("checks/COVERAGE.md")):
        require((ROOT / "checks" / link).is_file(), "Missing coverage link " + link)
    print("README and coverage links agree")


if __name__ == "__main__":
    main()
