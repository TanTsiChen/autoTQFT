"""task_ledger: the append-only machine-readable task ledger (pre-ledger TaskStateRecord).

STATUS.md has owned coordination "until a structured task ledger exists"; this is that ledger's
minimal, migratable form (the TaskStateRecord name is registered in docs/CORE_MODEL.md section 4;
the checkpoint convention in PROJECT_CONTINUITY.md "Lightweight resumable checkpoint").  STATUS.md
and docs/ROADMAP.md remain the human views; a divergence is reconciled there, and at the ledger
genesis these events replay into the ADR 0003 store like every other record class.

The file `tasks/ledger.jsonl` is APPEND-ONLY (enforced by the repo's PreToolUse guard hook:
writes go through this CLI, never hand edits).  Maintenance rules are STATUS.md's, mechanized:
task ids are stable and never reused; states are queued / in_progress / blocked / done /
superseded; `done` requires evidence; `blocked` requires the blocker; `superseded` requires its
successor or reason; nothing is ever deleted.

Commands:
  python task_ledger.py add <task_id> <title> [--state S] [--depends a,b] [--note N] [--evidence E]
  python task_ledger.py set <task_id> <state> [--evidence E] [--note N] [--successor T]
  python task_ledger.py note <task_id> <note>
  python task_ledger.py show [--all]           current fold (open tasks; --all includes closed)
  python task_ledger.py validate               exit 0 iff the event log is well-formed
"""
import argparse
import fcntl
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
# AUTOTQFT_LEDGER_DIR is a TEST-ONLY override: trial drivers set it to the
# gitignored test_trials/ so test tasks never touch the canonical ledger.
LEDGER = os.path.join(
    os.environ.get("AUTOTQFT_LEDGER_DIR", "").strip()
    or os.path.join(os.path.dirname(_HERE), "tasks"), "ledger.jsonl")
STATES = ("queued", "in_progress", "blocked", "done", "superseded")
OPEN_STATES = ("in_progress", "blocked", "queued")


def _events():
    if not os.path.exists(LEDGER):
        return []
    out = []
    for i, line in enumerate(open(LEDGER), 1):
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except ValueError:
            raise SystemExit("ledger line %d is not valid JSON" % i)
    return out


def _fold(events):
    tasks = {}
    for ev in events:
        t = ev["task"]
        if ev["event"] == "create":
            tasks[t] = {"task": t, "title": ev["title"], "state": ev["state"],
                        "depends_on": ev.get("depends_on", []), "notes": [], "evidence": []}
            if ev.get("note"):
                tasks[t]["notes"].append(ev["note"])
            if ev.get("evidence"):
                tasks[t]["evidence"].append(ev["evidence"])
        elif ev["event"] == "state":
            tasks[t]["state"] = ev["state"]
            if ev.get("evidence"):
                tasks[t]["evidence"].append(ev["evidence"])
            if ev.get("note"):
                tasks[t]["notes"].append(ev["note"])
            if ev.get("successor"):
                tasks[t]["successor"] = ev["successor"]
        elif ev["event"] == "note":
            tasks[t]["notes"].append(ev["note"])
    return tasks


def _append(ev):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    # exclusive lock across read-seq + write so concurrent sessions cannot duplicate seq
    with open(LEDGER, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        events = _events()
        ev["seq"] = (events[-1]["seq"] + 1) if events else 1
        fh.write(json.dumps(ev, sort_keys=True) + "\n")
        fh.flush()
        fcntl.flock(fh, fcntl.LOCK_UN)
    return ev


def cmd_add(a):
    tasks = _fold(_events())
    if a.task_id in tasks:
        raise SystemExit("task id %r already exists (ids are never reused; use `set` or a "
                         "successor id)" % a.task_id)
    if a.state not in OPEN_STATES:
        raise SystemExit("a task is created open (%s); terminal states go through `set` with "
                         "their required evidence/successor" % (OPEN_STATES,))
    if a.state == "blocked" and not a.note:
        raise SystemExit("`blocked` requires --note (the blocker and its removal condition)")
    ev = {"event": "create", "task": a.task_id, "title": a.title, "state": a.state,
          "depends_on": [d for d in (a.depends or "").split(",") if d]}
    if a.note:
        ev["note"] = a.note
    if a.evidence:
        ev["evidence"] = a.evidence
    print(json.dumps(_append(ev), sort_keys=True))


def cmd_set(a):
    tasks = _fold(_events())
    if a.task_id not in tasks:
        raise SystemExit("unknown task %r (create it first)" % a.task_id)
    if a.state not in STATES:
        raise SystemExit("state must be one of %s" % (STATES,))
    if a.state == "done" and not a.evidence:
        raise SystemExit("`done` requires --evidence (completion evidence, STATUS.md rule)")
    if a.state == "blocked" and not a.note:
        raise SystemExit("`blocked` requires --note (the blocker and its removal condition)")
    if a.state == "superseded" and not (a.successor or a.note):
        raise SystemExit("`superseded` requires --successor or --note (STATUS.md rule)")
    ev = {"event": "state", "task": a.task_id, "state": a.state}
    for k in ("evidence", "note", "successor"):
        v = getattr(a, k)
        if v:
            ev[k] = v
    print(json.dumps(_append(ev), sort_keys=True))


def cmd_note(a):
    tasks = _fold(_events())
    if a.task_id not in tasks:
        raise SystemExit("unknown task %r" % a.task_id)
    print(json.dumps(_append({"event": "note", "task": a.task_id, "note": a.note}), sort_keys=True))


def cmd_show(a):
    tasks = _fold(_events())
    order = {s: i for i, s in enumerate(OPEN_STATES + ("done", "superseded"))}
    rows = sorted(tasks.values(), key=lambda t: (order[t["state"]], t["task"]))
    for t in rows:
        if not a.all and t["state"] not in OPEN_STATES:
            continue
        dep = (" deps=" + ",".join(t["depends_on"])) if t["depends_on"] else ""
        print("%-12s %-12s %s%s" % (t["task"], t["state"], t["title"], dep))
        if t["notes"]:
            print("             note: %s" % t["notes"][-1])


def cmd_validate(a):
    events = _events()
    seen = set()
    for i, ev in enumerate(events):
        if ev.get("seq") != i + 1:
            raise SystemExit("FAIL: seq %s at position %d (must be contiguous from 1)"
                             % (ev.get("seq"), i + 1))
        kind = ev.get("event")
        if kind == "create":
            if ev["task"] in seen:
                raise SystemExit("FAIL: duplicate create for %r" % ev["task"])
            if ev.get("state") not in OPEN_STATES:
                raise SystemExit("FAIL: create for %r must be an open state %s"
                                 % (ev["task"], OPEN_STATES))
            seen.add(ev["task"])
        elif kind in ("state", "note"):
            if ev["task"] not in seen:
                raise SystemExit("FAIL: %s for unknown task %r" % (kind, ev["task"]))
            if kind == "state":
                if ev.get("state") not in STATES:
                    raise SystemExit("FAIL: bad state for %r" % ev["task"])
                if ev["state"] == "done" and not ev.get("evidence"):
                    raise SystemExit("FAIL: done without evidence for %r" % ev["task"])
        else:
            raise SystemExit("FAIL: unknown event kind %r at seq %d" % (kind, i + 1))
    tasks = _fold(events)
    print("task_ledger=PASS events=%d tasks=%d open=%d"
          % (len(events), len(tasks),
             sum(1 for t in tasks.values() if t["state"] in OPEN_STATES)))


def main():
    ap = argparse.ArgumentParser(description="append-only task ledger")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add"); p.add_argument("task_id"); p.add_argument("title")
    p.add_argument("--state", default="queued"); p.add_argument("--depends")
    p.add_argument("--note"); p.add_argument("--evidence"); p.set_defaults(fn=cmd_add)
    p = sub.add_parser("set"); p.add_argument("task_id"); p.add_argument("state")
    p.add_argument("--evidence"); p.add_argument("--note"); p.add_argument("--successor")
    p.set_defaults(fn=cmd_set)
    p = sub.add_parser("note"); p.add_argument("task_id"); p.add_argument("note")
    p.set_defaults(fn=cmd_note)
    p = sub.add_parser("show"); p.add_argument("--all", action="store_true")
    p.set_defaults(fn=cmd_show)
    p = sub.add_parser("validate"); p.set_defaults(fn=cmd_validate)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
