"""Read-only checks for this package's deliberately small Markdown subset."""
import json
from pathlib import Path
import re

DOMAIN = Path(__file__).resolve().parents[1] / "software-engineering"
PACKAGE = Path("skills/xavier-engineering")
REF = Path("references/recovery.md")
LINK = re.compile(r"\[[^\[\]\n]+\]\(([^()\s]+)\)")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def regular(root, path):
    for part in [path, *path.parents]:
        require(not part.is_symlink(), f"symlink {part}")
        if part == root:
            break
    require(path.is_relative_to(root) and path.is_file(), f"missing {path}")
    return path.read_bytes()


def links(root, page, portable=True):
    body = regular(root, page).decode()
    # Reject reference-style, HTML and ambiguous syntax in distributed Markdown.
    if portable:
        require(not re.search(r"[\[\]<>]", LINK.sub("", body)), f"unsupported markup {page}")
    targets = LINK.findall(body)
    for raw in targets:
        require(re.fullmatch(r"[A-Za-z0-9_./-]+", raw), f"unsupported link {raw}")
        path = page.parent / raw
        require(not Path(raw).is_absolute() and (not portable or ".." not in Path(raw).parts),
                f"escape {raw}")
        require(path.resolve().is_relative_to(root.resolve()), f"escape {raw}")
        require(path.is_file(), f"broken link {raw}")
        regular(root, path)
        require(path.name in {p.name for p in path.parent.iterdir()}, f"broken case {raw}")
    return targets


def check(domain=DOMAIN):
    skill = domain / PACKAGE
    require(skill.name in {p.name for p in skill.parent.iterdir()}, "missing exact package name")
    source = regular(domain, domain / "workflows/recovery.md")
    entry = skill / "SKILL.md"
    body = regular(domain, entry).decode()
    copy = regular(domain, skill / REF)
    require(source == copy, "workflow copy drift")
    allowed = {entry, skill / REF, skill / REF.parent}
    for path in sorted(skill.rglob("*")):
        require(path in allowed, f"extra package path {path}")
    header = re.match(r'---\nname: ([a-z-]+)\ndescription: (".*")\n---\n', body)
    require(header and header[1] == skill.name, "invalid metadata")
    description = json.loads(header[2])
    require(description.strip() and len(description) <= 1024 and description.isprintable(),
            "invalid description metadata")
    require(str(REF) in links(skill, entry), "missing route link")
    links(skill, skill / REF)
    links(domain, domain / "workflows/recovery.md")


if __name__ == "__main__":
    check()
    for page in ["README.md", "playbook/resume.md", "evals/cases.md", "evals/trials.md"]:
        links(DOMAIN.parent, DOMAIN / page, portable=False)
    print("M1-A metadata, local links, containment and workflow copy OK")
