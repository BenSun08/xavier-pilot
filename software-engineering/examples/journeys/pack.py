"""Build and exercise a synthetic zip application. Requires an existing PySide6."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile


def main():
    with tempfile.TemporaryDirectory() as tmp:
        artifact = Path(tmp).resolve() / "orchard.pyz"
        with zipfile.ZipFile(artifact, "x") as bundle:
            bundle.writestr(zipfile.ZipInfo("__main__.py"), Path(__file__).with_name("desktop.py").read_bytes())
        original = artifact.read_bytes()
        output = subprocess.check_output([sys.executable, "-E", "-B", str(artifact)], cwd=tmp,
                                         env=dict(os.environ, QT_QPA_PLATFORM="offscreen"))
        if artifact.read_bytes() != original:
            raise ValueError("package changed during the run")
        print(json.dumps({"package": sha256(original).hexdigest(), "events": json.loads(output)}))


if __name__ == "__main__":
    main()
