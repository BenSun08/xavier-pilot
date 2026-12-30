"""Check one standalone role or preview and fill its missing repository reference."""
import argparse
from contextlib import contextmanager, ExitStack
import json
import os
from pathlib import Path
import re
import stat

from check_m1a import DOMAIN, LINK, require

ROLE = "xavier-feature-verification"
ESSENTIAL = ("xavier-pilot", "xavier-discovery", "xavier-planning", "xavier-implementation",
             ROLE, "xavier-review")
ROLES = ESSENTIAL + ("xavier-project-readiness", "xavier-onboarding", "xavier-debugging",
                     "xavier-walkthrough", "xavier-impact", "xavier-interrogate", "xavier-arena",
                     "xavier-eval", "xavier-delivery", "xavier-retrospective")
# Paths relative to software-engineering/ and the standalone role respectively.
SOURCE = Path("references/working-rules.md")
COPY = Path("references/working-rules.md")


@contextmanager
def directory(parent, name):
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    handle = os.open(name, flags, dir_fd=parent)
    try:
        yield handle
    finally:
        os.close(handle)


@contextmanager
def root_directory(path):
    path = Path(path)
    require(".." not in path.parts, "unexpected parent path")
    with ExitStack() as stack:
        handle = stack.enter_context(directory(None, path.anchor or "."))
        for part in path.parts[1 if path.anchor else 0:]:
            handle = stack.enter_context(directory(handle, part))
        yield handle


def present(parent, name):
    aliases = [item for item in os.listdir(parent) if item.casefold() == name.casefold()]
    require(not aliases or aliases == [name], "case conflict for " + name)
    return bool(aliases)


def contents(parent, name):
    require(present(parent, name), "missing " + name)
    info = os.stat(name, dir_fd=parent, follow_symlinks=False)
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, "linked or special file")
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(name, flags, dir_fd=parent), "rb") as stream:
        require(os.path.samestat(info, os.fstat(stream.fileno())), "changed file")
        return stream.read()


def inspect(role, name, source, *, fill=False, entry=None):
    require(set(os.listdir(role)) <= {"SKILL.md", COPY.parent.name}, "extra or misnamed role path")
    body = contents(role, "SKILL.md")
    require(entry is None or entry == body, "changed isolated entry")
    header = re.match(r'---\nname: ([a-z-]+)\ndescription: (".*")\n---\n', body.decode("utf-8"))
    require(header and header[1] == name, "incorrect role metadata")
    description = json.loads(header[2])
    require(description.strip() and len(description) <= 1024 and description.isprintable(),
            "invalid role description")
    for page, expected in ((body, [COPY.as_posix()]), (source, [])):
        markdown = page.decode("utf-8")
        require(LINK.findall(markdown) == expected and
                not set(markdown) & set("<>") and not set(LINK.sub("", markdown)) & set("[]"), "unexpected portable links")

    if not present(role, COPY.parent.name):
        if not fill:
            return "missing"
        os.mkdir(COPY.parent.name, dir_fd=role)
    with directory(role, COPY.parent.name) as refs:
        require(set(os.listdir(refs)) <= {COPY.name}, "extra or misnamed reference")
        if present(refs, COPY.name):
            require(contents(refs, COPY.name) == source, "changed copy, preserve and reconcile manually")
            return "unchanged"
        if not fill:
            return "missing"
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        with os.fdopen(os.open(COPY.name, flags, 0o644, dir_fd=refs), "wb") as stream:
            stream.write(source)
        require(contents(refs, COPY.name) == source, "incomplete copy")
        return "created"


def check(domain=DOMAIN, *, name=ROLE, isolated=None, fill=False):
    """Only the in-repository copy may be created. Isolated inspection never writes."""
    require(name in ROLES, "undeclared role")
    require(not (fill and isolated is not None), "read-only isolated check")
    with root_directory(domain) as root:
        require(present(root, SOURCE.parent.name), "missing source directory")
        with directory(root, SOURCE.parent.name) as refs:
            source = contents(refs, SOURCE.name)
            require(source.decode().strip(), "empty shared rules")
        require(present(root, "skills"), "missing skills")
        with directory(root, "skills") as skills:
            require(present(skills, name), "missing role")
            with directory(skills, name) as role:
                result = inspect(role, name, source, fill=fill)
                if isolated is not None:
                    require(result == "unchanged", "incomplete repository copy")
                    with root_directory(isolated.parent) as parent:
                        require(isolated.name == name and present(parent, name), "incorrect role name")
                        with directory(parent, name) as copy:
                            require(not os.path.samestat(os.fstat(role), os.fstat(copy)), "same role directory")
                            return inspect(copy, name, source, entry=contents(role, "SKILL.md"))
                return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--role", default=ROLE, choices=ROLES, help="repository role (default: verifier)")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--preview", action="store_true", help="show the declared mapping without writing")
    modes.add_argument("--sync-missing", action="store_true", help="create only the absent repository copy")
    args = parser.parse_args()
    try:
        state = check(name=args.role, fill=args.sync_missing)
    except (OSError, ValueError) as exc:
        print("Check failed.", str(exc) if isinstance(exc, ValueError) else "Check files and links.")
        return 2
    print(f"{SOURCE} -> skills/{args.role}/{COPY} ({state})")
    return int(state == "missing" and not args.preview)


if __name__ == "__main__":
    raise SystemExit(main())
