"""Compile both variants from the single-file archive in a clean directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import re
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def build(folder, archive, output):
    PAPER = ROOT / folder
    BUILD = ROOT / "build" / output
    BUILD.mkdir(exist_ok=True, parents=True)
    env = dict(os.environ, SOURCE_DATE_EPOCH="1798502400", LC_ALL="C")
    with TemporaryDirectory(dir=BUILD) as tmp:
        base = Path(tmp)
        with zipfile.ZipFile(PAPER / archive) as z:
            if z.namelist() != ["main.tex"]:
                raise SystemExit("Expected one main.tex in source archive")
            source = z.read("main.tex")
        if source != (PAPER / "main.tex").read_bytes():
            raise SystemExit("Archive and main.tex disagree")
        (base / "main.tex").write_bytes(source)
        shutil.copyfile(PAPER / "blind.tex", base / "blind.tex")
        texts = []
        for stem, author in [("main", "Dmitry Khanukov"), ("blind", "")]:
            for _ in range(3):
                p = subprocess.run(
                    ["pdflatex", "-no-shell-escape", "-halt-on-error",
                     "-interaction=nonstopmode", stem + ".tex"],
                    cwd=base, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                )
                if p.returncode:
                    raise SystemExit(p.stdout.decode(errors="replace")[-3000:])
            log = (base / (stem + ".log")).read_text(errors="replace")
            issues = re.findall(r"^.*(?:undefined references|undefined citations|"
                                r"undefined on input line|multiply defined|Missing character|"
                                r"Overfull \\[hv]box).*$", log, re.MULTILINE)
            if issues:
                raise SystemExit("\n".join(issues))
            pdf = base / (stem + ".pdf")
            info = subprocess.check_output(["pdfinfo", str(pdf)], env=env).decode()
            fields = dict(line.split(":", 1) for line in info.splitlines() if ":" in line)
            if fields.get("Author", "").strip() != author:
                raise SystemExit(f"Unexpected author metadata for {stem}")
            pages = fields["Pages"].strip()
            if int(pages) < 2:
                raise SystemExit("Incomplete document")
            text = subprocess.check_output(["pdftotext", str(pdf), "-"], env=env).decode()
            cover, _, body = text.partition("\f")
            if ("Dmitry Khanukov" in cover) != bool(author) or "??" in body:
                raise SystemExit("Check the byline or unresolved references")
            texts.append(body)
            print(f"{folder}/{stem}.pdf built ({pages} pages)")
        if not texts[0] or texts[0] != texts[1]:
            raise SystemExit("Named and anonymous bodies differ")
        for stem in ("main", "blind"):
            (base / (stem + ".pdf")).replace(BUILD / (stem + ".pdf"))
        print("Body text agrees after the title page")


if __name__ == "__main__":
    build("paper", "Connectivity-arXiv.zip", "")
    build("graph", "One-Cycle-or-Two-arXiv.zip", "graph")
