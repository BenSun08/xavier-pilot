"""Run the repository checks with the current Python interpreter."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CHECKS = (
    ("scripts/check_m1a.py",),
    ("-m", "unittest", "discover", "-s", "scripts"),
    ("software-engineering/evals/case.py", "test"),
    ("software-engineering/examples/demo/test_importer.py",),
    ("scripts/measure_maintenance.py",),
    ("scripts/study.py", "check"),
    ("scripts/readiness.py", "check", "software-engineering/evals/m8/example.json", "--brief"),
)


def main():
    # The disposable recovery fixture uses assertions as negative controls.
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    print(f"Python {sys.version.split()[0]} on {sys.platform}", flush=True)
    for args in CHECKS:
        command = [sys.executable, "-B", *args]
        print("+", *command, flush=True)
        result = subprocess.run(command, cwd=ROOT, env=env)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
