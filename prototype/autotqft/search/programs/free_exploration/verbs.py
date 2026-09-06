"""Worker verbs owned by the free-exploration program itself.

Free exploration unions every constructor-backed program's verbs under one
budget (the worker does the union).  This module adds the program-proposal
verb: the model may write a new program (manifest, skill, and Python source)
into ``<run root>/program-proposals/<name>/``.  Nothing is loaded from there:
the dsh tool roster does not change and the proposal has no authority.
"""

from __future__ import annotations

import json
from pathlib import Path
import re

import jsonschema

from autotqft.search.programs import AUTHORITY, parameters

_REPO = Path(__file__).resolve().parents[5]
_PROGRAM_SCHEMA = _REPO / "integrations" / "dsh" / "contracts" / "autotqft-program.v1.schema.json"
_NAME = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
MAX_BYTES = 65536


def _refuse(cls, reason):
    from autotqft.dshworker import WorkerRefused
    raise WorkerRefused(cls, reason)


@parameters({"type": "object", "properties": {}})
def describe(params, worker, program):
    """Describe free exploration: every constructor-backed program's tools under one budget, plus program proposal into quarantine."""
    del params
    m = program.manifest
    served = [p.manifest["name"] for p in worker._served() if p.manifest["name"] != m["name"]]
    return {
        "authority": AUTHORITY, "program": m["name"], "coordinate": m["coordinate"],
        "denominator": m["denominator"], "constructor_state": m["constructor_state"],
        "constructor_backed_programs_in_this_session": served,
        "how": "Use any autotqft_<program>_* tool of the programs listed here; the validation budget is shared. To propose a new program, call propose_program with a manifest shaped like manifest_template (no other top-level keys), a skill, and Python source; it is written to quarantine and never loaded.",
        "manifest_template": manifest_template(),
    }


def manifest_template():
    """A complete autotqft-program@v1 manifest a proposer can fill in; every key is required and no other key is allowed."""
    return {
        "schema": "autotqft-program@v1", "name": "example-program", "version": "0.1.0",
        "coordinate": "symmetry", "firewall_class": "source_blind", "authority": AUTHORITY,
        "heavy": False, "lifecycle": "claim-scoped",
        "description": "One paragraph: what the program proposes, its stratum, and what its constructor would materialize.",
        "verbs": [
            {"name": "describe", "role": "describe", "firewall_class": "none", "module": "autotqft.search.programs.example_program.verbs", "function": "describe", "output_schema": {"type": "object"}},
            {"name": "propose", "role": "propose", "firewall_class": "source_blind", "module": "autotqft.search.programs.example_program.verbs", "function": "propose", "output_schema": {"type": "object"}},
        ],
        "allowed_dsh_tools": ["skill", "todo_write"], "skill": ".agents/skills/program-example-program/SKILL.md",
        "backends": ["julia_process"], "denominator": {"kind": "budget"}, "output_profile": "scalar-N/F/R",
        "theorem_dependencies": ["the theorem the constructor would rely on"], "constructor_state": "proposal_only",
    }


@parameters({
    "type": "object",
    "properties": {
        "name": {"type": "string", "description": "Program name: lowercase words joined by hyphens, not an existing program."},
        "manifest": {"type": "object", "description": "A complete autotqft-program@v1 manifest; constructor_state is forced to proposal_only and lifecycle to claim-scoped."},
        "skill_markdown": {"type": "string", "description": "The SKILL.md text telling a proposer how to use the program."},
        "python_source": {"type": "string", "description": "Python source for the verb module the manifest names; stored, never imported."},
        "rationale": {"type": "string", "description": "Why this program could yield distinct complete verified identities."},
    },
    "required": ["name", "manifest", "skill_markdown", "python_source"],
})
def propose_program(params, worker, program):
    """Write a proposed program (manifest, skill, source) into run-root quarantine; dsh loads nothing from it."""
    del program
    name = params.get("name")
    if not isinstance(name, str) or not _NAME.match(name) or len(name) > 64:
        _refuse("invalid_request", "name must match ^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
    if name in worker.registry:
        _refuse("invalid_request", "a program named %s already exists" % name)
    if worker.run_root is None:
        _refuse("invalid_request", "no run root; this session cannot write proposals")
    manifest = params.get("manifest")
    if not isinstance(manifest, dict):
        _refuse("invalid_request", "manifest must be an object")
    manifest = dict(manifest)
    manifest.update({
        "schema": "autotqft-program@v1", "name": name, "authority": AUTHORITY,
        "constructor_state": "proposal_only", "lifecycle": "claim-scoped",
        "skill": ".agents/skills/program-%s/SKILL.md" % name,
    })
    for key in ("skill_markdown", "python_source"):
        text = params.get(key)
        if not isinstance(text, str) or not text.strip():
            _refuse("invalid_request", key + " must be a non-empty string")
        if len(text.encode("utf-8")) > MAX_BYTES:
            _refuse("invalid_request", key + " exceeds %d bytes" % MAX_BYTES)
    try:
        jsonschema.validate(manifest, json.loads(_PROGRAM_SCHEMA.read_text(encoding="utf-8")))
    except jsonschema.ValidationError as exc:
        _refuse("invalid_request", "manifest does not satisfy autotqft-program@v1: " + exc.message[:200])
    target = worker.run_root / "program-proposals" / name
    if target.exists():
        _refuse("invalid_request", "a proposal named %s was already written in this run" % name)
    target.mkdir(parents=True)
    (target / "program.json").write_text(json.dumps(manifest, sort_keys=True, indent=1) + "\n", encoding="utf-8")
    (target / "SKILL.md").write_text(params["skill_markdown"], encoding="utf-8")
    (target / "verbs.py.txt").write_text(params["python_source"], encoding="utf-8")
    rationale = params.get("rationale")
    if isinstance(rationale, str) and rationale.strip():
        (target / "RATIONALE.md").write_text(rationale[:MAX_BYTES], encoding="utf-8")
    record = {"name": name, "path": "program-proposals/" + name, "quarantined": True, "loaded": False,
              "constructor_state": "proposal_only",
              "note": "the manifest's skill path names where the skill would live if adopted; the bytes stay in quarantine"}
    worker.ledger["program_proposals"].append(dict(record))
    return {"authority": AUTHORITY, **record}
