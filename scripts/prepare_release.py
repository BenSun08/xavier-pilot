"""Prepare local review archives from a trusted, reviewed Git commit. No installation or upload."""
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from distribution import ENTRIES, PRESETS, RELEASE, RULES

ROOT = Path(__file__).resolve().parents[1]


def snapshot(root):
    # A sparse partial clone can otherwise fetch a missing object while reading it.
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0")

    def git(*args, data=None):
        try:
            return subprocess.check_output(
                ["git", "--no-replace-objects", "--no-optional-locks", "-c", "core.fsmonitor=false",
                 "-c", "core.hooksPath=" + os.devnull, *args],
                cwd=root, input=data, env=env, stderr=subprocess.PIPE,
            )
        except subprocess.CalledProcessError as exc:
            raise ValueError("cannot read the local Git snapshot") from exc

    if Path(git("rev-parse", "--show-toplevel").decode().strip()).resolve() != root:
        raise ValueError("run from a dedicated checkout")
    revision = git("rev-parse", "HEAD").decode().strip()
    if git("status", "--porcelain", "--untracked-files=no"):
        raise ValueError("tracked changes need review")
    # Only committed blobs. Never walk local directories or apply checkout filters.
    files = {}
    for item in git("ls-tree", "-rz", revision).split(b"\0")[:-1]:
        info, raw = item.split(b"\t", 1)
        mode, kind, oid = info.split()
        if mode != b"100644" or kind != b"blob":
            raise ValueError("expected regular non-executable files")
        name = raw.decode()
        if not re.fullmatch(r"[A-Za-z0-9._/-]+", name) or name.lower().startswith(
                ("project.md", "docs/product/", ".env", ".git/")):
            raise ValueError("private or unexpected source path")
        files[name] = oid
    batch = io.BytesIO(git("cat-file", "--batch", data=b"".join(oid + b"\n" for oid in files.values())))
    for name, oid in files.items():
        header = batch.readline().split()
        if len(header) != 3:
            raise ValueError("incomplete source snapshot")
        actual, kind, size = header
        body = batch.read(int(size))
        if actual != oid or kind != b"blob" or len(body) != int(size) or batch.read(1) != b"\n":
            raise ValueError("incomplete source snapshot")
        files[name] = body
    return revision, files


def prepare(root, destination):
    revision, source = snapshot(root)
    required = {"LICENSE", "README.md", "README.zh-CN.md", "CHANGELOG.md", f"docs/releases/{RELEASE}.md"}
    if not required <= source.keys():
        raise ValueError("missing license or release documents")
    if sha256(source.get("software-engineering/references/working-rules.md", b"")).hexdigest() != RULES:
        raise ValueError("changed shared rules")
    skills = {name[len("software-engineering/"):] for name in source
              if name.startswith("software-engineering/skills/")}
    skills -= {"skills/xavier-engineering/SKILL.md", "skills/xavier-engineering/references/recovery.md"}
    bundles = {"offline": source}
    for preset, roles in PRESETS.items():
        files = {"LICENSE": source["LICENSE"]}
        for role in roles:
            for leaf, digest in (("SKILL.md", ENTRIES[role]), ("references/working-rules.md", RULES)):
                name = f"skills/{role}/{leaf}"
                body = source.get("software-engineering/" + name, b"")
                if sha256(body).hexdigest() != digest:
                    raise ValueError("missing or changed role file " + name)
                files[name] = body
        bundles[preset] = files

    if skills != bundles["Complete"].keys() - {"LICENSE"} or set(PRESETS["Complete"]) != set(ENTRIES):
        raise ValueError("unexpected skill inventory")
    if root in destination.resolve().parents:
        raise ValueError("choose a new directory outside the checkout")
    destination.mkdir(mode=0o700)
    archives = {}
    for key, files in bundles.items():
        prefix = f"xavier-pilot-{RELEASE}-{key.lower()}"
        archives[key] = prefix + ".zip"
        with ZipFile(destination / archives[key], "x") as bundle:
            for name in sorted(files):
                # Fixed timestamps keep reruns comparable.
                bundle.writestr(ZipInfo(f"{prefix}/{name}"), files[name], compress_type=ZIP_DEFLATED)
    manifest = {"version": RELEASE, "revision": revision, "status": "offline preview",
                "archives": archives, "presets": PRESETS}
    with (destination / "manifest.json").open("x", encoding="utf-8") as stream:
        print(json.dumps(manifest, indent=2, sort_keys=True), file=stream)
    with (destination / "SHA256SUMS").open("x", encoding="ascii") as stream:
        for name in sorted([*archives.values(), "manifest.json"]):
            print(sha256((destination / name).read_bytes()).hexdigest(), name, sep="  ", file=stream)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 -B scripts/prepare_release.py NEW_DIRECTORY")
    try:
        prepare(ROOT, Path(sys.argv[1]))
    except (OSError, ValueError) as error:
        sys.exit(str(error))
