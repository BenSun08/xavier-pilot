"""Preview or rehearse one offline distribution in a disposable two-root lab."""
import argparse
from contextlib import contextmanager, ExitStack
from hashlib import sha256
import os
from pathlib import Path
import re
import stat

from verifier_copy import (COPY, DOMAIN, ESSENTIAL, ROLES, SOURCE, contents, directory,
                           inspect, present, require, root_directory)

RELEASE = "0.1.0"
LEARNING = ESSENTIAL + ("xavier-onboarding", "xavier-walkthrough")
ADVANCED = LEARNING + ("xavier-impact", "xavier-interrogate", "xavier-arena", "xavier-eval")
PRESETS = {"Essential": ESSENTIAL, "Learning": LEARNING, "Advanced": ADVANCED, "Complete": ROLES}
ROOTS = ("user", "project")
# Entry files are identical in the supported predecessor (3aeabfe). Only its rules differ.
PREVIOUS = "fb837357934f9b81f2d7b6419c0302895434384b8468e7e066e8d5cc09e3668a"
RULES = "016d1366e55506bb14b68d43f7ea80edb5921debe4285eea2b98e66428e7ed5a"
ENTRIES = {
    "xavier-pilot": "55a89361e862349a88d4f2774bb05d3853779fd017e11b3f59e53464718791ef",
    "xavier-discovery": "ea5fb0e99984916f449c2cacd774d492e964b4960caadd693245c2564767ff6d",
    "xavier-planning": "e80bea325048c1d08ca5189fa21a56b9dbfd1679fe87a5bad1f46e714ecdea15",
    "xavier-implementation": "b954e2f867f991e06662f2c6fa8804238e3ba27b6555c75489db462e7659c593",
    "xavier-feature-verification": "0dab79d190eb538ef16b9ba39c3664468bcc84cd1a0cf42252b927aefa4f6599",
    "xavier-review": "470f1a2a282da99d215e0d6774301e3d3c16bc7054f7149f740391aa67251c8b",
    "xavier-project-readiness": "2588ae599080a9ff35e574ba1d6587804f40993f62d0c2db9126f0e631264368",
    "xavier-onboarding": "64c5613dbde256ce431e33cf3ea0ea59d6ec39cdcb81b2d34b5d519b9d121ec7",
    "xavier-debugging": "610d948f4cb1fb60015491736af4d6897a458d755d8d829b750a200497cfa48d",
    "xavier-walkthrough": "6ebc53bf2e781a51112d00ddec7601c4fd517e68a829dda5232dcfe3e80eadf6",
    "xavier-impact": "4ca0678427c192d472c33eca6c93f60506f05da59cfafbd8b2177e88eecc21e2",
    "xavier-interrogate": "c701e5d86ee9b2cdce402a84d149adbb768926e9440fd36e652c5c9c90001bbb",
    "xavier-arena": "71f94560c249a84c1cb2d90f1deecc3f704390c9bd9b20ffcdc642d60b67c30d",
    "xavier-eval": "6a6ece7145b22f86b3ac8e498d71cbd05485d1d3fced40ad5be87eda39551fe5",
    "xavier-delivery": "84fc1ae18681711cd0d48611aceba922121f11f743c2484574c9624532bda4b4",
    "xavier-retrospective": "df7419515dc1548198a644a35320060d15e454172a9afa163067a6450c1563f9",
}


def selection(preset, names):
    require(set(ENTRIES) == set(ROLES), "incomplete release")
    if preset == "Custom":
        require(names and len(set(names)) == len(names) and set(names) <= set(ROLES),
                "choose distinct declared roles")
        return tuple(names)
    require(preset in PRESETS and not names, "choose one preset or Custom with names")
    return PRESETS[preset]


def payload(parent, name):
    """Read a complete directory once. Never take a path or version from its text."""
    require(present(parent, name), "missing role")
    with directory(parent, name) as role:
        entry = contents(role, "SKILL.md")
        require(sha256(entry).hexdigest() == ENTRIES[name], "changed or incompatible entry")
        require(present(role, "references"), "missing references")
        with directory(role, "references") as refs:
            rules = contents(refs, COPY.name)
        require(sha256(rules).hexdigest() in (RULES, PREVIOUS), "changed or incompatible rules")
        require(inspect(role, name, rules, entry=entry) == "unchanged", "incomplete copy")
        return entry, rules


@contextmanager
def exact_root(path):
    with root_directory(path.parent) as parent:
        require(present(parent, path.name), "missing root")
        with directory(parent, path.name) as root:
            yield root


def release(names):
    with exact_root(DOMAIN) as root:
        require(present(root, SOURCE.parent.name) and present(root, "skills"),
                "missing release directories")
        with directory(root, SOURCE.parent.name) as refs:
            shared = contents(refs, SOURCE.name)
            require(sha256(shared).hexdigest() == RULES, "changed shared rules")
        with directory(root, "skills") as skills:
            require(set(os.listdir(skills)) <= set(ROLES) | {"xavier-engineering"}, "unexpected source")
            result = {name: payload(skills, name) for name in names}
            require(all(rules == shared for _, rules in result.values()), "mixed source versions")
            return result


def conflicts(root, names):
    """Flat discovery only. Reject aliases even under another directory name."""
    for item in os.listdir(root):
        info = os.stat(item, dir_fd=root, follow_symlinks=False)
        require(not stat.S_ISLNK(info.st_mode), "linked discovery path")
        if not stat.S_ISDIR(info.st_mode) or item in names:
            continue
        with directory(root, item) as role:
            if not present(role, "SKILL.md"):
                continue
            entry = contents(role, "SKILL.md").decode("utf-8")
            # Accept only the flat, single-name subset used in these fixtures.
            match = re.match(r'---\nname: ([a-zA-Z0-9_.-]+)\n(?:description: ([^\n]+)\n)?---\n',
                             entry.replace("\r\n", "\n"))
            require(match and (match[2] or "").isprintable() and match[1].casefold() not in names,
                    "ambiguous or duplicate role")


def write(parent, name, data):
    flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW
    with os.fdopen(os.open(name, flags, 0o600, dir_fd=parent), "wb") as stream:
        stream.write(data)
    require(contents(parent, name) == data, "incomplete write")


def create(parent, name, data):
    os.mkdir(name, 0o700, dir_fd=parent)
    with directory(parent, name) as role:
        os.mkdir("references", 0o700, dir_fd=role)
        with directory(role, "references") as refs:
            write(refs, COPY.name, data[1])
        write(role, "SKILL.md", data[0])
    require(payload(parent, name) == data, "incomplete role")


def identity(root, parent, name):
    """Bind receipts to the root and both files, including local metadata edits."""
    base = os.fstat(root)
    lines = [f"{base.st_dev} {base.st_ino}"]
    with directory(parent, name) as role, directory(role, "references") as refs:
        for fd, leaf in ((role, "SKILL.md"), (refs, COPY.name)):
            for info in (os.fstat(fd), os.stat(leaf, dir_fd=fd, follow_symlinks=False)):
                lines.append(f"{info.st_dev} {info.st_ino} {info.st_mode} {info.st_uid} "
                             f"{info.st_gid} {info.st_mtime_ns}")
    return ("\n".join(lines) + "\n").encode()


def verify_backup(store, root, name, current, restore):
    expected = {"saved", "before"}
    if restore:
        expected.update(("installed", "original"))
    require(set(os.listdir(store)) == expected, "incomplete or already used backup")
    with directory(store, "saved") as saved:
        require(os.listdir(saved) == [name], "unexpected backup content")
        previous = payload(saved, name)
    require(sha256(previous[1]).hexdigest() == PREVIOUS, "not a pre-release backup")
    if restore:
        require(contents(store, "installed") == identity(root, root, name), "different installed copy")
        with directory(store, "original") as original:
            require(os.listdir(original) == [name] and payload(original, name) == previous and
                    contents(store, "before") == identity(root, original, name), "changed original")
    else:
        require(contents(store, "before") == identity(root, root, name) and previous == current,
                "wrong backup for destination")
    return previous


def plan(root, other, vault, args, name, data):
    exists = present(root, name)
    require(not present(other, name), "duplicate or shadowing copy in other root")
    current = payload(root, name) if exists else None
    key = args.target + "-" + name
    if args.operation == "check":
        return "missing" if not exists else ("current" if current == data else "older")
    if args.operation == "backup":
        require(exists and current != data, "backup requires exact predecessor")
        require(not present(vault, key), "preserve existing backup")
        return "backup"
    if args.operation == "restore":
        require(current == data, "restore requires unchanged current release")
        require(present(vault, key), "missing backup")
        with directory(vault, key) as store:
            verify_backup(store, root, name, current, True)
        return "restore"
    if current == data:
        return "current"
    if not exists:
        require(not present(vault, key), "missing destination with recovery material")
        return "create"
    require(args.upgrade, "older copy requires backup and explicit upgrade")
    require(present(vault, key), "missing backup")
    with directory(vault, key) as store:
        verify_backup(store, root, name, current, False)
    return "upgrade"


def move(source, target, name):
    require(not present(target, name), "destination occupied")
    os.rename(name, name, src_dir_fd=source, dst_dir_fd=target)


def change(root, vault, target, name, data, action):
    if action == "create":
        create(root, name, data)
        return
    key = target + "-" + name
    current = payload(root, name)
    if action == "backup":
        os.mkdir(key, 0o700, dir_fd=vault)
        with directory(vault, key) as store:
            os.mkdir("saved", 0o700, dir_fd=store)
            with directory(store, "saved") as saved:
                create(saved, name, current)
            write(store, "before", identity(root, root, name))
            verify_backup(store, root, name, current, False)
        return
    with directory(vault, key) as store:
        restore = action == "restore"
        previous = verify_backup(store, root, name, current, restore)
        if restore:
            require(current == data, "changed destination")
        else:
            os.mkdir("next", 0o700, dir_fd=store)
            with directory(store, "next") as staged:
                create(staged, name, data)
                write(store, "installed", identity(root, staged, name))
        incoming, outgoing = ("original", "retired") if restore else ("next", "original")
        os.mkdir(outgoing, 0o700, dir_fd=store)
        with directory(store, incoming) as src, directory(store, outgoing) as kept:
            # Keep both trees even if the operation stops between the two renames.
            move(root, kept, name)
            require(payload(kept, name) == current, "destination changed during move")
            move(src, root, name)
        if not restore:
            os.rmdir("next", dir_fd=store)  # Our own empty staging directory only.
        require(payload(root, name) == (previous if restore else data), "recheck destination")


def run(args):
    names = selection(args.preset, args.roles)
    require(not args.loaded or (len(args.loaded) == 1 and args.operation == "check" and len(names) == 1),
            "compare a load observation for one role in check mode")
    require(not args.upgrade or args.operation == "copy", "upgrade applies only to copy")
    require(args.lab.is_absolute() and args.lab.name, "use an absolute disposable lab path")
    source = release(names)
    with exact_root(args.lab) as lab, ExitStack() as stack:
        require(set(os.listdir(lab)) == {*ROOTS, "vault"}, "expected user, project and vault only")
        dirs = {key: stack.enter_context(directory(lab, key)) for key in (*ROOTS, "vault")}
        require(len({(os.fstat(fd).st_dev, os.fstat(fd).st_ino) for fd in dirs.values()}) == 3,
                "aliased roots")
        root, vault = dirs[args.target], dirs["vault"]
        other = dirs["project" if args.target == "user" else "user"]
        for fd in root, other:
            conflicts(fd, names)
        actions = {}
        for name in names:
            print(args.lab / args.target / name, end=" ", flush=True)
            action = actions[name] = plan(root, other, vault, args, name, source[name])
            backup = args.lab / "vault" / (args.target + "-" + name)
            print(RELEASE, action, backup if action in ("upgrade", "restore", "backup") else "")
        if args.operation == "check":
            current = all(a == "current" for a in actions.values())
            if not args.loaded:
                print("Inventory only. Loaded procedure NOT_VERIFIED.")
                return int(not current)
            # Evidence is data. Never resolve or open the observed path.
            name = names[0]
            expected = [str(args.lab / args.target / name), ENTRIES[name], RULES]
            matched = current and args.loaded[0] == expected
            print("Supplied observation MATCH. Guidance only." if matched
                  else "Loaded procedure NOT_VERIFIED.")
            return int(not matched)
        if not args.preview:
            for name, action in actions.items():
                if action == "current":
                    continue
                print("starting", name, flush=True)
                require(plan(root, other, vault, args, name, source[name]) == action, "state changed")
                change(root, vault, args.target, name, source[name], action)
                print("completed", name, action, flush=True)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("lab", type=Path)
    parser.add_argument("operation", choices=("copy", "check", "backup", "restore"))
    parser.add_argument("target", choices=ROOTS)
    parser.add_argument("preset")
    parser.add_argument("roles", nargs="*")
    parser.add_argument("--preview", action="store_true", help="plan without writing")
    parser.add_argument("--upgrade", action="store_true", help="allow a backed-up M14 predecessor")
    parser.add_argument("--loaded", action="append", nargs=3, metavar=("DIRECTORY", "ENTRY_SHA256", "RULES_SHA256"),
                        help="compare one supplied observation, without discovering or loading a role")
    args = parser.parse_args(argv)
    try:
        return run(args)
    except (ValueError, OSError) as exc:
        message = str(exc) if type(exc) is ValueError else "check paths, links and file access"
        print("Stopped.", message, "Inspect both roots and vault before any recovery.")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
