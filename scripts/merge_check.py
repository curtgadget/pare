#!/usr/bin/env python3
"""Check fresh host observations for Pare's home session. See shared/handing-on.md.

Read one JSON object from stdin. No network, storage or side effects. Only
the caller can verify observations, consent and uninterrupted ownership.
"""
import json
import re
import sys


IDENTITY = ("repo", "pr", "target", "head")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def commit(value):
    return (isinstance(value, str) and value.strip("0") != ""
            and re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", value) is not None)


def phases(ids):
    return (isinstance(ids, list) and all(type(i) is int and i >= 0 for i in ids)
            and len(ids) == len(set(ids)))


def inspect_pr(live):
    """Return precisely the scope to show and compare at the next decision."""
    for key in ("repo", "target", "method"):
        require(isinstance(live.get(key), str) and live[key].strip(), f"missing {key}")
    require(type(live.get("deploys")) is bool, "unknown deployment")
    if live["deploys"]:
        require(isinstance(live.get("destination"), str) and live["destination"].strip(),
                "unknown deployment target")
    require(type(live.get("pr")) is int and live["pr"] > 0, "missing PR number")
    require(commit(live.get("head")) and commit(live.get("merge_base")), "need full commits")
    require(phases(live.get("phases")), "unknown next phases")
    require(live.get("state") != "merged", "already merged, follow Recheck in shared/handing-on.md")
    require(live.get("state") == "open" and live.get("draft") is False, "closed or draft")
    for key in ("mergeable", "head_guard", "approvals", "holds_clear"):
        require(live.get(key) is True, f"unconfirmed: {key}")
    require(live.get("review") in ("complete", "off", "skipped"), "review unresolved")

    checks = live.get("checks")
    if checks == "none":
        mode = "no-checks"
    else:
        require(isinstance(checks, dict) and checks, "unknown checks")
        for name, state in checks.items():
            require(name.strip() and state in ("passed", "running"), "check failed or uncertain")
        mode = "wait" if "running" in checks.values() else "now"
    scope = {k: live[k] for k in (*IDENTITY, "merge_base", "method", "deploys", "review")}
    scope["phases"] = live["phases"].copy()
    if live["deploys"]:
        scope["destination"] = live["destination"]
    return {"mode": mode, "scope": scope, "checks": [] if checks == "none" else sorted(checks)}


def decide(request):
    live = request["live"]
    step = request["step"]
    if step == "offer":
        return inspect_pr(live)

    require(request.get("active") is True, "approval absent or interrupted")
    offer = request["offer"]
    scope = offer["scope"]
    if step == "confirm":
        require(all(type(live[k]) is type(scope[k]) and live[k] == scope[k] for k in IDENTITY),
                "different PR, target or head")
        require(live["state"] == "merged" and commit(live["merge_commit"]), "merge unconfirmed")
        require(phases(scope["phases"]) and phases(live["ready"]), "unknown phase readiness")
        return {"handoff": [i for i in scope["phases"] if i in live["ready"]]}

    require(step == "recheck", "unknown step")
    current = inspect_pr(live)
    require(current["scope"] == scope, "offer changed")
    require(offer["mode"] in ("wait", "now", "no-checks"), "unknown offer")
    require(isinstance(offer["checks"], list)
            and bool(offer["checks"]) == (offer["mode"] != "no-checks"), "invalid check list")
    require((offer["mode"] == "no-checks") == (current["mode"] == "no-checks"),
            "check configuration changed")
    require(set(offer["checks"]) <= set(current["checks"]), "missing check")
    if current["mode"] == "wait":
        require(offer["mode"] == "wait", "immediate offer cannot wait")
        # Retain every check seen, including jobs that start after approval.
        return current
    return {"repo": scope["repo"], "pr": scope["pr"], "method": scope["method"],
            "expected_head": scope["head"]}


def unique_fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate field")
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(decide(json.load(sys.stdin, object_pairs_hook=unique_fields))))
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        sys.exit(f"Stop: {error}")
