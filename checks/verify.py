"""Run current checks and historical regression tests with Python 3.10+."""
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parent
CURRENT = ("packing", "order", "universal", "schedule", "rectangle", "joint", "width", "graph", "route", "krylov")
SUPPORTING = ("cycles", "field", "boundary")
LEGACY = ("tensor", "mixing")


def check(folder, name, suffix):
    script = folder / (name + suffix)
    result = subprocess.run([sys.executable, "-B", str(script)], cwd=folder,
                            text=True, capture_output=True)
    if result.returncode:
        raise SystemExit(result.stdout + result.stderr)
    expected = (folder / (name + "_checks.log")).read_text(encoding="utf8")
    if result.stdout != expected:
        raise SystemExit(f"Output differs for {name}. Inspect Python version and log.")
    print(name, "passed and matched its reference output", flush=True)


if __name__ == "__main__":
    if not __debug__ or sys.version_info < (3, 10):
        raise SystemExit("Use Python 3.10+ with assertions")
    for label, folder, tests, suffix in (
        ("Current constructions", BASE, CURRENT, "_checks.py"),
        ("Applications and supporting identities", BASE, SUPPORTING, "_check.py"),
        ("Historical regression tests only", BASE / "legacy", LEGACY, "_check.py"),
    ):
        print(label, flush=True)
        for name in tests:
            check(folder, name, suffix)
