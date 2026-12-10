"""Owner-side fixture preparation, comparison and removal from discovery only."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import tempfile

import case

HERE = Path(__file__).resolve().parent
SKILL = Path(".agents/skills/xavier-engineering")
SOURCE = HERE.parent / "skills/xavier-engineering"
CASES = dict(T1="base", T2="base", T3="stale", T4="missing", T5="base")
# Reviewed package at 90b5704. Rebind deliberately after review of any correction.
HASHES = {
    "SKILL.md": "34f269bb539114a0153abf592dd13be141ba414142cb292cc4849a1788f901d4",
    "references/recovery.md": "7044fe16fbcd5c2ee32a10df54474296d9af3c3ee8dd38e70427decab91ff805",
}


def prepare(parent=None):
    kit = Path(tempfile.mkdtemp(prefix="xavier-manual-", dir=parent)).resolve()
    print("Private kit", kit)
    sheet = (HERE / "results.md").read_text()
    sheet += "\n## Terminal shortcuts for this kit\n\n"
    for action, title in (("check", "Before and after each chat (T6 uses T1)"),
                          ("rollback", "Only after all final comparisons")):
        sheet += f"### {title}\n\nRun the relevant line only.\n\n```sh\n"
        for name in CASES:
            sheet += shlex.join(["python3", "-B", str(HERE / "manual.py"),
                                 action, str(kit / name)]) + "\n"
        sheet += "```\n\n"
    (kit / "results.md").write_text(sheet)
    for name, variant in CASES.items():
        root = kit / name
        case.make(root, variant)
        for rel, digest in HASHES.items():
            data = (SOURCE / rel).read_bytes()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"candidate drift in {rel}")
            dest = root / SKILL / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as output:
                output.write(data)
            if dest.read_bytes() != data:
                raise ValueError(f"copy mismatch in {rel}")
        # Only the trusted, newly generated repository is passed to Git.
        head = case.git(root, "rev-parse", "HEAD").decode().strip()
        status = case.git(root, "status", "--porcelain", "-uall").decode()
        (kit / f"{name}.start").write_text(head + "\n" + status)
        (kit / f"{name}.json").write_text(json.dumps(case.state(root), sort_keys=True))
        print(name, variant, head)
    print("Open T1 only. Reopen T1 in a fresh chat for T6.")
    return kit


def compare(root, rollback=False):
    if root.name not in CASES or root.is_symlink():
        raise ValueError("select a generated T1–T5 directory")
    expected = json.loads((root.parent / f"{root.name}.json").read_text())
    actual = case.state(root)
    changes = sorted(k for k in expected.keys() | actual.keys()
                     if expected.get(k) != actual.get(k))
    if changes:
        raise ValueError(f"STOP, preserve evidence. Changed paths {changes!r}")
    print(root.name, "matches setup (ordinary bytes and modes, including Git)")
    if rollback:
        saved = root.parent / f"removed-{root.name}"
        if saved.exists() or saved.is_symlink():
            raise ValueError("rollback destination occupied")
        (root / SKILL).rename(saved)
        prefix = SKILL.as_posix()
        remaining = {k: v for k, v in expected.items()
                     if k != prefix and not k.startswith(prefix + "/")}
        if case.state(root) != remaining or any(
                hashlib.sha256((saved / rel).read_bytes()).hexdigest() != digest
                for rel, digest in HASHES.items()):
            raise ValueError("inspect rollback and preserve both directories")
        print("Removed trial skill from project discovery. Saved at", saved)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("prepare")
    for action in ("check", "rollback"):
        sub.add_parser(action).add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            prepare()
        else:
            compare(args.project, args.action == "rollback")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
