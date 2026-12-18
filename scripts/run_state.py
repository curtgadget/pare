#!/usr/bin/env python3
"""Local Pare run ledger. No network calls, dispatch, merge, or release actions.

Run with --help for init, validate, save, reconcile and handoff commands.
Updates require the revision you read and use an exclusive lock + atomic replace.
"""
import argparse
import copy
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


IMPLEMENTATION = ("not_started", "building", "verified", "dropped")


def validate_capabilities(phase, label):
    """Check declared requirements against recorded evidence. Never probe a target."""
    release = phase["release"]
    if "capabilities" not in release and "deploys_on_merge" not in release:
        return []  # Ordinary phases and existing schema 1 records.
    capabilities = release.get("capabilities")
    require(isinstance(capabilities, list) and capabilities, f"{label}: expected nonempty release.capabilities")
    require(type(release.get("deploys_on_merge")) is bool, f"{label}: specify deploys_on_merge")
    names = set()
    missing = []
    for item in capabilities:
        require(isinstance(item, dict), f"{label}: invalid capability")
        name = item.get("name")
        require(isinstance(name, str) and name.strip() and name not in names,
                f"{label}: each capability needs a unique name")
        names.add(name)
        scope = {"target": release["target"], "name": name,
                 "identity": item.get("identity"), "artifact": item.get("artifact")}
        require(all(isinstance(value, str) for value in scope.values()),
                f"{label}: {name} needs an identity and artifact")
        kind = item.get("artifact_kind", "commit")
        require(kind in ("commit", "build"), f"{label}: invalid artifact_kind for {name}")
        proof = item.get("evidence")
        if proof is None:
            missing.append(name)
            continue
        require(isinstance(proof, dict) and type(proof.get("verified")) is bool
                and isinstance(proof.get("ref"), str) and proof["ref"].strip(),
                f"{label}: {name} evidence needs a verified boolean and reference")
        matches = all(value.strip() and proof.get(key) == value for key, value in scope.items())
        if kind == "commit" and release["status"] != "released":
            # A save can update the tested commit without going through reconcile.
            matches = matches and scope["artifact"] == phase["checks"].get("commit")
            if phase.get("pr"):
                matches = matches and scope["artifact"] == phase["pr"]["head"]
        if not proof["verified"] or proof.get("artifact_kind", "commit") != kind or not matches:
            missing.append(name)

    # A merge observed on the host is a fact even if it bypassed a hold.
    merging = release["deploys_on_merge"] and phase["merge"]["status"] == "eligible"
    if release["status"] in ("ready", "released") or merging:
        require(not missing, f"{label}: missing matching target evidence for {', '.join(missing)}")
    if merging:
        require(release["status"] == "ready", f"{label}: automatic deployment requires release readiness")
    return missing


def preserve_requirements(current, candidate):
    """Allow filling unknowns and rotating artifacts, but keep the approved scope."""
    releases = {p["id"]: p["release"] for p in candidate["phases"]}
    for phase in current["phases"]:
        prior = phase["release"]
        if "capabilities" not in prior:
            continue
        updated = releases.get(phase["id"], {})
        items = {item["name"]: item for item in updated.get("capabilities", [])}

        def unchanged(condition, field):
            require(condition, f"phase {phase['id']}: changing {field} needs a revised plan")

        unchanged(not prior["deploys_on_merge"] or updated.get("deploys_on_merge"), "deploys_on_merge")
        if prior["target"].strip():
            unchanged(updated.get("target") == prior["target"], "release target")
        for item in prior["capabilities"]:
            name = item["name"]
            unchanged(name in items, f"requirement {name}")
            new = items[name]
            if item["identity"].strip():
                unchanged(new["identity"] == item["identity"], f"{name} identity")
            unchanged(new.get("artifact_kind", "commit") == item.get("artifact_kind", "commit"),
                      f"{name} artifact_kind")


def validate(data):
    require(isinstance(data, dict), "state must be an object")
    require(data.get("schema_version") == 1, "unsupported schema_version")
    require(type(data.get("revision")) is int and data["revision"] >= 0, "invalid revision")
    for key in ("run_id", "repository", "base_ref", "plan_sha256"):
        require(isinstance(data.get(key), str) and data[key].strip(), f"missing {key}")
    require(len(data["plan_sha256"]) == 64, "invalid plan_sha256")
    require(data.get("build_model") is None or isinstance(data["build_model"], str), "invalid build_model")
    phases = data.get("phases")
    require(isinstance(phases, list) and phases, "phases must be a nonempty list")
    ids = [p.get("id") for p in phases if isinstance(p, dict)]
    require(len(ids) == len(phases) and all(type(i) is int and i > 0 for i in ids)
            and len(set(ids)) == len(ids), "phase ids must be unique positive integers")
    dropped = {p["id"] for p in phases if p.get("implementation") == "dropped"}
    for p in phases:
        label = f"phase {p['id']}"
        deps = p.get("depends_on")
        require(isinstance(deps, list) and all(d in ids and d < p["id"] for d in deps), f"{label}: invalid dependencies")
        require(p.get("implementation") in IMPLEMENTATION, f"{label}: invalid implementation")
        if p["implementation"] == "dropped":
            require(isinstance(p.get("dropped_reason"), str) and p["dropped_reason"].strip(),
                    f"{label}: dropped phase needs a dropped_reason")
        else:
            require(p.get("dropped_reason") is None, f"{label}: dropped_reason set on a phase that is not dropped")
            lost = sorted(set(deps) & dropped)
            require(not lost, f"{label}: depends on dropped phase {', '.join(map(str, lost))}; "
                              "remove the dependency or drop this phase too")
        require(p.get("review") in ("not_open", "draft", "ready", "approved"), f"{label}: invalid review")
        for gate, states in (("merge", ("unknown", "held", "eligible", "merged")),
                             ("release", ("unknown", "held", "ready", "released"))):
            value = p.get(gate)
            require(isinstance(value, dict) and value.get("status") in states, f"{label}: invalid {gate}")
            require(isinstance(value.get("reason"), str), f"{label}: {gate} needs a reason")
            if value["status"] != "unknown":
                require(value["reason"].strip(), f"{label}: {gate} needs evidence or a reason")
        require(isinstance(p["release"].get("target"), str), f"{label}: missing release target")
        if p["implementation"] == "dropped":
            require(p["merge"]["status"] in ("unknown", "held"), f"{label}: a dropped phase cannot be eligible or merged")
            require(p["release"]["status"] in ("unknown", "held"), f"{label}: a dropped phase cannot be ready or released")
        checks = p.get("checks")
        require(isinstance(checks, dict), f"{label}: missing checks")
        for key in ("passed", "pending"):
            require(isinstance(checks.get(key), list) and all(isinstance(x, str) for x in checks[key]), f"{label}: invalid checks.{key}")
        if p["implementation"] == "verified":
            require(bool(checks.get("commit")), f"{label}: verification needs a commit")
        handoff = p.get("handoff")
        require(isinstance(handoff, dict) and handoff.get("status") in ("none", "dispatching", "started"), f"{label}: invalid handoff")
        if handoff["status"] != "none":
            require(bool(handoff.get("authorization")), f"{label}: handoff needs user authorization reference")
            require(all(isinstance(handoff.get(k), str) and handoff[k].strip()
                        for k in ("attempt_id", "requested_at", "target_host", "target_path")),
                    f"{label}: handoff needs attempt_id, requested_at, target_host and target_path")
        if handoff["status"] == "started":
            require(isinstance(p.get("chat"), dict) and bool(p["chat"].get("id")), f"{label}: started handoff needs chat id")
        pr = p.get("pr")
        if pr is not None:
            require(isinstance(pr, dict) and pr.get("state") in ("open", "closed", "merged"), f"{label}: invalid PR")
            require(all(isinstance(pr.get(k), str) and pr[k] for k in ("url", "head")), f"{label}: PR needs URL and head")
            require(type(pr.get("draft")) is bool, f"{label}: PR needs draft boolean")
            if pr["state"] == "merged":
                require(bool(pr.get("merge_commit")), f"{label}: merged PR needs merge commit")
        if p["merge"]["status"] == "merged":
            require(pr is not None and pr["state"] == "merged", f"{label}: merged gate needs observed merged PR")
        validate_capabilities(p, label)
    for key in ("decisions", "monitoring"):
        require(isinstance(data.get(key), list), f"{key} must be a list")
    return data


def write(path, data, expected=None):
    path = Path(path)
    validate(data)
    lock = path.with_suffix(path.suffix + ".lock")
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError(f"another writer holds {lock}; inspect before retrying") from None
    tmp = None
    try:
        os.close(fd)
        if expected is None:
            require(not path.exists(), "state already exists; read it before updating")
        else:
            current = validate(load(path))
            require(current["revision"] == expected, "stale revision; reread and reconcile before saving")
            require(data["run_id"] == current["run_id"], "cannot replace a different run")
            if current["plan_sha256"] == data["plan_sha256"]:
                preserve_requirements(current, data)
            else:
                require(data["plan_sha256"] == digest(path.parent / "plan.md"),
                        "changed plan hash must match the revised plan")
        saved = copy.deepcopy(data)
        saved["revision"] = 0 if expected is None else expected + 1
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
            tmp = Path(f.name)
            json.dump(saved, f, indent=2, ensure_ascii=False)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        return saved
    finally:
        if tmp and tmp.exists():
            tmp.unlink()
        lock.unlink()


def initialize(plan, phases, repository, base_ref, model):
    require(phases > 0, "phases must be positive")
    return {"schema_version": 1, "revision": 0, "run_id": plan.parent.name,
            "repository": repository, "base_ref": base_ref, "plan_sha256": digest(plan),
            "plan_commit": None, "build_model": model, "decisions": [], "monitoring": [],
            "phases": [{"id": n, "depends_on": [] if n == 1 else [n - 1],
                        "implementation": "not_started", "review": "not_open",
                        "branch": None, "worktree": None, "chat": None, "pr": None,
                        "observed_at": None,
                        "handoff": {"status": "none", "authorization": None},
                        "merge": {"status": "unknown", "reason": ""},
                        "release": {"status": "unknown", "target": "", "reason": ""},
                        "checks": {"commit": None, "passed": [], "pending": []}}
                       for n in range(1, phases + 1)]}


def deployment_warning(phase):
    release = phase["release"]
    if (phase["merge"]["status"] != "merged" or not release.get("deploys_on_merge")
            or release["status"] in ("ready", "released")):
        return ""
    label = f"Phase {phase['id']}"
    missing = validate_capabilities(phase, label)
    detail = ("Missing evidence for " + ", ".join(missing) + ".") if missing else release["reason"]
    target = release["target"] or "target unknown"
    return f"{label} merged without confirmed release readiness ({target}). {detail} Check the rollout."


def reconcile(data, observations):
    """Apply freshly retrieved PR facts. Never infer authorization or release state."""
    result = copy.deepcopy(validate(data))
    require(isinstance(observations, dict) and isinstance(observations.get("observed_at"), str)
            and observations["observed_at"], "observations need observed_at")
    require(isinstance(observations.get("phases"), list), "observations need phases")
    stamp = datetime.fromisoformat(observations["observed_at"].replace("Z", "+00:00"))
    require(stamp.tzinfo is not None, "observed_at needs a timezone")
    seen = set()
    for observed in observations["phases"]:
        require(isinstance(observed, dict), "invalid phase observation")
        phase = next((p for p in result["phases"] if p["id"] == observed.get("id")), None)
        require(phase is not None and phase["id"] not in seen, "unknown or duplicate observed phase")
        seen.add(phase["id"])
        if phase["observed_at"]:
            require(stamp >= datetime.fromisoformat(phase["observed_at"].replace("Z", "+00:00")), "observation older than saved facts")
        pr = observed.get("pr")
        require(isinstance(pr, dict), "observation needs a PR")
        old = phase["pr"]
        require(old is None or old["url"] == pr.get("url"), "PR identity changed; reconcile explicitly with save")
        head_changed = old is not None and old["head"] != pr.get("head")
        phase["pr"] = copy.deepcopy(pr)
        phase["observed_at"] = observations["observed_at"]
        if phase["implementation"] == "dropped":
            # History only: a shared PR may merge without the dropped work in it.
            continue
        if pr.get("draft"):
            phase["review"] = "draft"
        elif head_changed or phase["review"] != "approved":
            phase["review"] = "ready"
        tested_commit = phase["checks"]["commit"]
        if head_changed or (tested_commit and tested_commit != pr.get("head")):
            phase["implementation"] = "building"
            pending = phase["checks"]["pending"][:]
            reminder = "Revalidate changed PR head; previous evidence is in version history."
            if reminder not in pending:
                pending.append(reminder)
            phase["checks"] = {"commit": None, "passed": [], "pending": pending}
            if phase["merge"]["status"] == "eligible":
                phase["merge"] = {"status": "unknown", "reason": "PR head changed; recheck eligibility."}
            if phase["release"]["status"] == "ready":
                phase["release"]["status"] = "unknown"
                phase["release"]["reason"] = "PR head changed; recheck release readiness."
            # Keep evidence for separately versioned artifacts and historical releases.
            if phase["release"]["status"] != "released":
                for item in phase["release"].get("capabilities", []):
                    if item.get("artifact_kind", "commit") == "commit" and item["artifact"] != pr.get("head"):
                        item["artifact"] = ""
                        item.pop("evidence", None)
        if pr.get("state") == "merged":
            if phase["merge"]["status"] != "merged" or old.get("merge_commit") != pr.get("merge_commit"):
                phase["merge"] = {"status": "merged", "reason": f"Observed merged PR: {pr['url']}"}
                warning = deployment_warning(phase)
                if warning:
                    phase["merge"]["reason"] += ". " + warning
        elif pr.get("state") == "closed":
            phase["merge"] = {"status": "held", "reason": "PR closed without merge; determine the replacement or cancellation."}
        elif phase["merge"]["status"] == "merged":
            phase["merge"] = {"status": "unknown", "reason": "Observed PR conflicts with saved merge status."}
    return validate(result)


def handoff_release(data, phase):
    release = phase["release"]
    summary = f"{release['status']} ({release['target'] or 'not recorded'})."
    for other in data["phases"]:
        warning = deployment_warning(other)
        if warning:
            summary += " " + warning
    return summary


def handoff(data, state_path, phase_id):
    validate(data)
    plan = state_path.resolve().parent / "plan.md"
    error = "plan missing or changed; reconcile and refresh its hash first"
    require(plan.is_file(), error)
    approved_plan = plan.read_bytes()
    require(hashlib.sha256(approved_plan).hexdigest() == data["plan_sha256"], error)
    # Read only the first two nonblank lines after the title. A Finish
    # example in a later section is not a decision.
    header = (row for row in approved_plan.splitlines() if row.strip())
    next(header, None)
    finish = ""
    if next(header, b"").startswith(b"Brief: "):
        line = next(header, b"")
        if line.startswith(b"Finish: ") and line.removeprefix(b"Finish: ").strip():
            finish = line.decode("utf-8") + "\n"
    phase = next((p for p in data["phases"] if p["id"] == phase_id), None)
    require(phase is not None, "unknown phase")
    require(phase["implementation"] != "dropped", f"phase {phase_id} was dropped: {phase.get('dropped_reason')}")
    require(phase["handoff"]["status"] == "none" and phase["chat"] is None,
            "handoff already started or dispatch uncertain; inspect the existing chat before retrying")
    require(phase["implementation"] == "not_started", "phase already has work; resume it instead")
    deps = [p for p in data["phases"] if p["id"] in phase["depends_on"]]
    require(all(p["merge"]["status"] == "merged" for p in deps), "predecessor not merged; reconcile or obtain an explicit shipping change")
    for dep in deps:
        require(bool(dep["observed_at"]), "predecessor merge needs a fresh observation")
    model = data["build_model"] or "inherit current model (name it before dispatch)"
    base = deps[-1]["pr"]["merge_commit"] if deps else data["base_ref"]
    return (f"Build phase {phase_id} of {plan}.\n"
            f"{finish}"
            f"Read {state_path.resolve()} and reconcile live PR facts first; plan SHA-256 {data['plan_sha256']}. "
            f"Repository: {data['repository']}; base: {data['base_ref']} including {base}.\n"
            f"Build model: {model}. Confirm this exact plan is accessible in the target checkout; "
            f"plan commit: {data.get('plan_commit') or 'local only—transfer the run files before starting'}.\n"
            f"Build only. Merge: {phase['merge']['status']} ({phase['merge']['reason'] or 'not evaluated'}). "
            f"Release: {handoff_release(data, phase)} "
            "Read the ledger for monitoring ownership and scoped user decisions; creation does not authorize merging or release.")


def is_closed(run_dir):
    brief = run_dir / "brief.md"
    if not brief.exists():
        return False
    return any(line.strip() == "## Outcome" for line in brief.read_text(encoding="utf-8").splitlines())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("state", type=Path)
    init.add_argument("--phases", type=int, required=True)
    init.add_argument("--repository", required=True)
    init.add_argument("--base-ref", default="main")
    init.add_argument("--build-model")
    for name in ("validate", "save", "reconcile", "handoff"):
        p = sub.add_parser(name)
        p.add_argument("state", type=Path)
        if name in ("save", "reconcile"):
            p.add_argument("input", type=Path)
            p.add_argument("--expected-revision", type=int, required=True)
        if name == "save":
            p.add_argument("--refresh-plan", action="store_true")
        if name == "handoff":
            p.add_argument("--phase", type=int, required=True)
            p.add_argument("--page", type=Path, help="also write page data for build_page.py")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            data = initialize(args.state.parent / "plan.md", args.phases, args.repository, args.base_ref, args.build_model)
            result = write(args.state, data)
        else:
            data = validate(load(args.state))
            if args.command == "validate":
                plan_path = args.state.parent / "plan.md"
                if plan_path.exists():
                    require(digest(plan_path) == data["plan_sha256"], "plan changed; reconcile its decisions before refreshing hash")
                    print(f"valid {data['run_id']} revision {data['revision']}")
                elif is_closed(args.state.parent):
                    print(f"valid {data['run_id']} revision {data['revision']} (closed)")
                else:
                    require(False, f"missing {plan_path} on an open run")
                return 0
            if args.command == "handoff":
                prompt = handoff(data, args.state, args.phase)
                if args.page:
                    phase = next(p for p in data["phases"] if p["id"] == args.phase)
                    page = {"title": data["run_id"], "handoff": {
                        "phase": args.phase, "plan": str(args.state.resolve().parent / "plan.md"),
                        "prompt": prompt, "model": data["build_model"] or "current model (confirm before starting)",
                        "merge": phase["merge"]["status"] + " — " + (phase["merge"]["reason"] or "not evaluated"),
                        "release": handoff_release(data, phase)}}
                    args.page.parent.mkdir(parents=True, exist_ok=True)
                    args.page.write_text(json.dumps(page, indent=2) + "\n", encoding="utf-8")
                print(prompt)
                return 0
            result = load(args.input) if args.command == "save" else reconcile(data, load(args.input))
            if args.command == "save" and not args.refresh_plan:
                require(result["plan_sha256"] == data["plan_sha256"], "use --refresh-plan to change the plan hash")
            if args.command == "save" and args.refresh_plan:
                current_hash = digest(args.state.parent / "plan.md")
                if data["plan_sha256"] != current_hash or result["plan_sha256"] != current_hash:
                    result["plan_commit"] = None
                result["plan_sha256"] = current_hash
            result = write(args.state, result, args.expected_revision)
        print(f"saved {args.state} revision {result['revision']}")
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
