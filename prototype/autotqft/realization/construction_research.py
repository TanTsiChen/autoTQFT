"""Carry selected construction research between fixed proposer sessions.

Existing research records and task snapshots own the bytes. This module checks
their correspondence, not a principle's truth, checker independence or novelty.
No generated skill, program or policy is installed by this handoff.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from autotqft.realization.lattice_task import binding, freeze_task, json_text, read_scoped_check, read_task


def reference(resource, resources):
    if resource not in resources:
        raise ValueError("Unknown immutable research resource: " + resource)
    return {"resource": resource, **binding(resources[resource])}


def resolve(ref, resources):
    """Reopen exact bytes even when a new task has renamed the input file."""
    expected = {k: ref[k] for k in ("sha256", "byte_count")}
    for name, raw in resources.items():
        if binding(raw) == expected:
            return name
    raise ValueError("Missing or changed construction research dependency: " + ref["resource"])


def dependencies(record):
    return (record["files"] + record.get("sources", []) + record.get("feedback", []) +
            ([record["predecessor"]] if record.get("predecessor") else []))


def view(resource, resources, required_feedback=()):
    """Expose current read identifiers without rewriting historical record bytes."""
    record = json.loads(resources[resource])
    if record.get("operation") != "construction_principle":
        raise ValueError("Expected a retained construction principle, not a model or check.")
    if record.get("decision") not in {"propose", "revise", "retain", "withdraw", "reuse"}:
        raise ValueError("Unknown construction research decision.")
    refs = [{**ref, "original_resource": ref["resource"],
             "resource": resolve(ref, resources)} for ref in dependencies(record)]
    for feedback in required_feedback:
        read_scoped_check(resources[feedback], {"principle_binding": binding(resources[resource])})
    return {"resource": resource, **binding(resources[resource]), "title": record["title"],
            "decision": record["decision"], "dependencies": refs,
            "required_feedback": list(required_feedback)}


def read_history(manifest, resources):
    """Check imported history and current feedback before exposing either."""
    history = []
    selected_bindings, checked = set(), set()
    for entry in manifest["files"]:
        if entry["kind"] != "construction_history":
            continue
        index = json.loads(resources["inputs/" + entry["name"]])
        for ref in index["files"]:
            if reference(ref["resource"], resources) != ref:
                raise ValueError("Construction history bytes differ from their index.")
        selected = index["principle"]
        if reference(selected["resource"], resources) != selected:
            raise ValueError("Construction principle differs from its history.")
        if selected["sha256"] in selected_bindings:
            raise ValueError("Import each construction principle once with all required feedback.")
        selected_bindings.add(selected["sha256"])
        required = [r["resource"] for r in index["required_feedback"]]
        if len(set(required)) != len(required):
            raise ValueError("Duplicate construction feedback.")
        kinds = {"inputs/" + e["name"]: e["kind"] for e in manifest["files"]}
        for ref in index["required_feedback"]:
            if (kinds.get(ref["resource"]) != "construction_check" or
                    reference(ref["resource"], resources) != ref):
                raise ValueError("Construction feedback bytes or kind differ.")
        history.append(view(selected["resource"], resources, required))
        checked.update(required)
    supplied = {"inputs/" + e["name"] for e in manifest["files"] if e["kind"] == "construction_check"}
    if supplied != checked:
        raise ValueError("Every construction check must belong to an imported principle's required feedback.")
    return history


def prepare_construction_task(output, *, base_task, research_run, principle, checks=()):
    """Import a selected research prefix into a fresh task, possibly for a new target.

    Keep the full frozen input context and all research up to this principle.
    Identical bytes are copied once. Transcript, local settings and later work
    are excluded. Original PDF references stay binary alongside extracted text;
    other unsupported binary history is refused rather than silently discarded.
    """
    # Reuse the public retained-artifact reader; it never follows supplied links.
    from autotqft.realization.study_handoff import read_file

    for source in (base_task, research_run):
        if Path(output).resolve().is_relative_to(Path(source).resolve()):
            raise ValueError("Prepare construction inputs outside the source evidence.")
    if not re.fullmatch(r"research/[0-9]+/record.json", principle):
        raise ValueError("Select a principle recorded by this session.")
    manifest, inputs, _ = read_task(base_task)
    if any(e["kind"] in {"construction_history", "construction_check"} for e in manifest["files"]):
        raise ValueError("Use a fresh base task; import selected history explicitly.")
    root = Path(research_run) / "lattice"
    old_manifest, old_inputs, raw_manifest = read_task(root / "inputs")
    ledger_raw = read_file(research_run, "worker/ledger.json")
    ledger = json.loads(ledger_raw)["lattice_proposal"]
    if ledger["input_binding"] != binding(raw_manifest):
        raise ValueError("Research ledger and input snapshot differ.")
    records = ledger.get("research", [])
    matches = [i for i, ref in enumerate(records) if ref["resource"] == principle]
    if len(matches) != 1:
        raise ValueError("Select one recorded construction principle.")
    materials = {"inputs/" + name: raw for name, raw in old_inputs.items()}
    materials["inputs/inputs.json"] = raw_manifest
    for ref in records[:matches[0] + 1]:
        raw = read_file(root, ref["resource"], ref)
        materials[ref["resource"]] = raw
        for item in json.loads(raw)["files"]:
            materials[item["resource"]] = read_file(root, item["resource"], item)
    read_history(old_manifest, materials)
    view(principle, materials)
    files = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
    refs = {}
    for name, raw in materials.items():
        suffix = Path(name).suffix if Path(name).suffix in {".md", ".json", ".txt", ".pdf"} else ".txt"
        if suffix != ".pdf":
            try:
                raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise ValueError("Only original PDF references may carry binary research bytes: " + name) from exc
        dest = "history-" + binding(raw)["sha256"] + suffix
        if dest in files and files[dest] != ("reference", raw):
            raise ValueError("History input name collides with the base task.")
        files[dest] = ("reference", raw)
        refs[name] = {"resource": "inputs/" + dest, **binding(raw)}
    feedback = []
    for i, path in enumerate(checks, 1):
        path = Path(path)
        raw = read_file(path.parent, path.name)
        read_scoped_check(raw, {"principle_binding": binding(materials[principle])})
        name = "construction-check-%04d.json" % i
        if name in files:
            raise ValueError("Construction feedback name collides with the base task.")
        files[name] = ("construction_check", raw)
        feedback.append({"resource": "inputs/" + name, **binding(raw)})
    index = {"principle": refs[principle], "required_feedback": feedback,
             "files": list({ref["resource"]: ref for ref in refs.values()}.values()),
             "origin": {"ledger_binding": binding(ledger_raw), "input_binding": binding(raw_manifest)}}
    if "construction-history.json" in files:
        raise ValueError("Construction history name collides with the base task.")
    files["construction-history.json"] = ("construction_history", json_text(index).encode())
    return freeze_task(output, role="lattice_proposer", files=files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("output", "base-task", "research-run", "principle"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--check", action="append", default=[])
    args = parser.parse_args()
    result = prepare_construction_task(args.output, base_task=args.base_task,
                research_run=args.research_run, principle=args.principle, checks=args.check)
    print(json_text(result), end="")


if __name__ == "__main__":
    main()
