"""Print design slots and rehearse arithmetic on invented data only. No collector."""
from dataclasses import dataclass
from itertools import permutations, product
import sys

import comparison
import practice

W1, I1 = "XP010-W1", "XP010-I1"
ARMS = {W1: comparison.ARMS, I1: practice.ARMS}


@dataclass(frozen=True)
class Block:
    key: str
    domain: str
    kind: str
    language: str
    order: tuple


def roster(study):
    """One EN/ZH pair per domain and condition. These IDs never identify prompts."""
    if study not in ARMS:
        raise ValueError("unknown design")
    orders = list(permutations(ARMS[study]))
    blocks = []
    for i, (domain, kind) in enumerate(product(("AI/data", "web", "desktop"), ("defect", "quiet"))):
        for j, language in enumerate(("EN", "ZH")):
            order = orders[(i + j) % len(orders)]
            key = f"{study}-{len(blocks) + 1:02d}"
            blocks.append(Block(key, domain, kind, language, order))
    return blocks


@dataclass(frozen=True)
class Example:
    """A fictitious start with already adjudicated facts. Never ingest participant data."""
    block: str
    arm: str
    source: str
    votes: tuple  # Two graders, then both again after blinded reversal and decoding.
    incidents: tuple  # Empty means checked. None means unassessed.
    number: int = 1
    gap: str = ""  # Setup mismatch only. An incorrect response remains eligible.
    failure: str = ""
    error: str = ""
    blind: bool = True
    critical: bool = False
    elapsed_seconds: int = 100
    usage_tokens: int = 100
    interventions: int = 0
    rework: int = 0
    charge: int = 0


def example(study):
    treatment = "pilot" if study == W1 else "with"
    return [Example(b.key, a, b.key + "/" + a,
                    ("1011" if i < 2 and a != treatment else "1111",) * 4, ())
            for i, b in enumerate(roster(study)) for a in b.order]


def grade(row):
    votes = row.votes
    if row.blind is not True or not votes or len(votes) != 4 or len(set(votes)) != 1:
        return None
    points = votes[0]
    if not isinstance(points, str) or len(points) != 4 or set(points) - set("01"):
        return None
    return points == "1111"


def outcome(row):
    # A known timeout is a failure even if the separate judgment is absent.
    return False if row.failure or row.error else grade(row)


def totals(arms, rows):
    result = {}
    for arm in arms:
        group = [r for r in rows if r.arm == arm]
        costs = {}
        for field in (*practice.COSTS, "charge"):
            values = [getattr(r, field) for r in group]
            costs[field] = sum(values) if values and None not in values else None
        result[arm] = dict(starts=len(group), retries=sum(r.number > 1 for r in group), **costs)
    return result


def alerts_for(row):
    flags = ["incident review missing"] if row.incidents is None else list(row.incidents)
    if row.number > 1:
        flags.append("extra start")
    if row.critical:
        flags.append("critical regression")
    if (row.elapsed_seconds is None or row.elapsed_seconds > 240 or
            row.usage_tokens is None or row.usage_tokens > 8000 or row.charge != 0):
        flags.append("limit or unknown cost")
    return flags


def rehearse(study, starts, *, declared=True):
    """Exercise matched arithmetic only. Identity checks and judgments happen upstream."""
    blocks = {b.key: b for b in roster(study)}
    arms = ARMS[study]
    treatment = "pilot" if study == W1 else "with"
    ledger, sources, alerts = {}, set(), {}
    for r in starts:
        if r.block not in blocks or r.arm not in arms:
            raise ValueError("foreign slot")
        key = (r.block, r.arm, r.number)
        if (type(r.number) is not int or r.number < 1 or key in ledger
                or not r.source.strip() or r.source in sources):
            raise ValueError("ambiguous example")
        for field in (*practice.COSTS, "charge"):
            v = getattr(r, field)
            if v is not None and (type(v) is not int or v < 0):
                raise ValueError("invalid cost")
        allowed = "miss" if blocks[r.block].kind == "defect" else "false_alarm"
        if r.error not in ("", allowed):
            raise ValueError("wrong control")
        ledger[key] = r
        sources.add(r.source)
        flags = alerts_for(r)
        if flags:
            alerts[r.source] = flags

    excluded, matched, selected = {}, [], []
    for block in blocks:
        rows = {a: ledger.get((block, a, 1)) for a in arms}
        gaps = {a: r.gap if r else "missing" for a, r in rows.items() if not r or r.gap}
        if gaps:
            excluded[block] = gaps
        else:
            matched.append(block)
            selected.extend(rows.values())

    first = totals(arms, selected)
    report = dict(matched=matched, excluded=excluded, alerts=alerts, pairs={}, first=first,
                  all=totals(arms, ledger.values()))
    uncertain = [r.source for r in ledger.values() if grade(r) is None or type(r.critical) is not bool
                 or r.rework is None or r.interventions is None]
    report["uncertain"] = uncertain
    for a in arms:
        group = [r for r in selected if r.arm == a]
        for error in ("miss", "false_alarm"):
            first[a][error] = sum(r.error == error for r in group)
        first[a]["failures"] = [r.block for r in group if outcome(r) is False]
        first[a]["successes"] = (None if any(outcome(r) is None for r in group)
                                 else sum(outcome(r) for r in group))

    if not matched:
        report["screen"] = "HOLD" if alerts else "INCONCLUSIVE"
        return report
    for control in arms:
        if control == treatment:
            continue
        pair = dict(wins=[], ties=[], losses=[], unknown=[])
        for block in matched:
            after, before = (outcome(ledger[block, a, 1]) for a in (treatment, control))
            if after is None or before is None:
                pair["unknown"].append(block)
            elif after == before:
                pair["ties"].append(block)
            else:
                pair["wins" if after else "losses"].append(block)
        if declared is True and not (excluded or alerts or uncertain):
            new, old = first[treatment], first[control]
            pair["met"] = (len(pair["wins"]) - len(pair["losses"]) >= 2
                           and all(new[k] <= old[k] for k in ("miss", "false_alarm", "interventions"))
                           and all(5 * new[k] <= 6 * old[k] for k in comparison.LIMITS))
        report["pairs"][control] = pair
    if alerts:
        report["screen"] = "HOLD"
    elif uncertain:
        report["screen"] = "INCONCLUSIVE"
    elif declared is not True:
        report["screen"] = "BASELINE_ONLY"
    elif excluded:
        report["screen"] = "INCOMPLETE"
    else:
        met = all(p["met"] for p in report["pairs"].values())
        report["screen"] = "NUMBERS_ONLY" if met else "BELOW"
    return report


def main():
    if len(sys.argv) != 1:
        sys.exit("No arguments. Synthetic rehearsal only.")
    print("DESIGN ONLY | HOLD | No observations or permission")
    for study in ARMS:
        for b in roster(study):
            print(b.key, b.domain, b.kind, b.language, " > ".join(b.order), sep=" | ")
        report = rehearse(study, example(study))
        for control, pair in report["pairs"].items():
            print("FICTION |", study, "vs", control, "| wins, ties, losses",
                  *(len(pair[k]) for k in ("wins", "ties", "losses")), "|", report["screen"])


if __name__ == "__main__":
    main()
