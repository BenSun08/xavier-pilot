"""Extract a small, typed set of observations. Never copy event prose into guidance."""
import re

from evidence import identifier, record, require, revision, text
from github_events import number

PLATFORMS = {"windows": "Windows", "macos": "macOS", "linux": "Linux", None: "unknown platform"}
ERRORS = ("ModuleNotFoundError", "ImportError", "FileNotFoundError", "PermissionError",
          "KeyError", "AttributeError", "IndexError", "NameError",
          "AssertionError", "TypeError", "ValueError", "RuntimeError", "OSError", "SyntaxError")
TIMESTAMP = re.compile(r"^\s*\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z\s")
ERROR = re.compile(r"(" + "|".join(ERRORS) + r")(?::.*)?")
EXCEPTION_LINE = re.compile(r"[\w.]*(?:Error|Exception(?:Group)?|Stop(?:Async)?Iteration|"
                            r"KeyboardInterrupt|SystemExit|GeneratorExit)(?::.*)?", re.ASCII)
TRACE_EXCEPTION = re.compile(r"(?:(?:\w+|<locals>)\.)*[^\W\d]\w*(?::.*)?")
CHAIN_BOUNDARIES = {
    "During handling of the above exception, another exception occurred:",
    "The above exception was the direct cause of the following exception:",
}
MODULE = re.compile(r"ModuleNotFoundError: No module named '([a-zA-Z_]\w{0,79})'", re.ASCII)
FRAME = re.compile(r'File "([^"]+)", line ([1-9][0-9]*)(?:, in .*)?')
LOCATION = re.compile(r"(?:[\w.-]+/)*[\w.-]+\.[A-Za-z0-9]+#L[1-9][0-9]{0,8}", re.ASCII)
NEGATION = re.compile(r"\b(?:no|not|never|without|fixed|resolved|doesn't|won't)\b", re.I)
NO_REPRODUCTION = {"", "missing", "none", "unknown", "n/a", "unavailable", "not provided",
                   "no steps", "cannot reproduce", "can't reproduce", "not reproducible"}


def location(value):
    """A display-only relative locator, never an instruction to open a path."""
    return (isinstance(value, str) and len(value) <= 180 and LOCATION.fullmatch(value)
            and not set(value.split("/")) & {".", ".."})


def issue_report(issue):
    # Recognize a narrow vocabulary. For other prose keep the source pointer and abstain.
    title = issue.get("title") or ""
    body = issue.get("body") or ""
    require(isinstance(title, str) and isinstance(body, str), "invalid issue text")
    report = dict(symptom=None, expected=None, reproduction=False, code=None, test=None)
    if not NEGATION.search(title) and re.search(r"\b(crash\w*|closes|exits)\b", title, re.I):
        if re.search(r"\bimport(?:ing)?\b", title, re.I):
            report["symptom"] = "import"
        elif re.search(r"\b(startup|launch)\b", title, re.I):
            report["symptom"] = "startup"
    seen = set()
    for line in body.splitlines():
        key, sep, value = line.partition(":")
        key, value = key.strip().lower(), value.strip()
        if not sep or key not in ("expected", "reproduction", "code", "test"):
            continue
        require(key not in seen, "ambiguous issue fields")
        seen.add(key)
        if key == "expected" and not NEGATION.search(value) and re.search(r"\b(stays?|remains?) open\b", value, re.I):
            report[key] = "stay-open"
        elif key == "reproduction":
            report[key] = value.lower().rstrip(".") not in NO_REPRODUCTION
        elif key in ("code", "test") and location(value):
            report[key] = value
    return report


def first_failure(lines):
    """Line numbers are one-based within the saved step log. Skip wrapper failures."""
    require(isinstance(lines, list), "step log must be an array of lines")
    failure, frame = None, None
    trace_indent = None
    for index, line in enumerate(lines, 1):
        require(isinstance(line, str) and "\n" not in line and "\r" not in line, "invalid log line")
        raw = TIMESTAMP.sub("", line).expandtabs(4)
        indent = len(raw) - len(raw.lstrip())
        line = raw.strip().removeprefix("##[error]").strip()
        if line.startswith("Traceback ("):
            trace_indent = indent
            frame = None
        trace = FRAME.fullmatch(line)
        if trace:
            if trace_indent is None:
                trace_indent = max(0, indent - 2)
            ref = f"{trace[1]}#L{trace[2]}"
            frame = ref if location(ref) else None
        # Source is indented relative to the traceback, which may itself be indented by CI.
        elif (trace_indent is not None and indent >= trace_indent + 4
              and not raw.lstrip().startswith("##[error]")):
            continue
        match = ERROR.fullmatch(line)
        if failure is None and match:
            module = MODULE.fullmatch(line)
            failure = dict(line=index, error=match[1], module=module[1] if module else None,
                           frame=frame, downstream=[])
        elif failure is None and (line in CHAIN_BOUNDARIES or EXCEPTION_LINE.fullmatch(line)
                                  or (trace_indent is not None and TRACE_EXCEPTION.fullmatch(line))):
            # A later recognized error cannot explain an earlier unsupported one.
            return None
        elif failure and (EXCEPTION_LINE.fullmatch(line) or line.startswith("Process completed with exit code")):
            failure["downstream"].append(index)
    return failure


def job_report(job, steps):
    """Only inspect the earliest failed step of each job, even if its log is missing."""
    platform = job.get("platform")
    require(platform is None or isinstance(platform, str), "invalid platform")
    ordered = sorted(steps, key=lambda s: s["number"])
    failed = next((s for s in ordered if s.get("conclusion") == "failure"), None)
    return dict(id=job["id"], platform=platform if platform in PLATFORMS else None,
                check=identifier(job["check"]) if "check" in job else None,
                tested_sha=revision(job["tested_sha"]) if "tested_sha" in job else None,
                passed_steps=[s["number"] for s in ordered if s.get("conclusion") == "success"],
                failure=first_failure(failed.get("log", [])) if failed else None)


def check(key, expected, observation, method, evidence, result="PASS", environment="snapshot"):
    return dict(id=key, environment=environment, expected=expected, observation=observation,
                method=method, evidence=evidence, source="external", result=result)


def finding(observation, evidence, uncertainty):
    return dict(observation=observation, evidence=evidence, uncertainty=uncertainty)


def investigation(source):
    report = record(source["report"], ["symptom", "expected", "reproduction", "code", "test"])
    require(report["symptom"] in (None, "import", "startup") and report["expected"] in (None, "stay-open")
            and type(report["reproduction"]) is bool, "invalid issue observations")
    refs = [report[k] for k in ("code", "test") if report[k] is not None]
    require(all(location(ref) for ref in refs), "invalid reported source locator")
    symptom = (f"Reported crash during {report['symptom']}" if report["symptom"] else
               "Reported symptom needs interpretation")
    expected = ("expected the application to stay open" if report["expected"] else
                "expected behavior needs confirmation")
    reproduction = ("Reproduction field present, usable steps unconfirmed" if report["reproduction"] else
                    "Missing reproduction")
    leads = ", ".join(refs) or "No code or test locator supplied"
    checks = [
        check("report", "Identify the symptom and expectation", f"{symptom}, {expected}.",
              "Inspect title and Expected field", "payload.issue.title and payload.issue.body",
              "PASS" if report["symptom"] and report["expected"] else "NOT_VERIFIED"),
        check("references", "Identify code or test leads", leads, "Inspect Code and Test fields",
              "payload.issue.body", "PASS" if refs else "NOT_VERIFIED"),
        check("reproduction", "Corroborate on the affected build", reproduction,
              "Inspect Reproduction field for independent evidence", "payload.issue.body", "NOT_VERIFIED"),
    ]
    facts = [finding(f"Issue #{source['issue']} · {symptom}, {expected}.",
                     f"payload.issue.title and body. {leads}.",
                     f"{reproduction}. No tested revision or independent confirmation.")]
    step = ("Check the reproduction field for usable steps and a matching saved trace." if report["reproduction"] else
            "Look for a minimal failing input, exact steps and build ID in the supplied evidence.")
    return checks, facts, step


def validate_job(job, sha):
    record(job, ["id", "platform", "check", "tested_sha", "passed_steps", "failure"])
    number(job["id"])
    require(job["platform"] in tuple(PLATFORMS), "invalid platform")
    if job["check"] is not None:
        identifier(job["check"])
    require(job["tested_sha"] in (None, sha), "tested revision mismatch")
    passed = job["passed_steps"]
    require(isinstance(passed, list) and [number(n) for n in passed] == sorted(set(passed)),
            "invalid successful steps")
    failure = job["failure"]
    if failure is not None:
        record(failure, ["line", "error", "module", "frame", "downstream"])
        require(failure["error"] in ERRORS, "unknown error")
        if failure["module"] is not None:
            require(failure["error"] == "ModuleNotFoundError" and
                    re.fullmatch(r"[a-zA-Z_]\w{0,79}", text(failure["module"], "module"), re.ASCII),
                    "invalid module")
        require(failure["frame"] is None or location(failure["frame"]), "invalid frame")
        line = number(failure["line"])
        require(isinstance(failure["downstream"], list), "invalid downstream lines")
        for later in failure["downstream"]:
            require(number(later) > line, "inconsistent log order")
            line = later


def coverage(source, by_id):
    excluded, count = source["excluded_jobs"], source["total_count"]
    require(isinstance(excluded, list) and count >= len(by_id) + len(excluded), "invalid exclusions")
    seen = set(by_id)
    parts = [f"{len(by_id)} of {count} jobs matched" if count else "No job evidence"]
    for item in excluded:
        record(item, ["id", "reason"], ["step"])
        require(number(item["id"]) not in seen, "duplicate excluded job")
        seen.add(item["id"])
        reason = item["reason"]
        if reason == "unknown step outcome":
            reason = f"step {number(item.get('step'))} has no reliable outcome"
        else:
            require("step" not in item and reason in ("missing attempt", "inconclusive job"),
                    "invalid exclusion reason")
        parts.append(f"Job {item['id']} excluded ({reason})")
    if len(seen) < count:
        parts.append("Partial jobs page")
    if not source["failed_jobs"]:
        parts.append("No matching failed job")
    return check("coverage", "Match the complete jobs page including a failed job", ". ".join(parts),
                 "Compare count, run, attempt and SHA", "payload.workflow_run and jobs.total_count",
                 "PASS" if len(parts) == 1 else "NOT_VERIFIED")


def peer_summary(job, step, peers, fallback):
    """Show one comparable peer if available. Keep all IDs in the record."""
    matched = peers.get((job["check"], step))
    peer = matched or fallback
    label = f"{PLATFORMS[peer['platform']]} job {peer['id']} passed"
    if matched:
        return f"Comparable peer · {label} ({job['check']})."
    reason = "insufficient matching evidence"
    if job["check"] and peer["check"] and job["check"] != peer["check"]:
        reason = f"{peer['check']} vs {job['check']}"
    return f"{label}, not comparable ({reason})."


def diagnosis(source):
    jobs = source["jobs"]
    require(isinstance(jobs, list) and type(source["total_count"]) is int
            and source["total_count"] >= len(jobs), "invalid job coverage")
    for job in jobs:
        validate_job(job, source["revision"])
    by_id = {j["id"]: j for j in jobs}
    failed, successful = source["failed_jobs"], source["successful_jobs"]
    require(isinstance(failed, list) and isinstance(successful, list), "invalid job groups")
    ids = [number(i) for i in successful]
    for item in failed:
        record(item, ["id", "steps"])
        ids.append(number(item["id"]))
    require(len(ids) == len(by_id) == len(jobs) and set(ids) == set(by_id), "inconsistent job IDs")
    require(all(by_id[i]["failure"] is None for i in successful), "contradictory successful job")
    run = f"run {source['run']}, attempt {source['attempt']}"
    checks = [coverage(source, by_id)]
    peers = {}
    for peer_id in successful:
        peer = by_id[peer_id]
        if peer["platform"] and peer["tested_sha"] and peer["check"]:
            for index in peer["passed_steps"]:
                peers.setdefault((peer["check"], index), peer)
    facts, missing, modules = [], False, False
    for item in failed:
        job = by_id[item["id"]]
        steps = item["steps"]
        require(isinstance(steps, list) and [number(n) for n in steps] == sorted(set(steps))
                and not set(steps) & set(job["passed_steps"]), "invalid failed steps")
        platform, failure = PLATFORMS[job["platform"]], job["failure"]
        header = f"{platform} job {job['id']}, step {steps[0] if steps else 'unknown'}"
        evidence = f"{run}, {header}"
        observation = "First failed step log missing or inconclusive"
        if failure:
            require(steps, "failure without a step")
            observation = failure["error"]
            if failure["module"]:
                observation += f" for {failure['module']}"
                modules = True
            evidence += f", log#L{failure['line']}"
            if failure["frame"]:
                evidence += f" at {failure['frame']}"
        gaps = []
        if not job["tested_sha"]:
            gaps.append("missing tested SHA")
        if not job["platform"]:
            gaps.append("missing platform")
        if not steps:
            gaps.append("missing failed step")
        missing |= bool(gaps) or not failure
        if gaps:
            observation += " (" + ", ".join(gaps) + ")"
        checks.append(check(f"job-{job['id']}", "Locate the first failure for the tested platform",
                            observation, "Inspect the earliest failed step in line order", evidence,
                            "PASS" if failure and not gaps else "NOT_VERIFIED", job["platform"] or "unknown"))
        caveats = []
        if failure and failure["downstream"]:
            caveats.append("Possible downstream errors on lines " +
                           ", ".join(map(str, failure["downstream"])) + ".")
        if successful:
            caveats.append(peer_summary(job, None if gaps else steps[0], peers, by_id[successful[0]]))
        if failure and failure["module"]:
            caveats.append("Hypotheses include an omitted module or a different runtime search path.")
        caveats.append("Root cause unverified.")
        facts.append(finding(f"{header} · {observation}.", evidence, " ".join(caveats)))
    if not facts:
        facts.append(finding("Failed build with no matched failed job.", f"{run}, payload.workflow_run",
                             "First failed step and root cause unknown."))
    if missing or checks[0]["result"] != "PASS":
        step = "Locate the full matching jobs page, tested SHA and earliest failed step log for this attempt."
    elif modules:
        step = "Compare the packaged file list and runtime search path with the failing import."
    else:
        step = "Compare the first error with its source and a matching passing check before assigning cause."
    return checks, facts, step
