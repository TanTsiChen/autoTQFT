"""Check named research propositions with Lean's own tools, outside category intake.

Build only the selected module, replay it with the bundled kernel checker, and
inspect its actual propositions and transitive axioms. No solver, research
registry, prose-to-theorem inference or category verdict lives here. The caller
owns an authorized execution environment; this command is not a sandbox for
hostile Lake projects. Use a disposable/research project, never a frozen DB.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time


STANDARD_AXIOMS = frozenset(("propext", "Classical.choice", "Quot.sound"))
AUDITOR = Path(__file__).resolve().parents[2] / "lean" / "ResearchAudit.lean"


def classify(target):
    """Classify checked *formal* statements, never an informal research claim.

    In particular a name resembling native_decide is not proof of an axiom's
    origin. All extra axioms retain their review obligation, including native
    computation's deliberately larger trusted computing base.
    """
    if (type(target["is_proposition"]) is not bool or
            not isinstance(target["axioms"], list) or
            any(not isinstance(name, str) or not name for name in target["axioms"]) or
            not isinstance(target["statement"], str) or not target["statement"] or
            not isinstance(target["type_expression"], str) or not target["type_expression"]):
        raise ValueError("Malformed selected declaration inspection; no proof accepted.")
    if not target["is_proposition"]:
        return {**target, "status": "invalid_target"}
    axioms = set(target["axioms"])
    extra = sorted(axioms - STANDARD_AXIOMS)
    status = "incomplete" if "sorryAx" in axioms else "needs_axiom_review" if extra else "checked"
    return {**target, "status": status, "extra_axioms": extra}


def check(project, module, theorems, output, *, lake="lake"):
    """Retain a selected check in a fresh output directory; do not modify findings.

    Lake manages the selected project's normal build cache. A successful result
    is about the recorded formal propositions, not their prose interpretation,
    categorical premises, novelty, all project roots or arbitrary theorem truth.
    There is no implicit research deadline or fallback to build-only acceptance.
    """
    project, output = Path(project).resolve(), Path(output).resolve()
    if not project.is_dir():
        raise ValueError("Select an existing writable research Lean project.")
    if not isinstance(module, str) or not module or not theorems or any(
            not isinstance(name, str) or not name for name in theorems):
        raise ValueError("Select a module and at least one fully qualified theorem name.")
    if not any((project / name).is_file() for name in ("lakefile.toml", "lakefile.lean")):
        raise ValueError("The selected project has no Lake configuration.")
    output.mkdir(parents=True, exist_ok=False)
    theorems = list(dict.fromkeys(theorems))
    result = {"status": "unresolved", "module": module, "requested_theorems": theorems,
              "scope": "Recorded formal statements only; not prose correspondence, category validity or novelty.",
              "steps": [], "theorems": []}
    # This is a CLI/environment boundary, not a grant to generated code to read
    # provider credentials. Filesystem/network confinement remains the host's.
    environment = {name: value for name, value in os.environ.items() if name in (
        "PATH", "HOME", "TMPDIR", "LANG", "LC_ALL", "LC_CTYPE", "SDKROOT",
        "LEAN_SYSROOT", "LEAN_PATH", "LEAN_SRC_PATH", "LEAN_NUM_THREADS",
        "ELAN_HOME", "ELAN_TOOLCHAIN", "LAKE_HOME", "XDG_CACHE_HOME")}

    def run(stage, args):
        command = [os.fspath(lake), *args]
        print(f"Lean check: {stage}", file=sys.stderr, flush=True)
        row = {"stage": stage, "command": command, "log": stage + ".log"}
        result["steps"].append(row)
        began = time.monotonic()
        try:
            with (output / row["log"]).open("wb") as log:
                completed = subprocess.run(command, cwd=project, env=environment,
                                           stdin=subprocess.DEVNULL, stdout=log,
                                           stderr=subprocess.STDOUT, check=False)
            row["returncode"] = completed.returncode
            if completed.returncode:
                raise RuntimeError(f"{stage} failed; see {row['log']}. No mathematical refutation follows.")
        finally:
            row["seconds"] = time.monotonic() - began
        return output / row["log"]

    try:
        result["runtime"] = run("runtime", ["env", "lean", "--version"]).read_text(encoding="utf-8").strip()
        run("build", ["build", "+" + module])
        # leanchecker is distributed with current Lean toolchains. Missing
        # capability remains unresolved; never silently trust compilation alone.
        run("kernel-replay", ["env", "leanchecker", "--fresh", module])
        inspection = run("declarations", ["env", "lean", "--run", str(AUDITOR), module, *theorems])
        targets = json.loads(inspection.read_text(encoding="utf-8"))
        if not isinstance(targets, list) or [t["name"] for t in targets] != theorems:
            raise ValueError("The declaration inspection did not return exactly the selected targets.")
        result["theorems"] = [classify(target) for target in targets]
        result["status"] = "checked" if all(t["status"] == "checked" for t in result["theorems"]) else "not_accepted"
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        result["reason"] = str(exc)
    except (KeyboardInterrupt, SystemExit):
        result["reason"] = "Check interrupted; no acceptance or refutation."
        raise
    finally:
        (output / "check.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("module")
    parser.add_argument("theorems", nargs="+")
    parser.add_argument("--output", required=True, type=Path, help="Fresh retained check directory.")
    parser.add_argument("--lake", default="lake", help="Selected Lake executable; uses the project's toolchain.")
    args = parser.parse_args(argv)
    try:
        result = check(args.project, args.module, args.theorems, args.output, lake=args.lake)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    # Keep large formal expressions and build logs on disk; the actual target
    # statements remain available on demand, not duplicated in every tool turn.
    summary = {"status": result["status"], "check": str(args.output.resolve() / "check.json"),
               "theorems": [{key: row[key] for key in ("name", "status")} for row in result["theorems"]]}
    if "reason" in result:
        summary["reason"] = result["reason"]
    print(json.dumps(summary, ensure_ascii=False))
    return 0 if result["status"] == "checked" else 2 if result["status"] == "unresolved" else 1


if __name__ == "__main__":
    raise SystemExit(main())
