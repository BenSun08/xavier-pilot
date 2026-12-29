"""Compare a private M8 sheet with one reviewed host and its local evidence. Never launch it."""
from datetime import date, datetime, timezone
import hashlib
import os
from pathlib import Path
import re
import stat

from evidence import digest, record, require
from pilot import MAX_BYTES, parse, serialize
import readiness


VERSION = "m9-v1"
ROOT = Path(__file__).resolve().parents[1]
HEADER = ("version", "study_id", "synthetic", "record_id", "host_id", "client_sha256")
REVIEW = ("reviewer_id", "reviewed_on", "valid_through", "sections")


def private_folder(path):
    require(os.name == "posix" and hasattr(os, "O_NOFOLLOW"), "private inputs require POSIX file checks")
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode), "expected an ordinary private directory")
    resolved = path.resolve(strict=True)
    # An alternate capitalization can denote this same checkout on macOS.
    require(os.path.samestat(info, resolved.stat()) and
            not any(parent.samefile(ROOT) for parent in (resolved, *resolved.parents)),
            "use a dedicated private directory outside the project")
    require(info.st_uid == os.getuid() and not info.st_mode & 0o077, "use an owner-only directory")
    return resolved


def identity(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def inspect_path(path):
    try:
        return path.lstat()
    except FileNotFoundError:
        return None


def local_file(path, *, seen, metadata=False, client=False):
    """Read fixed names and the explicit client as data. Reject links and special files."""
    before = inspect_path(path)
    seen[path] = identity(before) if before else None
    if not before:
        return None
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "expected an unlinked regular file")
    limit = 1024 ** 3 if client else MAX_BYTES
    require(before.st_size <= limit, "oversized file")
    if client:
        require(before.st_size and os.access(path, os.X_OK), "expected a nonempty executable client")
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(path, flags), "rb") as stream:
        require(identity(os.fstat(stream.fileno())) == identity(before), "file changed before reading")
        if not client:
            raw = stream.read(limit + 1)
            require(len(raw) == before.st_size, "input changed while reading")
            if metadata:
                result = parse(raw.decode("utf-8"))
            else:
                text = raw.decode("utf-8-sig")
                present = any(ch.isprintable() and not ch.isspace() for ch in text)
                result = hashlib.sha256(raw).hexdigest() if present else None
        else:
            checksum = hashlib.sha256()
            remaining = before.st_size
            while remaining:
                block = stream.read(min(remaining, 1024 * 1024))
                require(block, "file truncated during review")
                checksum.update(block)
                remaining -= len(block)
            result = checksum.hexdigest()
        require(identity(os.fstat(stream.fileno())) == identity(before), "file changed during review")
    return result


def binding(header, name, proof):
    return digest(dict(header, section=name, proof=proof)) if proof else None


def template(header, proofs):
    sections = {k: dict(binding=binding(header, k, v), finding=None) for k, v in proofs.items()}
    return dict(header, reviewer_id=None, reviewed_on=None, valid_through=None, sections=sections)


def fingerprint(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value), "invalid fingerprint")


def validate(review, sections):
    record(review, HEADER + REVIEW)
    require(review["version"] == VERSION and type(review["synthetic"]) is bool, "invalid review header")
    for name in ("study_id", "record_id", "client_sha256"):
        fingerprint(review[name])
    readiness.label(review["host_id"])
    if review["reviewer_id"] is not None:
        readiness.label(review["reviewer_id"])
    rows = review["sections"]
    require(isinstance(rows, dict) and rows.keys() <= sections.keys(), "invalid review sections")
    for row in rows.values():
        require(isinstance(row, dict) and row.keys() <= {"binding", "finding"}, "invalid section")
        if row.get("binding") is not None:
            fingerprint(row["binding"])
        require(row.get("finding") in (None, "SUPPORTED", "CONTRADICTED", "INCONCLUSIVE"),
                "invalid finding")


def result(missing, conflicts):
    status = "BLOCKED" if conflicts else "NOT_VERIFIED" if missing else "MATCHED"
    return dict(status=status, missing=missing, conflicts=conflicts)


def scope(current, saved, today):
    missing, conflicts = [], []
    if not saved:
        missing.append("review")
    for key, value in current.items():
        if key == "synthetic" and current["record_id"] is None:
            continue
        if value is None:
            missing.append(key)
        elif saved and value != saved[key]:
            conflicts.append(key)
    if not saved.get("reviewer_id"):
        missing.append("reviewer_id")
    if not current["synthetic"] and not saved.get("synthetic"):
        for key in ("host_id", "reviewer_id"):
            if readiness.example_id(saved.get(key)) and key not in conflicts:
                conflicts.append(key)
    dates = {}
    for key in ("reviewed_on", "valid_through"):
        value = saved.get(key)
        if value is None:
            missing.append(key)
        else:
            require(isinstance(value, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value),
                    "use calendar dates in YYYY-MM-DD format")
            dates[key] = date.fromisoformat(value)
    if len(dates) == 2:
        require(dates["reviewed_on"] <= dates["valid_through"], "reversed review window")
    if dates.get("reviewed_on", today) > today:
        conflicts.append("reviewed_on")
    if dates.get("valid_through", today) < today:
        missing.append("current_review")
    return result(missing, conflicts)


def assess(m8, current, proofs, review, today):
    if review is not None:
        validate(review, m8["checks"])
    saved = review or {}
    header = {k: saved.get(k) for k in HEADER}
    checks = {"scope": scope(current, saved, today)}
    applicable = (checks["scope"]["status"] == "MATCHED"
                  and m8["checks"]["configuration"]["status"] == "SUPPLIED")
    for name, control in m8["checks"].items():
        missing, conflicts = list(control["missing"]), list(control["conflicts"])
        row = saved.get("sections", {}).get(name, {})
        if not proofs[name]:
            missing.append("proof")
        if not row.get("binding"):
            missing.append("proof_binding")
        elif proofs[name] and row["binding"] != binding(header, name, proofs[name]):
            conflicts.append("proof_binding")
        if row.get("finding") == "CONTRADICTED":
            conflicts.append("finding")
        elif row.get("finding") != "SUPPORTED":
            missing.append("finding")
        if not applicable and not missing and not conflicts:
            missing.append("current_scope")
        checks[name] = result(missing, conflicts)

    synthetic = m8["synthetic"] or saved.get("synthetic", False)
    states = {row["status"] for row in checks.values()}
    if "BLOCKED" in states:
        status = "BLOCKED"
    elif "NOT_VERIFIED" in states:
        status = "NOT_VERIFIED"
    else:
        status = "EXAMPLE_ONLY" if synthetic else "EVIDENCE_MATCHED"
    client = current["client_sha256"]
    client_status = "NOT_VERIFIED"
    if client and saved:
        client_status = "MATCHED" if client == saved["client_sha256"] else "BLOCKED"
    return dict(version=VERSION, study_id=m8["study_id"], synthetic=synthetic, as_of=today.isoformat(),
                status=status, client_status=client_status, m8_status=m8["status"], checks=checks,
                authorization=m8["authorization"], observations=m8["observations"], collection_allowed=False)


def brief(report):
    marker = "Synthetic " if report["synthetic"] else ""
    lines = [f'{marker}M9 {report["status"]} | Client bytes {report["client_status"]} '
             f'| M8 {report["m8_status"]}',
             "No participant runs. No additional spend, integrations or scheduling."]
    order = ("BLOCKED", "NOT_VERIFIED", "MATCHED")
    for name, row in sorted(report["checks"].items(), key=lambda pair: order.index(pair[1]["status"])):
        detail = ""
        if row["conflicts"]:
            detail += " | conflicts " + ", ".join(row["conflicts"])
        if row["missing"]:
            detail += " | missing " + ", ".join(row["missing"]) if len(row["missing"]) <= 5 else (
                " | " + readiness.GUIDANCE.get(name, "Identify one host, client and current private review."))
        lines.append(f'{name} | {row["status"]}{detail}')
    lines.append("Reopen the private evidence. A match grants no authority.")
    return "\n".join(lines)


def inspect(args):
    material = readiness.frozen()
    folder = private_folder(args.folder) if args.folder else None
    host = readiness.label(args.host[0]) if args.host else None
    require(folder or not (host or args.client or args.profile), "supply the private directory")
    seen = {folder: identity(folder.lstat())} if folder else {}
    client = local_file(args.client[0], seen=seen, client=True) if args.client else None
    sheet = local_file(folder / "readiness.json", seen=seen, metadata=True) if folder else None
    profile = args.profile[0] if args.profile else None
    m8 = readiness.assess(material, sheet if sheet is not None else readiness.template(material), profile)
    current = dict(version=VERSION, study_id=m8["study_id"], synthetic=m8["synthetic"],
                   record_id=m8["record_id"] if sheet is not None else None, host_id=host, client_sha256=client)
    proofs = {name: local_file(folder / (name + ".proof"), seen=seen) if folder else None
              for name in m8["checks"]}
    if args.action == "template":
        require(host and client and sheet, "need the host ID, client file and M8 sheet")
        output = template(current, proofs)
    else:
        review = local_file(folder / "review.json", seen=seen, metadata=True) if folder else None
        output = assess(m8, current, proofs, review, datetime.now(timezone.utc).date())
    # Catch edits and newly arrived proof while reading the other sections.
    for path, original in seen.items():
        now = inspect_path(path)
        require((identity(now) if now else None) == original, "inputs changed during review")
    return output


def main():
    parser = readiness.PrivateParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("template", "check"):
        blank = action == "template"
        command = sub.add_parser(action, allow_abbrev=False)
        command.add_argument("folder", type=Path, nargs=None if blank else "?")
        command.add_argument("--host", action="append", required=blank, help="opaque ID of this host")
        command.add_argument("--client", type=Path, action="append", required=blank,
                             help="client executable to fingerprint without starting it")
        if not blank:
            command.add_argument("--profile", action="append", nargs=3,
                                 metavar=("CLIENT", "BUILD", "INSTRUCTIONS"),
                                 help="independently observed current M8 profile IDs")
            command.add_argument("--brief", action="store_true")
    parser.set_defaults(profile=None, brief=False)
    args = parser.parse_args()
    try:
        require(all(not arg or len(arg) == 1 for arg in (args.host, args.client, args.profile)),
                "use each identity option once")
        output = inspect(args)
        print(brief(output) if args.brief else serialize(output))
        return int(output.get("status") in ("BLOCKED", "NOT_VERIFIED"))
    except OSError:
        parser.exit(2, "Cannot read private inputs. Check the directory and file access.\n")
    except (ValueError, RecursionError) as error:
        parser.exit(2, f"Invalid qualification evidence: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
