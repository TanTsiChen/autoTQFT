"""Carry selected construction research between fixed proposer sessions.

Selected original research records and materials own the bytes. This module checks
their correspondence, not a principle's truth, checker independence or novelty.
No generated skill, program or policy is installed by this handoff.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from autotqft.lattice import materials as material_store
import re

from autotqft.realization.lattice_task import binding, freeze_task, json_text, read_scoped_check, read_task, reference_name, read_research_feedback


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


def _catalogue(resources):
    """Bind current names and resolve content within one immutable-byte read."""
    references = {name: reference(name, resources) for name in resources}
    names = {}
    for name, bound in references.items():
        # Preserve resolve's first-match behavior for identical payloads.
        names.setdefault((bound["sha256"], bound["byte_count"]), name)

    def lookup(ref):
        key = (ref["sha256"], ref["byte_count"])
        if key not in names:
            raise ValueError("Missing or changed construction research dependency: " + ref["resource"])
        return names[key]

    return references, lookup


def dependencies(record):
    return (record["files"] + record.get("sources", []) + record.get("feedback", []) +
            record.get("check_request", {}).get("resources", []) +
            ([record["predecessor"]] if record.get("predecessor") else []) +
            ([record["candidate"]] if record.get("candidate") else []) +
            [ref for request in record.get('checks', []) for ref in
             [*request['subjects'].values(), *request['resources']]])


def view(resource, resources, required_feedback=()):
    """Expose current read identifiers without rewriting historical record bytes."""
    return _view(resource, resources, required_feedback, *_catalogue(resources))


def _view(resource, resources, required_feedback, references, resolve_ref):
    record = json.loads(resources[resource])
    if record.get("operation") != "construction_principle":
        raise ValueError("Expected a retained construction principle, not a model or check.")
    if record.get("decision") not in {"propose", "revise", "retain", "withdraw", "reuse"}:
        raise ValueError("Unknown construction research decision.")
    refs = [{**ref, "original_resource": ref["resource"],
             "resource": resolve_ref(ref)} for ref in dependencies(record)]
    bound = {key: references[resource][key] for key in ("sha256", "byte_count")}
    for feedback in required_feedback:
        read_scoped_check(resources[feedback], {"principle_binding": bound})
    return {**references[resource], "title": record["title"],
            "decision": record["decision"], "dependencies": refs,
            "required_feedback": list(required_feedback)}


def read_history(manifest, resources):
    """Check imported history and current feedback before exposing either."""
    history = []
    selected_bindings, checked = set(), set()
    references, resolve_ref = _catalogue(resources)
    kinds = {"inputs/" + e["name"]: e["kind"] for e in manifest["files"]}
    for entry in manifest["files"]:
        if entry["kind"] != "construction_history":
            continue
        index = json.loads(resources["inputs/" + entry["name"]])
        for ref in index["files"]:
            if references.get(ref["resource"]) != ref:
                raise ValueError("Construction history bytes differ from their index.")
        selected = index["principle"]
        if references.get(selected["resource"]) != selected:
            raise ValueError("Construction principle differs from its history.")
        if selected["sha256"] in selected_bindings:
            raise ValueError("Import each construction principle once with all required feedback.")
        selected_bindings.add(selected["sha256"])
        required = [r["resource"] for r in index["required_feedback"]]
        if len(set(required)) != len(required):
            raise ValueError("Duplicate construction feedback.")
        for ref in index["required_feedback"]:
            if (kinds.get(ref["resource"]) != "construction_check" or
                    references.get(ref["resource"]) != ref):
                raise ValueError("Construction feedback bytes or kind differ.")
        history.append(_view(selected["resource"], resources, required, references, resolve_ref))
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
    _, resolve_ref = _catalogue(resources)
    for item in principles:
        record = json.loads(resources[item["resource"]])
        documents = {item["resource"]: json_text({k: record[k] for k in
                     ("title", "claims", "reason", "decision")})}
        for ref in record["files"]:
            key = resolve_ref(ref)
            documents[key] = resources[key].decode("utf-8")
        for key in item["required_feedback"]:
            documents[key] = resources[key].decode("utf-8")
        found = {key: [term for term in terms if term in body.casefold()]
                 for key, body in documents.items()}
        if all(any(term in hits for hits in found.values()) for term in terms):
            matches.append({k: item[k] for k in
                            ("resource", "sha256", "byte_count", "title", "decision", "required_feedback")} |
                           {"claims": record["claims"],
                            "predecessor": ({**record["predecessor"], "resource": resolve_ref(record["predecessor"])}
                                            if record.get("predecessor") else None),
                            "matched_resources": [{"resource": key, "terms": hits}
                                                   for key, hits in found.items() if hits]})
    return matches


def program_index(principles, resources):
    """Derive a code/attempt index from explicitly imported research records.

    All program bytes remain confined research material. This index reports
    retained execution and references to claims/feedback, not correctness or applicability.
    No filesystem discovery, installation or selection by outcome occurs.
    """
    _, resolve_ref = _catalogue(resources)
    feedback = read_research_feedback(resources)
    selected = {r['resource'] for r in (feedback or {}).get('materials', [])}
    associated = {}
    for item in principles:
        record = json.loads(resources[item["resource"]])
        for ref in dependencies(record):
            associated.setdefault(ref["sha256"], []).append(item)
    programs, seen = {}, set()
    for name, raw in resources.items():
        if (not name.endswith(".json") or
                not (name in selected or name.startswith(("research/", "inputs/history-")))):
            continue
        try:
            record = json.loads(raw)
        except (ValueError, UnicodeError):
            continue
        if not isinstance(record, dict) or record.get("operation") != "proposal_calculation":
            continue
        ref = reference(name, resources)
        if ref["sha256"] in seen:
            continue
        seen.add(ref["sha256"])
        code = record.get("code_binding")
        candidates = [r for r in record["files"] if {k: r[k] for k in ("sha256", "byte_count")} == code]
        if not candidates:
            raise ValueError("A retained calculation is missing its exact program bytes.")
        code_name = resolve_ref(candidates[0])
        entry = programs.setdefault(code["sha256"], {"code": reference(code_name, resources),
            "attempts": [], "principles": {}, "_text": resources[code_name].decode("utf-8")})
        files = [{**r, "original_resource": r["resource"], "resource": resolve_ref(r)} for r in record["files"]]
        entry["attempts"].append({"record": ref, "recorded_status": record["status"], "files": files,
            "input_bindings": record.get("input_bindings", []),
            "cost": {k: record[k] for k in ("elapsed_seconds", "returncode", "seconds") if k in record}})
        for digest in {ref["sha256"], code["sha256"], *(r["sha256"] for r in record["files"])}:
            for item in associated.get(digest, []):
                entry["principles"][item["sha256"]] = item
        entry["_text"] += "\n" + raw.decode("utf-8")
    for entry in programs.values():
        linked = []
        # Keep the supplied catalogue order, independent of dependency-set order.
        for item in principles:
            if item["sha256"] not in entry["principles"]:
                continue
            record = json.loads(resources[item["resource"]])
            checks = [{"resource": key, **binding(resources[key]),
                       "outcomes": json.loads(resources[key])["checks"]} for key in item["required_feedback"]]
            linked.append({"principle": reference(item["resource"], resources),
                           **{k: record[k] for k in ("title", "decision", "claims", "reason")}, "checks": checks})
        entry["_text"] += "\n" + json_text(linked)
        # Search the complete claims/checks, but navigate by their exact references.
        # Repeating a full report for every program can overwhelm one result page.
        # The existing read operation exposes every original field and its scope.
        entry["principles"] = [
            {k: item[k] for k in ("principle", "title", "decision")} |
            {"checks": [{k: check[k] for k in ("resource", "sha256", "byte_count")}
                        for check in item["checks"]]}
            for item in linked]
    return list(programs.values())


def recall_programs(index, query):
    """Search exact code and linked claims/checks; retain every recorded attempt."""
    terms = list(dict.fromkeys(query.casefold().split()))
    return [{k: v for k, v in entry.items() if k != "_text"} for entry in index
            if all(term in entry["_text"].casefold() for term in terms)]


def prepare_research_collection(output, *, base_task, research_runs):
    """Import explicit completed lattice runs through the existing history writer.

    Whole-run imports retain failures and superseded versions. Completion here
    means an explicit research or model disposition has been recorded, not a
    scientific verdict. Paths select local inputs and never enter model tools.
    """
    from autotqft.realization.study_handoff import reopen_lattice_run
    runs = [Path(run).resolve(strict=True) for run in research_runs]
    if not runs or len(set(runs)) != len(runs):
        raise ValueError("Register a nonempty collection of distinct completed lattice runs.")
    destination = Path(output).resolve()
    if (destination.exists() or destination.is_relative_to(Path(base_task).resolve()) or
            any(destination.is_relative_to(run) for run in runs)):
        raise ValueError("Prepare a fresh research collection outside its original runs.")
    snapshots = []
    for run in runs:
        archive = reopen_lattice_run(run)
        if archive.get('decision') is None:
            raise ValueError("Register completed research with an explicit recorded disposition.")
        accounting = run / "autotqft-dsh-run.json"
        if accounting.exists():
            terminal = json.loads(accounting.read_bytes())["body"]["terminal"]
            if terminal.get("state") != "completed" or terminal.get("written_last") is not True:
                raise ValueError("A registered DSH research run must have its completed terminal.")
        snapshots.append((run / "worker/ledger.json").read_bytes())
    manifest, inputs, _ = read_task(base_task)
    files = {e["name"]: (e["kind"], inputs.selected(e["name"])) for e in manifest["files"]}
    for run, snapshot in zip(runs, snapshots):
        files = construction_inputs(files, research_run=run)
        if (run / "worker/ledger.json").read_bytes() != snapshot:
            raise ValueError("Registered research changed during collection preparation.")
    return freeze_task(output, role="lattice_proposer", files=files)


def current_feedback(principles, resources):
    """Resolve this round's guide to current read identifiers, without ranking."""
    key = "inputs/construction-feedback.json"
    if key not in resources:
        return None
    guide = json.loads(resources[key])
    requests = []
    for row in guide["required_responses"]:
        expected = {k: row["principle"][k] for k in ("sha256", "byte_count")}
        matches = [p for p in principles if binding(resources[p["resource"]]) == expected]
        if len(matches) != 1:
            raise ValueError("Current construction feedback needs one exact imported principle.")
        parent = matches[0]
        checks = [r for r in parent["required_feedback"] if binding(resources[r]) == row["report"]]
        if len(checks) != 1:
            raise ValueError("Current construction feedback needs its exact required check.")
        requests.append({"principle": parent["resource"], "title": parent["title"], "check": checks[0]})
    continuation = {}
    if guide.get("continuation") is not None:
        _, resolve_ref = _catalogue(resources)
        name = resolve_ref(guide["continuation"])
        decision = json.loads(resources[name])
        if decision.get('operation') == 'lattice_decision' and decision.get('action') in {'research', 'check'}:
            cited = decision['sources']
        elif decision.get("operation") == "research_decision" and decision.get("decision") == "continue":
            cited = decision["sources"]
        elif (decision.get("decision") == "research" and decision.get("revision") == "previous"
              and decision.get("decision_authority") == "proposer_research_decision_not_a_scientific_verdict"
              and set(decision.get("subject", {})) == {"model_binding", "source_binding", "origin"}):
            cited = decision["feedback"]
        else:
            raise ValueError("A research continuation needs its explicit recorded decision.")
        continuation = {"continuation": {**reference(name, resources), "sources": [
            {**ref, "original_resource": ref["resource"], "resource": resolve_ref(ref)}
            for ref in cited]}}
    return {"resource": key, "requests": requests, "remaining_rounds": guide["remaining_rounds"], **continuation}


def reopen_sources(root, ledger, materials, records, references=()):
    """Retain explicitly cited proposal/response context without importing later work.

    Research prefixes already contain their own files. A cited model also needs
    its source, physical conditions and predecessor; a cited response needs its
    subject and feedback.
    These are retained proposer records, not independent scientific checks.
    """
    from autotqft.lattice.materials import read as read_file

    pending = list(references) + [ref for record in records for ref in dependencies(record)]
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
        if 'physical_conditions_binding' in record:
            key = prefix + 'physical_conditions.json'
            materials[key] = read_file(root, key, record['physical_conditions_binding'])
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
            version = re.fullmatch(r"revisions/(r[0-9]+)/(record\.json|model\.json|source\.md|physical_conditions\.json|proposal\.json|model\.md)", key)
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


def prepare_construction_task(output, *, base_task, research_run, principle=None, checks=()):
    """Prepare one independent task from its checked base and selected history."""
    for source in (base_task, research_run):
        if Path(output).resolve().is_relative_to(Path(source).resolve()):
            raise ValueError("Prepare construction inputs outside the source evidence.")
    manifest, inputs, _ = read_task(base_task)
    files = {e["name"]: (e["kind"], inputs.selected(e["name"])) for e in manifest["files"]}
    files = construction_inputs(files, research_run=research_run, principle=principle, checks=checks)
    return freeze_task(output, role="lattice_proposer", files=files)


def construction_inputs(files, *, research_run, principle=None, checks=()):
    """Compose a selected prefix, or all recorded principles, without writing.

    Keep the full frozen input context and all research up to this principle.
    The base may already contain independently selected histories. Append one
    selection with all its current checks, retaining those earlier selections.
    Include cited model/response records with their source, predecessor and
    feedback dependencies. Identical historical payloads share a content-derived
    name; current task inputs retain separate names and lifetimes. Transcript,
    local settings and unrelated later work are excluded. Original PDF references
    stay binary alongside extracted text; other binary research payloads retain
    their exact bytes as opaque .bin references.

    With no principle selection, expose every principle recorded in this run
    and its explicitly indexed input histories, in original order. Merge exact
    duplicate versions and their required checks, never rank or select by outcome.
    This is a supplied archive, not a filesystem search or a complete knowledge
    base. Earlier unindexed versions require their original run to be supplied.
    Runs without a principle still retain their research notes and failures as
    references. The scoped research ledger records the captured denominator.
    """
    # Reuse the public retained-artifact reader; it never follows supplied links.
    from autotqft.lattice.materials import read as read_file

    if principle is not None and not re.fullmatch(r"research/[0-9]+/record.json", principle):
        raise ValueError("Select a principle recorded by this session.")
    # Compose values before the final task writer. No intermediate snapshot or
    # dependency on a previous task directory is introduced by this operation.
    files = dict(files)
    manifest = {"files": [{"name": name, "kind": kind} for name, (kind, _) in files.items()]}
    inputs = {name: material_store.data(raw) for name, (_, raw) in files.items()}
    read_history(manifest, {"inputs/" + name: raw for name, raw in inputs.items()})
    root = Path(research_run) / "lattice"
    old_manifest, old_inputs, raw_manifest = read_task(root / "inputs")
    ledger_raw = read_file(research_run, "worker/ledger.json")
    ledger = json.loads(ledger_raw)["lattice_proposal"]
    if ledger["input_binding"] != binding(raw_manifest):
        raise ValueError("Research ledger and input snapshot differ.")
    records = ledger.get("research", [])
    if principle is None:
        stop = len(records)
    else:
        matches = [i for i, ref in enumerate(records) if ref["resource"] == principle]
        if len(matches) != 1:
            raise ValueError("Select one recorded construction principle.")
        stop = matches[0] + 1
    materials = {"inputs/" + name: raw for name, raw in old_inputs.items()}
    materials["inputs/inputs.json"] = raw_manifest
    if principle is None:
        materials["research-ledger.json"] = json_text(ledger).encode()
    prefix_records = []
    for ref in records[:stop]:
        raw = read_file(root, ref["resource"], ref)
        materials[ref["resource"]] = raw
        record = json.loads(raw)
        prefix_records.append(record)
        for item in record["files"]:
            materials[item["resource"]] = read_file(root, item["resource"], item)
    context = []
    if principle is None:
        keys = (["revisions/" + r["revision"] + "/record.json" for r in ledger["revisions"]] +
                [r["resource"] for r in ledger["responses"]])
        context = [{"resource": key, **binding(read_file(root, key))} for key in keys]
    reopen_sources(root, ledger, materials, prefix_records, context)
    imported = read_history(old_manifest, materials)
    selections = ([view(principle, materials)] if principle is not None else
                  imported + [view(ref["resource"], materials)
                              for ref, record in zip(records[:stop], prefix_records)
                              if record.get("operation") == "construction_principle"])
    refs = {}
    for name, raw in materials.items():
        # Historical dependencies own content-derived names. Current task
        # slots may be replaced in a later round, even when their bytes match.
        dest = reference_name(name, raw, prefix="history")
        if dest in files and (files[dest][0], material_store.data(files[dest][1])) != ("reference", raw):
            raise ValueError("History input name collides with the base task.")
        # These bytes were checked above in this operation. Preserve their
        # resolved original rather than reading and hashing the payload again.
        original = (raw if name == 'research-ledger.json' else
                    material_store.Material(material_store.location(root, name)[0], raw))
        files[dest] = ("reference", original)
        refs[name] = {"resource": "inputs/" + dest, **binding(raw)}
    indices = {json.loads(inputs[e["name"]])["principle"]["sha256"]:
               (e["name"], json.loads(inputs[e["name"]]))
               for e in manifest["files"] if e["kind"] == "construction_history"}
    if principle is not None and selections[0]["sha256"] in indices:
        raise ValueError("Import each construction principle once with all required feedback.")
    subjects = {item["sha256"]: {"principle_binding": binding(materials[item["resource"]])}
                for item in selections}
    feedback = {digest: [] for digest in subjects}
    for item in selections:
        feedback[item["sha256"]].extend(materials[key] for key in item["required_feedback"])
    for path in checks:
        path = Path(path)
        raw = read_file(path.parent, path.name)
        report = json.loads(raw)
        subject = report.get("subject") if isinstance(report, dict) else None
        digest = next((key for key, expected in subjects.items() if subject == expected), None)
        if digest is None:
            raise ValueError("Construction check must bind an exact subject in the supplied selection.")
        read_scoped_check(raw, subjects[digest])
        feedback[digest].append(raw)
    check_offset = sum(e["kind"] == "construction_check" for e in manifest["files"])
    for item in selections:
        digest = item["sha256"]
        if digest not in indices:
            name = "construction-history-%04d.json" % (len(indices) + 1) if indices else "construction-history.json"
            if name in files:
                raise ValueError("Construction history name collides with the base task.")
            indices[digest] = (name, {"principle": refs[item["resource"]], "required_feedback": [],
                "files": list({ref["resource"]: ref for ref in refs.values()}.values()),
                "origin": {"ledger_binding": binding(ledger_raw), "input_binding": binding(raw_manifest)}})
        name, index = indices[digest]
        for raw in feedback[digest]:
            read_scoped_check(raw, subjects[digest])
            bound = binding(raw)
            if any({k: ref[k] for k in bound} == bound for ref in index["required_feedback"]):
                continue
            check_offset += 1
            check_name = "construction-check-%04d.json" % check_offset
            if check_name in files:
                raise ValueError("Construction feedback name collides with the base task.")
            files[check_name] = ("construction_check", raw)
            index["required_feedback"].append({"resource": "inputs/" + check_name, **bound})
        files[name] = ("construction_history", json_text(index).encode())
    # Validate the complete catalogue before writing a new task. In particular,
    # a second selection cannot expose a checkless duplicate of a checked version.
    read_history({"files": [{"name": name, "kind": kind} for name, (kind, _) in files.items()]},
                 {"inputs/" + name: material_store.data(raw) for name, (_, raw) in files.items()})
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("output", "base-task", "research-run"):
        parser.add_argument("--" + name, required=True)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--principle")
    selection.add_argument("--all-principles", action="store_true",
                           help="Import every recorded principle and indexed input history without outcome selection.")
    parser.add_argument("--check", action="append", default=[])
    args = parser.parse_args()
    result = prepare_construction_task(args.output, base_task=args.base_task,
                research_run=args.research_run, principle=args.principle, checks=args.check)
    print(json_text(result), end="")


if __name__ == "__main__":
    main()
