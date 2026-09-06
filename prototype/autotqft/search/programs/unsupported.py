"""Verbs for programs whose exact constructor does not exist in this version.

``describe`` reports the program's scope and why it is proposal-only;
``propose`` returns the typed ``unsupported`` nonresult.  Nothing is written.
An unsupported outcome is not a mathematical statement about any object.
"""

from __future__ import annotations

from autotqft.search.programs import AUTHORITY, parameters


@parameters({"type": "object", "properties": {}})
def describe(params, worker, program):
    """Describe this proposal-only program: scope, coordinate, and why no exact constructor is qualified yet."""
    del params, worker
    m = program.manifest
    return {
        "authority": AUTHORITY, "program": m["name"], "coordinate": m["coordinate"],
        "constructor_state": m["constructor_state"], "denominator": m["denominator"],
        "output_profile": m["output_profile"], "theorem_dependencies": m["theorem_dependencies"],
        "description": m["description"],
        "how": "This program has no exact constructor in this version: propose returns the typed nonresult 'unsupported' and writes nothing. Use autotqft_list_programs to find constructor-backed programs.",
    }


@parameters({
    "type": "object",
    "properties": {
        "slots": {"type": "integer", "minimum": 1, "maximum": 16, "description": "How many proposal slots you intended to fill."},
        "sketch": {"type": "string", "description": "Optional one-paragraph sketch of what you would have proposed; recorded in the worker ledger only."},
    },
    "required": ["slots"],
})
def propose(params, worker, program):
    """Return the typed nonresult 'unsupported': no exact constructor exists for this program in this version."""
    from autotqft.dshworker import WorkerRefused
    sketch = params.get("sketch")
    if isinstance(sketch, str) and sketch.strip():
        worker.ledger.setdefault("sketches", []).append(
            {"program": program.manifest["name"], "slots": params.get("slots"), "sketch": sketch[:4000]})
    raise WorkerRefused(
        "unsupported",
        "%s: no exact constructor is qualified for this program in this version; nothing was written"
        % program.manifest["name"])
