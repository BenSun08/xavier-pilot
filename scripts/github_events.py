"""Normalize saved GitHub payloads. Never forward event prose, ref names or URLs."""
from evidence import handoff, repo, require, revision, target


LABELS = {
    "ai-investigate": ("investigate", "Find a minimal reproduction and separate facts from hypotheses."),
    "ai-plan": ("plan", "Recover current acceptance criteria and plan the smallest reversible change."),
    "ai-review": ("review", "Inspect the affected code and cite concrete defects and regressions."),
    "ai-verify": ("verify", "Reconcile required criteria with evidence for the named revision."),
    "ai-explain": ("explain", "Trace one example through the relevant functions and tests."),
}
PR_ACTIONS = ("opened", "synchronize", "reopened", "ready_for_review")


def obj(value):
    require(isinstance(value, dict), "missing or invalid event object")
    return value


def number(value):
    require(type(value) is int and value > 0, "expected a positive integer identifier")
    return value


def matches_run(data, source):
    """A nested observation may repeat its parents' identity, but cannot override it."""
    for key in ("repository", "head_repository"):
        if key in data and (not data[key] or repo(obj(data[key]).get("full_name")) != source["repository"]):
            return False
    return (all(revision(data[key]) == source["revision"]
                for key in ("head_sha", "tested_sha", "revision") if key in data)
            and ("run_id" not in data or number(data["run_id"]) == source["run"])
            and ("run_attempt" not in data or number(data["run_attempt"]) == source["attempt"]))


def job_evidence(page, source, gaps):
    items = obj(page).get("jobs")
    total = page.get("total_count")
    require(isinstance(items, list) and type(total) is int and total >= len(items), "invalid jobs page")
    if total > len(items):
        gaps.append("Partial jobs page")
    if not matches_run(page, source):
        return "Jobs page does not match the repository, run, attempt or revision"
    failed, successful, excluded, seen = [], [], [], set()
    for job in items:
        job_id = number(obj(job).get("id"))
        require(job_id not in seen, "duplicate job")
        seen.add(job_id)
        require("run_id" in job and "head_sha" in job, "missing job provenance")
        if not matches_run(job, source):
            return "Job does not match the repository, run, attempt or revision"
        if "run_attempt" not in job:
            gaps.append(f"Job {job_id} has no attempt identifier and was excluded")
            excluded.append({"id": job_id, "reason": "missing attempt"})
            continue
        require(job.get("status", "completed") == "completed", "inconsistent job status")
        steps = job.get("steps", [])
        require(isinstance(steps, list), "invalid steps")
        seen_steps, failed_steps, unknown_steps = set(), [], []
        for step in steps:
            index = number(obj(step).get("number"))
            if (not matches_run(step, source) or number(step.get("job_id", job_id)) != job_id
                    or any(step.get(key, job.get(key)) != job.get(key) for key in ("platform", "check"))):
                return "Step does not match its job or run"
            require(index not in seen_steps, "duplicate step")
            seen_steps.add(index)
            require(step.get("status", "completed") == "completed", "inconsistent step status")
            if step.get("conclusion") == "failure":
                failed_steps.append(index)
            elif step.get("conclusion") not in ("success", "skipped"):
                unknown_steps.append(index)
        if job.get("conclusion") == "success" and failed_steps:
            return "Successful job contains a failing step"
        if unknown_steps and (not failed_steps or min(unknown_steps) < min(failed_steps)):
            index = min(unknown_steps)
            gaps.append(f"Job {job_id} excluded because step {index} has no reliable outcome")
            excluded.append({"id": job_id, "reason": "unknown step outcome", "step": index})
        elif job.get("conclusion") == "success":
            successful.append(job_id)
        elif job.get("conclusion") == "failure":
            if not failed_steps:
                gaps.append(f"No failing step identified for job {job_id}")
            failed.append({"id": job_id, "steps": sorted(failed_steps)})
        else:
            gaps.append(f"Job {job_id} has no conclusive success or failure")
            excluded.append({"id": job_id, "reason": "inconclusive job"})
    if not failed:
        gaps.append("No matching failed job identified")
    source.update(failed_jobs=failed, successful_jobs=successful, excluded_jobs=excluded)
    return None


def event(kind, payload, context, jobs=None):
    scope = target(context)
    require(kind in ("issues", "workflow_run", "pull_request"), "unsupported event")
    require(jobs is None or kind == "workflow_run", "jobs require a workflow_run")
    source = {"event": kind, "repository": repo(obj(payload.get("repository")).get("full_name")),
              "revision": None}
    action = payload.get("action")
    require(isinstance(action, str) and action, "missing action")
    gaps = []

    def result(route, status, step):
        return handoff(route, scope, status, step, gaps=gaps, source=source)

    def block(reason):
        gaps.append(reason)
        return result("triage", "BLOCKED", "Confirm the source, target and scope independently.")

    def ignore():
        return result("none", "IGNORED", "No matching read-only trigger.")

    if source["repository"] != scope["repository"]:
        return block("Repository mismatch")
    keys = {"issue", "workflow_run", "pull_request"} & payload.keys()
    if keys != {"issue" if kind == "issues" else kind}:
        return block("Conflicting or missing event identity")
    if kind == "issues":
        if action != "labeled":
            return ignore()
        issue = obj(payload.get("issue"))
        source["issue"] = number(issue.get("number"))
        if ("issue" in context and number(context["issue"]) != source["issue"] or
                "number" in payload and number(payload["number"]) != source["issue"]):
            return block("Issue number mismatch")
        for item in (payload, issue):
            if "repository" in item and repo(obj(item["repository"]).get("full_name")) != scope["repository"]:
                return block("Reported issue repository differs from the target")
            for field in ("head_sha", "revision", "tested_sha"):
                if field in item and revision(item[field]) != scope["revision"]:
                    return block("Reported issue revision differs from the target")
        if issue.get("state") != "open" or "pull_request" in issue:
            return ignore()
        label = obj(payload.get("label")).get("name")
        require(isinstance(label, str), "missing label")
        if label == "ai-implement":
            return block("A label does not authorize implementation")
        if label not in LABELS:
            return ignore()
        if "labels" in issue:
            labels = issue["labels"]
            require(isinstance(labels, list), "invalid issue labels")
            names = [obj(entry).get("name") for entry in labels]
            require(all(isinstance(name, str) for name in names), "invalid label name")
            if [name for name in names if name.startswith("ai-")] != [label]:
                return block("Conflicting or stale issue labels")
        gaps.append("Issue has no tested revision. Reproduction is unverified.")
        route, step = LABELS[label]
        return result(route, "REVIEW", step)

    if kind == "pull_request":
        if action not in PR_ACTIONS:
            return ignore()
        pr = obj(payload.get("pull_request"))
        source["pr"] = number(pr.get("number"))
        if (number(payload.get("number")) != source["pr"] or
                "pr" in context and number(context["pr"]) != source["pr"]):
            return block("PR number mismatch")
        if pr.get("state") != "open" or pr.get("draft") is not False or pr.get("merged", False) is not False:
            return ignore()
        if pr.get("closed_at") is not None or pr.get("merged_at") is not None:
            return block("Open PR has a closing or merge timestamp")
        head, base = obj(pr.get("head")), obj(pr.get("base"))
        source.update(revision=revision(head.get("sha")), base=revision(base.get("sha")))
        for ref in (head, base):
            if not ref.get("repo") or repo(obj(ref["repo"]).get("full_name")) != scope["repository"]:
                return block("Unknown or cross-repository pull request")
        for item in (payload, pr):
            for key in ("repository", "head_repository", "base_repository"):
                if key in item and (not item[key] or repo(obj(item[key]).get("full_name")) != scope["repository"]):
                    return block("PR repository mismatch")
            if any(revision(item[key]) != source["revision"]
                   for key in ("head_sha", "revision", "after", "tested_sha") if key in item):
                return block("Conflicting PR head")
            if "base_sha" in item and revision(item["base_sha"]) != source["base"]:
                return block("Conflicting PR base")
        if source["revision"] != scope["revision"] or "snapshot" in scope or context.get("changes"):
            return block("PR head differs from the target or local snapshot")
        if "base" in context and revision(context["base"]) != source["base"]:
            return block("PR base differs from the independent target")
        if "pr" not in context or "base" not in context:
            gaps.append("Routing only. Supply an independent PR number, base and worktree for follow-up.")
        return result("review", "REVIEW", "Inspect the exact base and head, tests and review findings.")

    if action != "completed":
        return ignore()
    run = obj(payload.get("workflow_run"))
    require(run.get("status") == "completed", "inconsistent workflow status")
    source.update(run=number(run.get("id")), attempt=number(run.get("run_attempt")),
                  revision=revision(run.get("head_sha")))
    if ("run" in context and number(context["run"]) != source["run"] or
            "attempt" in context and number(context["attempt"]) != source["attempt"]):
        return block("Run or attempt differs from the independent target")
    if source["revision"] != scope["revision"] or "snapshot" in scope:
        return block("Run head differs from the target or local snapshot")
    if not run.get("head_repository"):
        return block("Workflow head repository is unknown")
    if not matches_run(run, source) or not matches_run(payload, source):
        return block("Workflow repository, revision or attempt conflict")
    require(isinstance(run.get("conclusion"), str) and run["conclusion"], "missing run conclusion")
    if run["conclusion"] != "failure":
        return ignore()
    if jobs is None:
        gaps.append("No job evidence supplied")
    else:
        mismatch = job_evidence(jobs, source, gaps)
        if mismatch:
            return block(mismatch)
    gaps.append("Root cause unverified. Inspect this attempt's first meaningful failure.")
    return result("diagnose", "REVIEW", "Compare failing and successful jobs, then propose a regression test.")
