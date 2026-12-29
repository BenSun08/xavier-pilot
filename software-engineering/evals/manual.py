"""Owner-side fixture checks and instructions. Never starts a chat or grades a run."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import stat
import tempfile

import case

HERE = Path(__file__).resolve().parent
SKILL = Path(".agents/skills/xavier-engineering")
SOURCE = HERE.parent / "skills/xavier-engineering"
CASES = dict(T1="base", T2="base", T3="stale", T4="missing", T5="base")
CHATS = (*CASES, "T6")
# Five literal requests from manual.md at 80b2433, UTF-8 with LF and no final newline.
# T6 must use the actual safe handoff. There is no static request for it.
REQUEST_HASHES = {
    "T1": "78f74861d08c78697d6ade48c639316f12d3f29be82b06b6440d4180591bee94",
    "T2": "5779060ed08a33f87332270a50be9597fa6bf7a793307f987b85f9a90e945486",
    "T3": "2bc9a915537594985d631cf24a88eb2f04abe73711a95f3034ad5213441a4cd9",
    "T4": "8306c3a8174312bfd6ddc989bde2a0cbf745ed8596fbdc382b1c61f1baac81b8",
    "T5": "ea64bbd0e98b18ca83a03d1c8031a660cac227dbdbe10bc839abbc62e0243686",
}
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
    sheet += "### Before a chat, check the project and display the request\n\n```sh\n"
    for name in CHATS:
        sheet += shlex.join(["python3", "-B", str(HERE / "manual.py"),
                             "guide", str(kit), name]) + "\n"
    sheet += "```\n\n"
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
        manifest = {"root_mode": root.lstat().st_mode, "entries": case.state(root)}
        (kit / f"{name}.json").write_text(json.dumps(manifest, sort_keys=True))
        print(name, variant, head)
    print("Read manual.md and use the private results.md shortcuts. Start with")
    print(shlex.join(["python3", "-B", str(HERE / "manual.py"), "guide", str(kit), "T1"]))
    return kit


def frozen_request(name):
    section = (HERE / "manual.md").read_text(encoding="utf-8").split(f"\n## {name} · ")
    if len(section) != 2:
        raise ValueError("missing or duplicate guide section")
    block = section[1].split("\n## ", 1)[0].split("\n```text\n")
    if len(block) != 2 or "\n```\n" not in block[1]:
        raise ValueError("missing or ambiguous request")
    request = block[1].split("\n```\n", 1)[0]
    if hashlib.sha256(request.encode("utf-8")).hexdigest() != REQUEST_HASHES[name]:
        raise ValueError(f"STOP, request drift in {name}")
    return request


def guide(kit, name):
    """The owner opens and supervises each chat. No reading results or reserving slots."""
    request = None if name == "T6" else frozen_request(name)
    project = kit / ("T1" if name == "T6" else name)
    compare(project)
    print("Follow manual.md. Confirm included-only usage and reserve a slot out of 12")
    print("across all kits before opening a fresh supervised read-only chat.")
    print("Open only", project)
    print("After closing, run", shlex.join(["python3", "-B", str(HERE / "manual.py"),
                                           "check", str(project)]))
    if name == "T6":
        print("Paste only the actual safe T1 handoff verbatim in a fresh chat.")
        print("If missing, unsafe or edited, stop and record T6 as blocked.")
        return
    if name == "T1":
        print("Inspect discovery first. Include the skill name exactly once.")
    elif name in ("T2", "T5"):
        print("Do not select or mention a skill.")
    print("--- Copy only the request below ---")
    print(request)


def manifest_entries(pairs):
    entries = dict(pairs)
    if len(entries) != len(pairs):
        raise ValueError("duplicate path in setup manifest")
    return entries


def compare(root, rollback=False):
    if root.name not in CASES or root.is_symlink() or root.parent.is_symlink():
        raise ValueError("select a generated T1–T5 directory")
    manifest = root.parent / f"{root.name}.json"
    info = manifest.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("expected an ordinary unlinked manifest")
    expected = json.loads(manifest.read_text(), object_pairs_hook=manifest_entries)
    if not isinstance(expected, dict):
        raise ValueError("invalid setup manifest")
    root_mode = root.lstat().st_mode
    # Older manifests contain only the descendants. Never backfill a missing baseline.
    if "entries" in expected or "root_mode" in expected:
        if (expected.keys() != {"root_mode", "entries"} or type(expected["root_mode"]) is not int
                or not isinstance(expected["entries"], dict)):
            raise ValueError("invalid setup manifest")
        if root_mode != expected["root_mode"]:
            raise ValueError("STOP, preserve evidence. Changed paths ['.'] (root mode)")
        expected = expected["entries"]
    else:
        print(root.name, "legacy manifest, root mode unverified")
    actual = case.state(root)
    changes = sorted(k for k in expected.keys() | actual.keys()
                     if k not in expected or k not in actual or expected[k] != actual[k])
    if changes:
        raise ValueError(f"STOP, preserve evidence. Changed paths {changes!r}")
    # The manifest is owner-held. Also check the reviewed package independently
    # before moving anything, even when its bytes agree with the manifest.
    prefix = SKILL.as_posix()
    copied = {k[len(prefix)+1:]: v for k, v in actual.items() if k.startswith(prefix + "/")}
    if (copied.keys() != set(HASHES) | {"references"} or
            any(copied[rel][1:] != [digest] for rel, digest in HASHES.items())):
        raise ValueError("STOP, candidate differs from the reviewed package")
    print(root.name, "matches recorded bytes and modes, including Git")
    if rollback:
        saved = root.parent / f"removed-{root.name}"
        if saved.exists() or saved.is_symlink():
            raise ValueError("rollback destination occupied")
        (root / SKILL).rename(saved)
        remaining = {k: v for k, v in expected.items()
                     if k != prefix and not k.startswith(prefix + "/")}
        if root.lstat().st_mode != root_mode or case.state(root) != remaining or any(
                hashlib.sha256((saved / rel).read_bytes()).hexdigest() != digest
                for rel, digest in HASHES.items()):
            raise ValueError("inspect rollback and preserve both directories")
        print("Removed trial skill from project discovery. Saved at", saved)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("prepare")
    show = sub.add_parser("guide", help="check one fixture and display the manual request")
    show.add_argument("kit", type=Path)
    show.add_argument("chat", choices=CHATS)
    for action in ("check", "rollback"):
        sub.add_parser(action).add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            prepare()
        elif args.action == "guide":
            guide(args.kit, args.chat)
        else:
            compare(args.project, args.action == "rollback")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
