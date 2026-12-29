"""Run from any directory with Python 3.10+ and no -O."""
from pathlib import Path
import sys,subprocess
base=Path(__file__).resolve().parent
if not __debug__ or sys.version_info<(3,10): raise SystemExit("Use Python 3.10+ with assertions")
for name in ("packing","universal","schedule","rectangle","tensor","cycles","field","boundary","mixing"):
    script=base/(name+("_checks.py" if name in ("packing","universal","schedule","rectangle") else "_check.py"))
    result=subprocess.run([sys.executable,"-B",str(script)],cwd=base,text=True,capture_output=True)
    if result.returncode:raise SystemExit(result.stdout+result.stderr)
    expected=(base/(name+"_checks.log")).read_text(encoding="utf8")
    if result.stdout!=expected:raise SystemExit(f"Output differs for {name}. Inspect Python version and log.\n"+result.stdout)
    print(name,"passed and matched its reference output",flush=True)
