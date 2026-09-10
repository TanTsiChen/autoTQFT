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


def recall(principles, resources, query):
    """Return every lexical match, in catalogue order, without a truth ranking.

    Each whitespace-separated term must occur somewhere in the principle's
    claims/reason, its own notes, or its current required checks. Search does
    not silently broaden into ancestors, source papers or target context.
    Failed and withdrawn versions remain searchable on the same terms.
    """
    terms = list(dict.fromkeys(query.casefold().split()))
    matches = []
    for item in principles:
        record = json.loads(resources[item["resource"]])
        documents = {item["resource"]: json_text({k: record[k] for k in
                     ("title", "claims", "reason", "decision")})}
        for ref in record["files"]:
            key = resolve(ref, resources)
            documents[key] = resources[key].decode("utf-8")
        for key in item["required_feedback"]:
            documents[key] = resources[key].decode("utf-8")
        found = {key: [term for term in terms if term in body.casefold()]
                 for key, body in documents.items()}
        if all(any(term in hits for hits in found.values()) for term in terms):
            matches.append({k: item[k] for k in
                            ("resource", "sha256", "byte_count", "title", "decision", "required_feedback")} |
                           {"matched_resources": [{"resource": key, "terms": hits}
                                                   for key, hits in found.items() if hits]})
    return matches


def reopen_sources(root, ledger, materials, records):
    """Retain explicitly cited proposal/response context without importing later work.

    Research prefixes already contain their own files. A cited model also needs
    its source and predecessor; a cited response needs its subject and feedback.
    These are retained proposer records, not independent scientific checks.
    """
    from autotqft.realization.study_handoff import read_file

    pending = [ref for record in records for ref in dependencies(record)]
    revisions = set()

    def include_revision(revision):
        if revision in revisions:
            return
        selected = [r for r in ledger["revisions"] if r["revision"] == revision]
        if len(selected) != 1 or not re.fullmatch(r"r[0-9]+", revision):
            raise ValueError("Unknown retained proposal revision.")
        record = selected[0]
        prefix = "revisions/" + revision + "/"
        raw = read_file(root, prefix + "record.json")
        if json.loads(raw) != record or record["artifact"] != "lattice/" + prefix + "record.json":
            raise ValueError("Proposal revision differs from its ledger.")
        revisions.add(revision)
        materials[prefix + "record.json"] = raw
        for name in ("model", "source"):
            key = prefix + name + (".json" if name == "model" else ".md")
            materials[key] = read_file(root, key, record[name + "_binding"])
        pending.extend(record.get("research", []))
        predecessor = record.get("predecessor")
        if predecessor and predecessor != "previous":
            earlier = [r for r in ledger["revisions"] if r["revision"] == predecessor]
            if len(earlier) != 1 or earlier[0]["ordinal"] >= record["ordinal"]:
                raise ValueError("Proposal predecessor is not an earlier retained revision.")
            include_revision(predecessor)

    while pending:
        ref = pending.pop()
        key = ref["resource"]
        if key not in materials:
            version = re.fullmatch(r"revisions/(r[0-9]+)/(record\.json|model\.json|source\.md|proposal\.json|model\.md)", key)
            if version:
                include_revision(version[1])
            elif re.fullmatch(r"responses/[0-9]+\.json", key):
                selected = [r for r in ledger["responses"] if r["resource"] == key]
                raw = read_file(root, key, ref)
                if len(selected) != 1 or json.loads(raw) != {k: v for k, v in selected[0].items() if k != "resource"}:
                    raise ValueError("Proposer response differs from its ledger.")
                materials[key] = raw
                response = selected[0]
                pending.extend(response["feedback"])
                if response["revision"] != "previous":
                    include_revision(response["revision"])
            else:
                raise ValueError("Missing or unrecorded construction research dependency: " + key)
            if key not in materials:
                materials[key] = read_file(root, key, ref)
        if binding(materials[key]) != {k: ref[k] for k in ("sha256", "byte_count")}:
            raise ValueError("Changed construction research dependency: " + key)


def prepare_construction_task(output, *, base_task, research_run, principle, checks=()):
    """Import a selected research prefix into a fresh task, possibly for a new target.

    Keep the full frozen input context and all research up to this principle.
    The base may already contain independently selected histories. Append one
    selection with all its current checks, retaining those earlier selections.
    Include cited model/response records with their source, predecessor and
    feedback dependencies. Identical bytes are copied once. Transcript, local
    settings and unrelated later work are excluded. Original PDF references
    stay binary alongside extracted text;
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
    previous = read_history(manifest, {"inputs/" + name: raw for name, raw in inputs.items()})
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
    prefix_records = []
    for ref in records[:matches[0] + 1]:
        raw = read_file(root, ref["resource"], ref)
        materials[ref["resource"]] = raw
        record = json.loads(raw)
        prefix_records.append(record)
        for item in record["files"]:
            materials[item["resource"]] = read_file(root, item["resource"], item)
    reopen_sources(root, ledger, materials, prefix_records)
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
    check_offset = sum(e["kind"] == "construction_check" for e in manifest["files"])
    for i, path in enumerate(checks, check_offset + 1):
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
    name = "construction-history-%04d.json" % (len(previous) + 1) if previous else "construction-history.json"
    if name in files:
        raise ValueError("Construction history name collides with the base task.")
    files[name] = ("construction_history", json_text(index).encode())
    # Validate the complete catalogue before writing a new task. In particular,
    # a second selection cannot expose a checkless duplicate of a checked version.
    read_history({"files": [{"name": name, "kind": kind} for name, (kind, _) in files.items()]},
                 {"inputs/" + name: raw for name, (_, raw) in files.items()})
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
