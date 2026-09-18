"""dashboard: the read-only status view (the dashboard center).

A REFERENCE-BACKED VIEW in the PROJECT_CONTINUITY sense: it renders derived state, states what
it covers, and points every panel at its canonical file -- it never writes inside the canonical
trees (output goes to .autotqft/, gitignored) and never issues a verdict of its own.  Honest
degradation everywhere: a collector that cannot run reports UNAVAILABLE (never green, never
red) with the command that would repair it -- the no-verdict-collapse rule applied to a view.

Panels (each names its source): NO-LEAK coverage (prototype/coverage_audit.py -- the hero
number is the leak count), execution (tasks/ledger.jsonl + tasks/checkpoint.json), agent
lane (proposals/ agent-run@v1 manifests + ledger agent-run/HUMAN-GATE notes), KB
(kb/ counts, events tail, registry rule-set), released L0 canon
(rings/category_l0_canon_v1.json plus its bound rank files), repo (git).

Commands:
  python3 scripts/dashboard.py build            write .autotqft/dashboard.html (static snapshot)
  python3 scripts/dashboard.py serve [--port N] live view on 127.0.0.1 (default port 8642)
  python3 scripts/dashboard.py json             state JSON to stdout (scripting / tests)

Maintenance: one collector function per panel feeding ONE state dict; ONE client-side render
function consumes it (snapshot inlines the state, serve refetches /api/state).  Adding a panel
= one collector + one render block.
"""
import argparse
import http.server
import json
import os
import subprocess
import sys
import tempfile
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_HERE)
PROTOTYPE = os.path.join(ROOT, "prototype")
if PROTOTYPE not in sys.path:
    sys.path.insert(0, PROTOTYPE)

import category_l0_release as L0_CANON

OUT_DIR = os.path.join(ROOT, ".autotqft")
PY = sys.executable or "python"


def _git(*args):
    try:
        p = subprocess.run(["git", *args], capture_output=True, text=True, cwd=ROOT, timeout=10)
        return p.stdout.strip() if p.returncode == 0 else None
    except OSError:
        return None


def collect_repo():
    dirty = _git("status", "--porcelain")
    unpushed = _git("rev-list", "--count", "@{u}..HEAD")
    return {"branch": _git("branch", "--show-current"),
            "head": _git("rev-parse", "--short", "HEAD"),
            "subject": _git("log", "-1", "--format=%s"),
            "dirty_files": len(dirty.splitlines()) if dirty is not None else None,
            "unpushed": None if unpushed is None else int(unpushed)}


def collect_coverage():
    """NO-LEAK accounting and completion of the explicitly audited sets."""
    try:
        # A failed invocation must never inherit an earlier successful report.
        with tempfile.TemporaryDirectory(prefix="autotqft-coverage-") as work:
            tmp = os.path.join(work, "coverage.json")
            proc = subprocess.run(
                [PY, os.path.join("prototype", "coverage_audit.py"), "--json", tmp],
                capture_output=True, text=True, cwd=ROOT, timeout=120)
            # The audit returns 1 for a completed report with accounting leaks.
            if proc.returncode not in (0, 1) or not os.path.isfile(tmp):
                why = (proc.stderr or proc.stdout).strip().splitlines()[-1:]
                return {"status": "UNAVAILABLE", "why": why[0] if why else "no current report",
                        "repair": "python3 prototype/coverage_audit.py"}
            with open(tmp) as handle:
                doc = json.load(handle)
        if not isinstance(doc, dict):
            raise ValueError("coverage report must be an object")
        accounting_green = doc.get("accounting_green", doc["green"])
        return {
            "status": "GREEN" if accounting_green else "RED",
            "leaks_total": doc["leaks_total"],
            "deferred_total": doc.get(
                "deferred_total", sum(row["deferred"] for row in doc["sets"])),
            "audited_scope_complete": bool(
                doc.get("audited_scope_complete", False)),
            "sets": doc["sets"],
            "invariant": doc["invariant"],
        }
    except (subprocess.TimeoutExpired, OSError, ValueError, KeyError, TypeError) as exc:
        return {"status": "UNAVAILABLE", "why": exc.__class__.__name__,
                "repair": "python3 prototype/coverage_audit.py"}


def collect_ledger():
    sys.path.insert(0, _HERE)
    import task_ledger                                     # the ledger CLI owns fold semantics
    try:
        tasks = task_ledger._fold(task_ledger._events())
    except SystemExit as exc:
        return {"status": "UNAVAILABLE", "why": str(exc),
                "repair": "python3 scripts/task_ledger.py validate"}
    order = {"in_progress": 0, "blocked": 1, "queued": 2, "done": 3, "superseded": 4}
    rows = sorted(tasks.values(), key=lambda t: (order[t["state"]], t["task"]))
    ckp_path = os.path.join(ROOT, "tasks", "checkpoint.json")
    ckp = json.load(open(ckp_path)) if os.path.exists(ckp_path) else None
    return {"status": "OK",
            "by_state": {s: sum(1 for t in tasks.values() if t["state"] == s)
                         for s in order if any(t["state"] == s for t in tasks.values())},
            "open": [{"task": t["task"], "state": t["state"], "title": t["title"],
                      "note": t["notes"][-1] if t["notes"] else ""}
                     for t in rows if t["state"] in ("in_progress", "blocked", "queued")],
            "total": len(tasks), "checkpoint": ckp}


def collect_kb():
    kb = os.path.join(ROOT, "kb")
    out = {"status": "OK"}
    out["objects"] = len([f for f in os.listdir(os.path.join(kb, "objects"))
                          if f.endswith(".json")])
    out["spines"] = len([f for f in os.listdir(os.path.join(kb, "spine"))
                         if f.endswith(".json")])
    idx = json.load(open(os.path.join(kb, "index.json")))
    out["index_n"] = idx["n"]
    out["index_note"] = ("curated top-level subset -- NOT the object total "
                         "(canonical: kb/objects/, %d records)" % out["objects"])
    reg = json.load(open(os.path.join(kb, "registry", "profiles.json")))
    out["ruleset"] = reg.get("current")
    events = [json.loads(l) for l in open(os.path.join(kb, "events.jsonl")) if l.strip()]
    out["events_total"] = len(events)
    tail = []
    for ev in events[-8:]:
        tail.append({"seq": ev.get("seq"),
                     "kind": next((k for k in ("op", "kind", "event", "intent") if k in ev),
                                  "event"),
                     "summary": ", ".join("%s=%s" % (k, str(v)[:40]) for k, v in ev.items()
                                          if k in ("op", "kind", "intent", "artifact", "run",
                                                   "sha256", "n", "count"))[:120]
                                or ("changed=%d entries" % len(ev.get("changed", [])))})
    out["events_tail"] = tail
    return out


def collect_rings():
    try:
        manifest, documents = L0_CANON.load_canon(ROOT)
    except Exception as exc:
        return {
            "status": "UNAVAILABLE",
            "why": exc.__class__.__name__,
            "repair": "python3 prototype/category_l0_release.py canon-validate",
            "ranks": [],
            "total": None,
        }
    rows = []
    for rank, document in sorted(documents.items()):
        replay = document["replay"]
        rows.append({
            "rank": rank,
            "count": document["count"],
            "complete_run_record": True,
            "released_exhaustion_certificate": True,
            "assurance": replay["claim_grade"],
        })
    return {
        "status": "OK",
        "canon_schema": manifest["schema"],
        "release_sha256": manifest["release_sha256"],
        "ranks": rows,
        "total": manifest["total_accepted_based_ring_count"],
    }


def collect_agent():
    """The AI lane, as recorded: proposals/ inbox run manifests + ledger agent notes.

    Every verdict shown was issued by the named mechanical adjudicator, never by the
    model (advisory-only contracts).  This is a view of the recorded lane; the kernel
    surface is `python3 prototype/ops.py agent state|gate` and the machine-local
    transcripts under $AUTOTQFT_WORK/agent_runs/ are recorded, not rendered here.
    """
    runs, unparseable = [], []
    for dirpath, _dirs, files in os.walk(os.path.join(ROOT, "proposals")):
        for name in sorted(files):
            if not name.endswith(".run.json"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), ROOT)
            try:
                doc = json.load(open(os.path.join(ROOT, rel)))
            except (OSError, ValueError):
                unparseable.append(rel)
                continue
            runs.append({"started": time.strftime(
                             "%Y-%m-%d %H:%M", time.localtime(doc.get("started", 0))),
                         "task": doc.get("task"), "kind": doc.get("kind"),
                         "profile": doc.get("profile"), "backend": doc.get("backend"),
                         "model": doc.get("model"), "verdict": doc.get("verdict"),
                         "seconds": doc.get("seconds"), "artifact": doc.get("artifact"),
                         "adjudicator": doc.get("adjudicator")})
    runs.sort(key=lambda r: r["started"], reverse=True)

    sys.path.insert(0, _HERE)
    import task_ledger                                     # the ledger CLI owns fold semantics
    try:
        tasks = task_ledger._fold(task_ledger._events())
    except SystemExit as exc:
        return {"status": "UNAVAILABLE", "why": str(exc),
                "repair": "python3 scripts/task_ledger.py validate",
                "runs": runs, "unparseable": unparseable,
                "exec_tasks": [], "gate": [], "verdicts": {}}
    exec_tasks, gate, verdicts = [], [], {}
    for t in tasks.values():
        notes = t["notes"]
        directive = next((n[len("exec: "):] for n in reversed(notes)
                          if n.startswith("exec: ")), None)
        if directive is not None:
            try:
                kind = json.loads(directive).get("kind")
            except ValueError:
                kind = "(unparseable directive)"
            exec_tasks.append({"task": t["task"], "state": t["state"], "kind": kind})
        # "agent-run <run>: VERDICT ..." -- rejections land as notes, acceptances as the
        # evidence of the done transition; tally both.
        for n in notes + t["evidence"]:
            if n.startswith("agent-run ") and ": " in n:
                v = n.split(": ", 1)[1].split(" ", 1)[0].rstrip(";")
                verdicts[v] = verdicts.get(v, 0) + 1
        if t["state"] == "blocked" and any(n.startswith("HUMAN-GATE:") for n in notes):
            gate.append({"task": t["task"], "title": t["title"],
                         "note": next(n for n in reversed(notes)
                                      if n.startswith("HUMAN-GATE:"))})
    order = {"in_progress": 0, "blocked": 1, "queued": 2, "done": 3, "superseded": 4}
    exec_tasks.sort(key=lambda t: (order.get(t["state"], 9), t["task"]))
    return {"status": "OK", "runs": runs, "unparseable": unparseable,
            "exec_tasks": exec_tasks, "gate": gate, "verdicts": verdicts}


def collect_state():
    return {"schema": "dashboard-state@v0",
            "generated": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
            "repo": collect_repo(), "coverage": collect_coverage(),
            "ledger": collect_ledger(), "agent": collect_agent(),
            "kb": collect_kb(), "rings": collect_rings(),
            "covers": ("committed repo state + the derived coverage audit (committed fixtures "
                       "scope unless PROD_RUN/S2_RESULTS are set). NOT covered: live campaign "
                       "run directories, external corpora (env-located), suite results (run "
                       "them: see CLAUDE.md commands), machine-local agent transcripts "
                       "($AUTOTQFT_WORK/agent_runs/)."),
            "canon": {"coverage": "prototype/coverage_audit.py", "ledger": "tasks/ledger.jsonl",
                      "checkpoint": "tasks/checkpoint.json", "kb": "kb/ (objects, events.jsonl,"
                      " index.json, registry/)", "rings": "rings/rings_rank*.json",
                      "agent": "proposals/**/*.run.json + tasks/ledger.jsonl agent notes"}}


# ---- the page: one render path (client-side) fed by STATE; snapshot inlines it, serve fetches ----

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>autoTQFT dashboard</title>
<style>
:root { color-scheme: light;
  --surface:#fcfcfb; --panel:#f4f3f0; --border:#e3e2de;
  --ink:#0b0b0b; --ink-2:#52514e; --ink-3:#8a8984;
  --good:#0ca30c; --warning:#fab219; --critical:#d03b3b; }
@media (prefers-color-scheme: dark){ :root:not([data-theme="light"]){ color-scheme: dark;
  --surface:#1a1a19; --panel:#232322; --border:#3a3a37;
  --ink:#ffffff; --ink-2:#c3c2b7; --ink-3:#8a8984; } }
:root[data-theme="dark"]{ color-scheme: dark;
  --surface:#1a1a19; --panel:#232322; --border:#3a3a37;
  --ink:#ffffff; --ink-2:#c3c2b7; --ink-3:#8a8984; }
body{margin:0;background:var(--surface);color:var(--ink);
  font:14px/1.5 -apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;}
main{max-width:1080px;margin:0 auto;padding:20px 24px 48px;}
header{display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap}
h1{font-size:18px;margin:8px 0 2px} h2{font-size:14px;margin:26px 0 8px}
.meta{color:var(--ink-2)} .muted{color:var(--ink-3)} .small{font-size:12px}
.hero{display:flex;align-items:baseline;gap:16px;margin:18px 0 4px}
.hero .n{font-size:52px;font-weight:600;line-height:1}
.chip{display:inline-block;padding:2px 10px;border-radius:12px;font-weight:600;font-size:13px;
  border:1px solid var(--border);background:var(--panel)}
.chip.GREEN{color:var(--good)} .chip.RED{color:var(--critical)} .chip.UNAVAILABLE{color:var(--warning)}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:16px 0}
.tile{background:var(--panel);border:1px solid var(--border);border-radius:8px;padding:10px 12px}
.tile .v{font-size:24px;font-weight:600} .tile .l{color:var(--ink-2);font-size:12px}
table{border-collapse:collapse;width:100%;margin:6px 0}
th{color:var(--ink-2);font-weight:600;text-align:left}
th,td{padding:4px 10px 4px 0;border-bottom:1px solid var(--border);vertical-align:top}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
code{background:var(--panel);border-radius:4px;padding:1px 5px;font-size:12px}
button{background:var(--panel);color:var(--ink);border:1px solid var(--border);
  border-radius:6px;padding:3px 10px;cursor:pointer}
footer{margin-top:34px;padding-top:10px;border-top:1px solid var(--border)}
</style></head><body><main id="app">loading…</main>
<script>
const LIVE = __LIVE__;
let STATE = __STATE__;
const esc = s => String(s ?? "—").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const chip = st => { const g = {GREEN:"✓", OK:"✓", RED:"✗", UNAVAILABLE:"⚠"}[st] || "◌";
  return `<span class="chip ${esc(st)}">${g} ${esc(st)}</span>`; };
const vchip = v => {                       // adjudicator verdicts: never collapsed, only colored
  const cls = v==="ACCEPTED" ? "GREEN" : (v==="TIMEOUT_BUDGET"||v==="NOOP") ? "UNAVAILABLE" : "RED";
  return `<span class="chip ${cls}">${{GREEN:"✓",UNAVAILABLE:"⚠",RED:"✗"}[cls]} ${esc(v)}</span>`; };
function table(head, rows){ return `<table><tr>${head.map(h =>
    `<th class="${h.n?"num":""}">${esc(h.t)}</th>`).join("")}</tr>` + rows.map(r =>
    `<tr>${r.map((c,i) => `<td class="${head[i].n?"num":""}">${c}</td>`).join("")}</tr>`).join("") + `</table>`; }
function render(s){
  const cov = s.coverage, led = s.ledger, ag = s.agent, kb = s.kb, rg = s.rings, rp = s.repo;
  const heroN = cov.status === "UNAVAILABLE" ? "—" : cov.leaks_total;
  document.getElementById("app").innerHTML = `
  <header><div><h1>autoTQFT dashboard</h1>
    <div class="meta small">${esc(rp.branch)} @ ${esc(rp.head)} · “${esc(rp.subject)}” ·
      dirty ${esc(rp.dirty_files)} · unpushed ${esc(rp.unpushed)} ·
      ${LIVE ? "live (refreshes every 15 s)" : "static snapshot"} · generated ${esc(s.generated)}</div></div>
    <button onclick="const r=document.documentElement,d=r.getAttribute('data-theme');
      r.setAttribute('data-theme', d==='dark'?'light':'dark')">light / dark</button></header>

  <div class="hero"><span class="n">${esc(heroN)}</span>
    <div>${chip(cov.status)}<div class="meta small">NO-LEAK accounting — red blocks closure;
    green is not scientific completion · deferred ${esc(cov.deferred_total)} ·
    audited scope ${cov.audited_scope_complete ? "COMPLETE" : "OPEN"} · not a Track-T completion claim<br><span class="muted">source: <code>${esc(s.canon.coverage)}</code>
    ${cov.status==="UNAVAILABLE" ? "· "+esc(cov.why)+" · repair: <code>"+esc(cov.repair)+"</code>" : ""}</span></div></div></div>

  ${cov.sets ? table([{t:"coverage set"},{t:"total",n:1},{t:"definitive",n:1},{t:"deferred",n:1},{t:"unaccounted",n:1},{t:"unaccounted sample"}],
    cov.sets.map(x => [esc(x.set), esc(x.total), esc(x.definitive), esc(x.deferred),
      x.unaccounted ? `<strong>${esc(x.unaccounted)}</strong>` : "0",
      `<span class="small muted">${esc((x.unaccounted_sample||[]).join(", "))}</span>`])) : ""}

  <div class="tiles">
    ${[["open tasks", led.status==="OK" ? (led.by_state.in_progress||0)+(led.by_state.blocked||0)+(led.by_state.queued||0) : "—"],
       ["KB objects", kb.objects], ["spines", kb.spines], ["KB events", kb.events_total],
       ["rings (own, r1–7)", rg.total], ["index entries*", kb.index_n]]
      .map(([l,v]) => `<div class="tile"><div class="v">${esc(v)}</div><div class="l">${esc(l)}</div></div>`).join("")}
  </div>
  <div class="small muted">* ${esc(kb.index_note)} · rule-set: <code>${esc(kb.ruleset)}</code></div>

  <h2>Execution — <span class="muted small">source: <code>${esc(s.canon.ledger)}</code>, <code>${esc(s.canon.checkpoint)}</code></span></h2>
  ${led.status!=="OK" ? chip("UNAVAILABLE")+" "+esc(led.why) :
    table([{t:"task"},{t:"state"},{t:"title"},{t:"last note"}],
      led.open.map(t => [`<code>${esc(t.task)}</code>`, esc(t.state), esc(t.title),
        `<span class="small muted">${esc(t.note)}</span>`]))}
  <div class="small meta">checkpoint: ${led.checkpoint && led.checkpoint.task ?
    esc(led.checkpoint.task)+" @ "+esc(led.checkpoint.base_commit)+" — remaining: "+esc((led.checkpoint.remaining||[]).join("; "))
    : "none in flight"}</div>

  <h2>Agent lane (AI) — <span class="muted small">source: <code>${esc(s.canon.agent)}</code> ·
    kernel surface: <code>python3 prototype/ops.py agent state|gate</code></span></h2>
  ${ag.status!=="OK" ? chip("UNAVAILABLE")+" "+esc(ag.why)+" · repair: <code>"+esc(ag.repair)+"</code>" : ""}
  <div class="small meta">adjudication history (ledger): ${Object.entries(ag.verdicts||{})
      .map(([k,n]) => vchip(k)+" ×"+n).join(" ") || "none recorded"} ·
    HUMAN-GATE queue: ${(ag.gate||[]).length ? `<strong>${ag.gate.length} blocked</strong>` : "empty"}</div>
  ${(ag.gate||[]).length ? table([{t:"task"},{t:"title"},{t:"HUMAN-GATE note"}],
    ag.gate.map(g => [`<code>${esc(g.task)}</code>`, esc(g.title),
      `<span class="small">${esc(g.note)}</span>`])) : ""}
  ${(ag.runs||[]).length ? table([{t:"started"},{t:"task"},{t:"kind"},{t:"backend · model"},
      {t:"verdict (mechanical)"},{t:"s",n:1},{t:"accepted artifact"}],
    ag.runs.map(r => [esc(r.started), `<code>${esc(r.task)}</code>`, esc(r.kind),
      `<span class="small">${esc(r.backend)} · ${esc(r.model)}</span>`, vchip(r.verdict),
      esc(r.seconds), `<code class="small">${esc(r.artifact)}</code>`]))
    : `<div class="small muted">no run manifests in proposals/</div>`}
  ${(ag.exec_tasks||[]).length ? `<div class="small meta">exec-directive tasks: ${ag.exec_tasks
      .map(t => `<code>${esc(t.task)}</code> ${esc(t.kind)} (${esc(t.state)})`).join(" · ")}</div>` : ""}
  ${(ag.unparseable||[]).length ? chip("UNAVAILABLE")+` <span class="small">unparseable run manifests:
      ${ag.unparseable.map(esc).join(", ")}</span>` : ""}
  <div class="small muted">Artifacts are advisory proposals in a non-canonical inbox; every verdict above
    was issued by the named mechanical adjudicator, never the model. Transcripts stay machine-local
    (recorded, not replayed); promotion into canonical trees is a separate guarded step.</div>

  <h2>KB events (last ${kb.events_tail.length} of ${esc(kb.events_total)}) —
    <span class="muted small">canonical: <code>kb/events.jsonl</code></span></h2>
  ${table([{t:"seq",n:1},{t:"kind"},{t:"summary"}],
    kb.events_tail.map(e => [esc(e.seq), esc(e.kind), `<span class="small">${esc(e.summary)}</span>`]))}

  <h2>Rings (own enumeration) — <span class="muted small">source: <code>${esc(s.canon.rings)}</code>;
    the 353-ring corpus is EXTERNAL (env-located), not this</span></h2>
  ${table([{t:"rank",n:1},{t:"count",n:1},{t:"complete-run record"},
           {t:"released exhaustion certificate"}],
    rg.ranks.map(r => [esc(r.rank), esc(r.count),
      r.complete_run_record ? "✓ present" : "— absent",
      r.released_exhaustion_certificate ? "✓ replayed" : "— not admitted"]))}
  <div class="small muted">A complete-run record is not yet a released exhaustion certificate;
    durable subtree artifacts and independent cover replay remain required.</div>

  <footer class="small muted">Covers: ${esc(s.covers)}<br>
  This view is read-only and derived; on any disagreement the canonical files win. Regenerate:
  <code>python3 scripts/dashboard.py build</code> · live: <code>python3 scripts/dashboard.py serve</code></footer>`;
}
render(STATE);
if (LIVE) setInterval(async () => {
  try { STATE = await (await fetch("/api/state")).json(); render(STATE); } catch (e) {}
}, 15000);
</script></body></html>
"""


def page_html(state, live):
    return PAGE.replace("__LIVE__", "true" if live else "false") \
               .replace("__STATE__", json.dumps(state))


def cmd_build():
    os.makedirs(OUT_DIR, exist_ok=True)
    out = os.path.join(OUT_DIR, "dashboard.html")
    with open(out, "w") as fh:
        fh.write(page_html(collect_state(), live=False))
    print("dashboard: wrote %s (static snapshot; rerun to refresh)" % os.path.relpath(out, ROOT))


class _Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/state":
            body = json.dumps(collect_state()).encode()
            ctype = "application/json"
        elif self.path == "/":
            body = page_html(collect_state(), live=True).encode()
            ctype = "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):                     # quiet: a viewer, not a log source
        pass


def cmd_serve(port):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), _Handler)
    print("dashboard: serving on 127.0.0.1 port %d (local only; Ctrl-C to stop)" % port)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def main():
    ap = argparse.ArgumentParser(description="read-only autoTQFT status dashboard")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    p = sub.add_parser("serve")
    p.add_argument("--port", type=int, default=8642)
    sub.add_parser("json")
    a = ap.parse_args()
    if a.cmd == "build":
        cmd_build()
    elif a.cmd == "serve":
        cmd_serve(a.port)
    else:
        json.dump(collect_state(), sys.stdout, indent=1, sort_keys=True)
        print()


if __name__ == "__main__":
    main()
