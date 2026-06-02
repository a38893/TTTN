import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PYTHON_EXE = sys.executable

scripts = [
    "api_to_stg.py",
    "csv_stg.py",
    "transform.py",
    "load.py",
    "build_mart.py",
]

for script in scripts:
    script_path = BASE_DIR / script

    print("\n" + "=" * 50, flush=True)
    print(f"RUNNING: {script}", flush=True)
    print("=" * 50, flush=True)

    result = subprocess.run(
        [PYTHON_EXE, "-u", str(script_path)],
        cwd=str(BASE_DIR)
    )

    if result.returncode != 0:
        print(f"FAILED: {script}", flush=True)
        sys.exit(result.returncode)

    print(f"DONE: {script}", flush=True)

print("\nPIPELINE COMPLETED SUCCESSFULLY", flush=True)