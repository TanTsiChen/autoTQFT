"""Reopen one proposal/study correspondence and prepare downstream role inputs.

These checks bind existing research records. They do not rerun verification or
ED, certify upstream access isolation, or judge finite-size evidence strength.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile

import jsonschema

from autotqft.lattice.expressions import load, loads
from autotqft.realization.category_input import check_category_input, export_category_input
from autotqft.realization.lattice_task import (
    binding, candidate_context, inherited_context, definition_or_source_defects, freeze_task, json_text, read_proposal_check, read_task, reference_name, REFERENCES)
from autotqft.lattice.numerical_input import prepare_numerical_input, prepare_numerical_study
from autotqft.realization.resource_read import read_file
from autotqft.realization import numerical_storage as storage
from autotqft.lattice.products import read_candidate, read_selection
from autotqft.lattice import materials


def reopen_research(root, references, *, reader=None):
    """Check retained research records and payloads without granting check authority."""
    read_file = materials.read
    read = read_file if reader is None else reader
    if not isinstance(references, list):
        raise ValueError("Expected an ordered research record list.")
    for ordinal, ref in enumerate(references, 1):
        prefix = "research/%04d/" % ordinal
        if ref["resource"] != prefix + "record.json":
            raise ValueError("Invalid or reordered research reference.")
        material = json.loads(read(root, ref["resource"], ref))
        for resource in material["files"]:
            if not resource["resource"].startswith(prefix):
                raise ValueError("Research payload belongs to a different record.")
            read(root, resource["resource"], resource, check_only=True)
    return deepcopy(references)



def lattice_checkpoint(run, *, checkpoint=False, reader=None):
    """Read the owning ledger and its ordered, complete resource commitments.

    Historical completed evidence keeps its recorded format. Attempt recovery
    requires the current complete checkpoint; it never invents missing bindings
    or treats a transcript acknowledgement as the worker's commit authority.
    """
    read_file = materials.read
    from autotqft.lattice.materials import reader as checked_reader
    read = reader or checked_reader()
    raw = read(run, 'worker/ledger.json')
    worker = json.loads(raw)
    ledger = worker['lattice_proposal']
    resources = ledger.get('resources')
    if checkpoint and resources is None:
        raise ValueError('This lattice checkpoint lacks the ordered resource bindings required for recovery; use its producing revision.')
    references = None
    if resources is not None:
        if (not isinstance(resources, list) or any(not isinstance(ref, dict) or
                set(ref) != {'resource', 'sha256', 'byte_count'} or
                not isinstance(ref['resource'], str) or ref['resource'].startswith('inputs/')
                for ref in resources)):
            raise ValueError('Invalid retained lattice resource catalogue.')
        references = {ref['resource']: ref for ref in resources}
        if len(references) != len(resources):
            raise ValueError('Duplicate retained lattice resource.')
    manifest_path = Path(run) / 'autotqft-dsh-run.json'
    if checkpoint and manifest_path.exists():
        manifest = json.loads(read(run, manifest_path.name))
        if manifest['body']['session'].get('worker_ledger_sha256') != binding(raw)['sha256']:
            raise ValueError('The lattice checkpoint differs from its retained invocation.')
    return worker, raw, references



def lattice_resource_reader(root, references, reader):
    """Bind every selected immutable resource at its existing read boundary."""
    def read(owner, name, expected=None, *, check_only=False):
        if Path(owner) == root and not name.startswith('inputs/') and references is not None:
            if name not in references:
                raise ValueError('A lattice resource is absent from its retained catalogue: ' + name)
            reference = references[name]
            if expected is not None and any(expected[k] != reference[k] for k in ('sha256', 'byte_count')):
                raise ValueError('A lattice resource differs from its recorded binding: ' + name)
            expected = reference
        return reader(owner, name, expected, check_only=check_only)
    return read



def read_lattice_decision(run, *, checkpoint=False, task=None):
    """Read a committed decision and its selected evidence, not an entire run.

    Invocation discovery owns the input/ledger join. Independent product readers
    own the selected scientific bytes; full invocation audit and recovery remain
    with read_lattice_run.
    """
    from autotqft.lattice.research import read_decision
    from autotqft.lattice.products import read_selection
    from autotqft.realization.lattice_task import read_research_feedback

    reader = materials.reader()
    worker, _, references = lattice_checkpoint(run, checkpoint=checkpoint, reader=reader)
    ledger = worker['lattice_proposal']
    root = Path(run) / 'lattice'
    prepared = read_task(root / 'inputs')
    if task is not None and read_task(task) != prepared:
        raise ValueError('The lattice decision did not consume its prepared inputs.')
    ref = ledger.get('decision')
    if ref is None:
        # Pre-cutover archives have no explicit decision receipt. Their existing
        # reader owns that one-time interpretation; new products never use it.
        return reopen_lattice_run(run, checkpoint=checkpoint).get('decision')
    read = lattice_resource_reader(root, references, reader)
    _, inputs, manifest = prepared
    if binding(manifest) != ledger['input_binding']:
        raise ValueError('The decision invocation changed its prepared inputs.')
    feedback = read_research_feedback({'inputs/' + name: raw for name, raw in inputs.items()})
    required = [item['resource'] for item in (feedback or {}).get('reports', [])]
    parent = None
    if 'predecessor.json' in inputs:
        parent = json.loads(inputs['predecessor.json'])
        for item in parent['files'].values():
            if binding(inputs[item['name']]) != {key: item[key] for key in ('sha256', 'byte_count')}:
                raise ValueError('Changed predecessor input.')
        if parent['category_binding'] != binding(inputs['category.json']):
            raise ValueError('The predecessor category input differs.')
        required.extend('inputs/' + name for name in parent['required_feedback'])
    raw = read(root, ref['resource'], ref)
    selected_read = lambda item: read(root, item['resource'], item)
    choice = read_decision(raw, read=selected_read, required_sources=required)
    if choice['input_binding'] != ledger['input_binding']:
        raise ValueError('The decision changed its invocation input binding.')
    if choice.get('candidate') is not None:
        selected = choice['candidate']
        record = json.loads(selected_read(selected))
        if parent and selected['resource'] == 'inputs/' + parent['files']['record.json']['name']:
            revision = 'previous'
        else:
            revision = record['revision']
            if (selected['resource'] != 'revisions/' + revision + '/record.json' or
                    [row for row in ledger['revisions'] if row['revision'] == revision] != [record]):
                raise ValueError('The decision selected an unavailable candidate record.')
            if record['status'] == 'definition_valid_proposal':
                product = read_selection(selected, read=selected_read)
                if product['proposal']['category_resource'] != {
                        'resource': 'inputs/category.json', **binding(inputs['category.json'])}:
                    raise ValueError('The selected candidate changed its target input.')
                if product['proposal']['research_input_binding'] != ledger['input_binding']:
                    raise ValueError('The selected candidate changed its research inputs.')
            else:
                # Invalid definitions can still be selected for analysis or
                # abandonment; they retain their actual model and source.
                for name, field in (('model.json', 'model_binding'), ('source.md', 'source_binding')):
                    read(root, 'revisions/' + revision + '/' + name, record[field])
                if 'physical_conditions_binding' in record:
                    read(root, 'revisions/' + revision + '/physical_conditions.json', record['physical_conditions_binding'])
        if choice['action'] == 'study' and record['status'] != 'definition_valid_proposal':
            raise ValueError('A study selected an invalid physical definition.')
        choice['revision'] = revision
        choice['subject'] = {key: record[key] for key in ('model_binding', 'source_binding')}
    if 'numerical_research' in choice:
        packet = numerical_research(choice['numerical_research'])
        if packet.get('selection_context') != 'target_aware_lattice_proposer':
            raise ValueError('A lattice-selected question lost its selection context.')
    return {**ref, **choice}



def reopen_lattice_run(run, *, checkpoint=False):
    """Reopen every submission and response, including failed and unselected work.

    This checks retained records and explicit choices, not the category or the
    science. A selected valid candidate additionally uses reopen_proposal.
    Checkpoint recovery selects only registered complete units and returns
    their checked bytes for restoration; uncommitted files stay in the original
    attempt. Ordinary completed-run readers still require the full inventory.
    """
    result, _ = read_lattice_run(run, checkpoint=checkpoint)
    return result



def read_lattice_run(run, *, checkpoint=False):
    """Return the checked result and its inputs for this owning operation only."""
    read_file = materials.read
    root = Path(run) / "lattice"
    from autotqft.lattice.materials import reader as checked_reader
    reader = checked_reader()
    worker, ledger_raw, references = lattice_checkpoint(run, checkpoint=checkpoint, reader=reader)
    checked_read = lattice_resource_reader(root, references, reader)
    files = {}
    used = set()

    def read(owner, name, expected=None, *, check_only=False):
        raw = checked_read(owner, name, expected, check_only=check_only and not checkpoint)
        if Path(owner) == root and not name.startswith('inputs/'):
            used.add(name)
            if checkpoint:
                files[name] = raw
        return None if check_only else raw

    manifest, inputs, raw_manifest = read_task(root / "inputs")
    from autotqft.realization.construction_research import dependencies as construction_dependencies
    ledger = worker["lattice_proposal"]
    if ledger["input_binding"] != binding(raw_manifest):
        raise ValueError("Lattice inputs differ from their recorded session.")
    subjects = {}
    for ordinal, record in enumerate(ledger["revisions"], 1):
        revision = "r%04d" % ordinal
        prefix = "revisions/" + revision + "/"
        if (record["revision"] != revision or record["ordinal"] != ordinal or
                json_text(record) != json_text(json.loads(read(root, prefix + "record.json")))):
            raise ValueError("A lattice submission differs from its recorded order or contents.")
        for name, field in (("model.json", "model_binding"), ("source.md", "source_binding")):
            read(root, prefix + name, record[field], check_only=True)
        if 'physical_conditions_binding' in record:
            read(root, prefix + 'physical_conditions.json', record['physical_conditions_binding'], check_only=True)
        if record['status'] == 'definition_valid_proposal':
            proposal = json.loads(read(root, prefix + 'proposal.json', record.get('proposal_binding')))
            if (not isinstance(proposal, dict) or
                    proposal.get('model', {}).get('binding') != record['model_binding'] or
                    proposal.get('source', {}).get('binding') != record['source_binding'] or
                    proposal.get('research_input_binding') != ledger['input_binding']):
                raise ValueError('A lattice proposal changed its recorded model, source or inputs.')
            category_ref = {'resource': 'inputs/category.json', **binding(inputs['category.json'])}
            if (proposal.get('category_resource') != category_ref if 'category_resource' in proposal else
                    proposal.get('category_input') != json.loads(inputs['category.json'])):
                raise ValueError('A lattice proposal changed its target input.')
            if read(root, prefix + 'model.md').decode() != proposal['model'].get('readable_definition'):
                raise ValueError('A lattice proposal changed its readable physical definition.')
        subjects[revision] = record
    directory = root / "revisions"
    if not checkpoint and directory.exists() and {p.name for p in directory.iterdir()} != set(subjects):
        raise ValueError("A lattice submission is missing from the recorded history.")
    required = set()
    if "predecessor.json" in inputs:
        parent = json.loads(inputs["predecessor.json"])
        for ref in parent["files"].values():
            if binding(inputs[ref["name"]]) != {k: ref[k] for k in ("sha256", "byte_count")}:
                raise ValueError("Changed predecessor input.")
        if parent["category_binding"] != binding(inputs["category.json"]):
            raise ValueError("The predecessor category input differs.")
        previous = json.loads(inputs[parent["files"]["record.json"]["name"]])
        subjects["previous"] = {**previous, "origin": parent["origin"]}
        required = {"inputs/" + name for name in parent["required_feedback"]}
    kinds = {"inputs/" + entry["name"]: entry["kind"] for entry in manifest["files"]}
    responses = []
    for ordinal, entry in enumerate(ledger["responses"], 1):
        key = "responses/%04d.json" % ordinal
        raw = read(root, key)
        record = json.loads(raw)
        if json_text(entry) != json_text({"resource": key, **record}):
            raise ValueError("A lattice proposer response differs from its ledger.")
        subject = subjects[record["revision"]]
        expected = {k: subject[k] for k in ("model_binding", "source_binding")}
        if "origin" in subject:
            expected["origin"] = subject["origin"]
        if json_text(record["subject"]) != json_text(expected):
            raise ValueError("A lattice proposer response changed its subject.")
        if record["decision"] not in {"continue", "revise", "research", "stop"}:
            raise ValueError("Unknown lattice proposer research decision.")
        if "numerical_research" in record:
            if record["decision"] not in {"continue", "revise"}:
                raise ValueError("This response does not request numerical follow-up.")
            packet = numerical_research(record["numerical_research"])
            if packet.get("selection_context") != "target_aware_lattice_proposer":
                raise ValueError("A lattice-selected question must retain its selection context.")
        if record["decision"] == "research" and record["revision"] != "previous":
            raise ValueError("A candidate research response must address previous.")
        if "stop_kind" in record and (record["decision"] != "stop" or record["stop_kind"] not in {
                "pause", "abandon_candidate", "complete_episode"}):
            raise ValueError("Invalid lattice proposer stop kind.")
        if not record["feedback"]:
            raise ValueError("A lattice proposer response needs its frozen references.")
        for ref in record["feedback"]:
            payload = read(root, ref["resource"], ref)
            if kinds.get(ref["resource"]) == "proposal_check":
                read_proposal_check(payload, subject)
            elif (kinds.get(ref["resource"]) not in {"blind_feedback", "numerical_evidence", "target_aware_analysis"} and
                  not re.fullmatch(r"revisions/r[0-9]+/record\.json", ref["resource"])):
                raise ValueError("A response cites an unavailable feedback kind.")
        if record["revision"] == "previous" and not required <= {r["resource"] for r in record["feedback"]}:
            raise ValueError("A lattice proposer response omitted required feedback.")
        if "successor" in record:
            successor = subjects[record["successor"]["revision"]]
            if (record["revision"] != "previous" or record["decision"] != "revise" or
                    successor.get("predecessor") != "previous" or
                    successor.get("predecessor_origin") != subject.get("origin") or
                    successor["status"] != "definition_valid_proposal" or
                    json_text(record["successor"]) != json_text({k: successor[k] for k in
                        ("revision", "model_binding", "source_binding")})):
                raise ValueError("The selected successor is not the bound direct revision.")
        responses.append({"resource": key, **binding(raw), **record})
    directory = root / "responses"
    if not checkpoint and materials.names(directory) != {Path(r["resource"]).name for r in responses}:
        raise ValueError("A lattice proposer response is missing from the recorded history.")
    research = reopen_research(root, ledger.get("research", []), reader=read)
    from autotqft.realization.lattice_task import read_research_feedback
    feedback = read_research_feedback({'inputs/' + name: raw for name, raw in inputs.items()})
    if feedback:
        required.update(ref['resource'] for ref in feedback['reports'])
    decision = None
    for ref in research:
        record = json.loads(read(root, ref["resource"], ref))
        if record.get("operation") != "research_decision":
            continue
        if (record.get("decision") not in {"continue", "pause", "complete_episode"} or
                not isinstance(record.get("reason"), str) or not record["reason"].strip() or
                record.get("input_binding") != binding(raw_manifest) or
                not isinstance(record.get("sources"), list) or not record["sources"]):
            raise ValueError("Invalid or unbound lattice research decision.")
        for source in record["sources"]:
            read(root, source["resource"], source, check_only=True)
        decision = {**ref, **record}
    # The latest explicit decision selects the next action. Historical
    # response/research records keep their original bytes; normalize their
    # selected action only in this public read view.
    choice = None
    for ref in research:
        record = json.loads(read(root, ref['resource'], ref))
        if record.get('operation') != 'lattice_decision':
            continue
        if record.get('input_binding') != ledger['input_binding']:
            raise ValueError('The lattice decision changed its research inputs.')
        for dependency in construction_dependencies(record):
            read(root, dependency['resource'], dependency, check_only=True)
        from autotqft.lattice.research import decide
        rebuilt = decide(action=record['action'], reason=record['reason'], sources=record['sources'],
            candidate=record.get('candidate'), checks=record.get('checks', []),
            numerical_research=record.get('numerical_research'), stop_kind=record.get('stop_kind'),
            required_sources=required)
        if any(record.get(key) != value for key, value in rebuilt.items()):
            raise ValueError('The retained decision changed its declared meaning.')
        choice = {**ref, **record}
        if 'candidate' in record:
            key = record['candidate']['resource']
            candidate_names = {'revisions/' + name + '/record.json': name for name in subjects if name != 'previous'}
            if 'previous' in subjects:
                candidate_names['inputs/' + parent['files']['record.json']['name']] = 'previous'
            if key not in candidate_names:
                raise ValueError('The decision selected an unavailable candidate record.')
            revision = candidate_names[key]
            subject = subjects[revision]
            if record['action'] == 'study' and subject['status'] != 'definition_valid_proposal':
                raise ValueError('A study selected an invalid physical definition.')
            choice['revision'] = revision
            choice['subject'] = {k: subject[k] for k in ('model_binding', 'source_binding')}
        if 'numerical_research' in record:
            packet = numerical_research(record['numerical_research'])
            if packet.get('selection_context') != 'target_aware_lattice_proposer':
                raise ValueError('A lattice-selected question lost its selection context.')
    expected_choice = None if choice is None else {key: choice[key] for key in ('resource', 'sha256', 'byte_count')}
    if ledger.get('decision') != expected_choice:
        raise ValueError('The checkpoint decision differs from its latest retained product.')
    if choice is None:
        if responses:
            previous_choice = responses[-1]
            selected = previous_choice.get('successor', {}).get('revision', previous_choice['revision'])
            action = {'continue': 'study', 'revise': 'study' if 'successor' in previous_choice else 'research',
                      'research': 'research', 'stop': 'stop'}[previous_choice['decision']]
            choice = {**previous_choice, 'action': action, 'revision': selected,
                      'subject': {k: subjects[selected][k] for k in ('model_binding', 'source_binding')},
                      'sources': previous_choice['feedback']}
        elif decision is not None:
            action = 'research' if decision['decision'] == 'continue' else 'stop'
            choice = {**decision, 'action': action,
                      **({'stop_kind': decision['decision']} if action == 'stop' else {})}
        pending = []
        for ref in research:
            row = json.loads(read(root, ref['resource'], ref))
            if row.get('operation') == 'construction_principle' and 'check_request' in row:
                pending.append({'subjects': {'principle_binding': ref}, **row['check_request']})
        if pending and (choice is None or choice['action'] == 'research'):
            choice = {**(choice or {}), 'action': 'check', 'checks': pending}
    if references is not None:
        if set(references) != used:
            raise ValueError('The lattice catalogue differs from its registered complete units.')
        if checkpoint:
            files = {name: files[name] for name in references}
    result = {"responses": responses, "decision": choice, "revisions": ledger["revisions"],
            "research": research,
            **({'worker_ledger': worker, 'files': files} if checkpoint else {}),
            **({"research_decision": decision} if decision is not None else {}),
            "request_errors": [{k: e.get(k) for k in ("method", "class", "reason")} for e in worker["errors"]],
            "input_binding": binding(raw_manifest), "ledger_binding": binding(ledger_raw)}
    return result, inputs


def selected_proposal(reference, *, read, category_root):
    """Join one independent candidate selection to its original checked target.

    The caller resolves its selected resource bytes, not a producing invocation.
    Research bookkeeping and retained context have no scientific authority.
    """
    originals = {}
    def selected_bytes(ref):
        value = read(ref)
        if isinstance(value, materials.Material):
            originals[ref['resource']] = value
        return materials.data(value)
    selected = read_selection(reference, read=selected_bytes)
    files = materials.Files()
    prefix = str(PurePosixPath(reference['resource']).parent) + '/'
    for name, raw in selected['files'].items():
        files.add(name, originals.get(prefix + name, raw))
    context = materials.Files()
    references = [selected['proposal']['category_resource'], *selected['proposal'].get('research_context', [])]
    for name, item in selected['context'].items():
        context[name] = item
        ref = next(ref for ref in references if PurePosixPath(ref['resource']).name == name)
        if ref['resource'] in originals:
            context.originals[name] = (item[0], originals[ref['resource']])
    selected.update(files=files, context=context)
    category = json.loads(selected['context']['category.json'][1])
    uncomputed = check_category_input(category, export_category_input(category_root))
    return {**selected, 'physical': prepare_numerical_input(selected['model']),
            'origin': {'revision': selected['record']['revision'],
                       'record_binding': {k: reference[k] for k in ('sha256','byte_count')}},
            **({'uncomputed_category_diagnostics': uncomputed} if uncomputed else {})}


def reopen_proposal(run, revision, category_root, *, reference=None):
    """Select a committed candidate, or read an already selected product.

    Discovery by run/revision checks the original ledger once. A bound product
    reference reads directly; older records retain their original archive join.
    """
    read_file = materials.read
    if not re.fullmatch(r"r[0-9]+", revision):
        raise ValueError("Expected an explicit retained revision identifier.")
    root = Path(run) / "lattice"
    if reference is not None:
        if reference['resource'] != 'revisions/' + revision + '/record.json':
            raise ValueError('The selected candidate reference differs from its revision.')
        return selected_proposal(reference, read=lambda ref: materials.select(root, ref['resource']),
                                 category_root=category_root)
    from autotqft.lattice.materials import reader as checked_reader
    reader = checked_reader()
    worker, ledger_raw, references = lattice_checkpoint(run, reader=reader)
    read = lattice_resource_reader(root, references, reader)
    ledger = worker["lattice_proposal"]
    record_raw = read(root, 'revisions/' + revision + '/record.json')
    record = json.loads(record_raw)
    records = [r for r in ledger['revisions'] if r['revision'] == revision]
    if records != [record] or record['status'] != 'definition_valid_proposal':
        raise ValueError('The selected revision is not a retained definition-valid proposal.')
    if 'proposal_binding' in record:
        ref = {'resource': 'revisions/' + revision + '/record.json', **binding(record_raw)}
        return selected_proposal(ref, read=lambda item: materials.select(root, item['resource']), category_root=category_root)
    # Historical archive records did not commit an independent proposal/context.
    # Keep their actual evidence reader, without inventing successor fields.
    manifest, inputs, raw_manifest = read_task(root / 'inputs')
    if ledger["input_binding"] != binding(raw_manifest):
        raise ValueError("Proposal input manifest does not match its ledger.")
    files = {name: read(root, "revisions/" + revision + "/" + name)
             for name in ("record.json", "model.json", "source.md", "proposal.json")}
    record = json.loads(files["record.json"])
    candidate = read_candidate(files["proposal.json"], model=files["model.json"], source=files["source.md"])
    proposal = candidate["proposal"]
    records = [r for r in ledger["revisions"] if r["revision"] == revision]
    if records != [record] or record["status"] != "definition_valid_proposal":
        raise ValueError("The selected revision is not a retained definition-valid proposal.")
    if 'physical_conditions_binding' in record:
        files['physical_conditions.json'] = read(root, 'revisions/' + revision + '/physical_conditions.json',
                                                 record['physical_conditions_binding'])
    for name, field in (("model.json", "model_binding"), ("source.md", "source_binding")):
        if record[field] != proposal[name.split(".")[0]]["binding"]:
            raise ValueError("Proposal source/model binding differs.")
    category = json.loads(inputs["category.json"])
    current_category = export_category_input(category_root)
    uncomputed = check_category_input(category, current_category)
    # Read the assertion in the recorded proposal without rewriting old archives.
    category_ref = {"resource": "inputs/category.json", **binding(inputs["category.json"])}
    category_matches = (proposal.get("category_resource") == category_ref
                        if "category_resource" in proposal else "category_input" in proposal)
    if "category_input" in proposal:
        category_matches = category_matches and json_text(proposal["category_input"]) == json_text(category)
    if not category_matches or proposal["research_input_binding"] != binding(raw_manifest):
        raise ValueError("Proposal target does not match the reopened category and task.")
    research = record.get("research", [])
    if not isinstance(research, list) or research != ledger.get("research", [])[:len(research)]:
        raise ValueError("Proposal research references differ from its recorded history.")
    reopen_research(root, research, reader=read)
    # Research inputs remain on the target-aware side; only physical H enters
    # the numerical view. Content binding supplies no independent-check authority.
    # Physical-only export is checked against the actual numerical input below.
    physical = prepare_numerical_input(candidate["model"])
    origin = {"revision": revision, "record_binding": binding(files["record.json"]),
              "input_manifest_binding": binding(raw_manifest), "ledger_binding": binding(ledger_raw)}
    return {**candidate, "files": files, "physical": physical,
            "context": candidate_context(manifest, inputs),
            "record": record, "origin": origin,
            **({"uncomputed_category_diagnostics": uncomputed} if uncomputed else {})}


def _reopen_experiment_jobs(root, ledger, experiments, physical, files, read_file):
    """Join each collected experiment to its original complete C output."""
    from autotqft.realization.numerical_program import encoded, mps_input_references
    from autotqft.realization.numerical_jobs import retained_task_bindings, measurement_stages
    owners = {}
    for key, job in ledger.get("jobs", {}).items():
        measurement = 'measurement_request' in job
        valid_key = bool(re.fullmatch(r'nexec-[0-9a-f]{32}', key)) if measurement else key in experiments
        if not valid_key or not job.get("collection") or job.get("source", {}).get("resource") != "jobs/" + key + ".json":
            raise ValueError("Every submitted experiment must have its retained terminal collection.")
        raw = read_file(root, job["source"]["resource"], job["source"])
        files[job["source"]["resource"]] = raw
        provenance = json.loads(raw)
        if not {"execution_result_binding", "execution_request_binding"} <= set(provenance):
            raise ValueError("A collected experiment lost its original provenance.")
        succeeded = job['state'] == 'SUCCEEDED'
        source, request_path, result_path, input_path = storage.collection(
            root, key, measurement=measurement, succeeded=succeeded)
        result = json.loads(read_file(result_path.parent, result_path.name, provenance['execution_result_binding']))
        request = json.loads(read_file(request_path.parent, request_path.name, provenance['execution_request_binding']))
        if key in storage.locations(root).get('sources', {}):
            source_snapshot = storage.locate(root, 'sources', key, '')
            storage.check_sources(source_snapshot, request)
        if (job["request"] != provenance["execution_request_binding"] or job["request"] != result["request"] or
                job["collection"] != provenance["execution_result_binding"] or job["state"] != result["state"] or
                request["job"] != job["job"]):
            raise ValueError("A numerical experiment changed its execution identity or outcome.")
        task_bindings = retained_task_bindings(request, ledger['input_bindings'])
        expected_inputs = dict(task_bindings)
        if measurement:
            payload = json.loads(read_file(input_path.parent, input_path.name, provenance['measurement_input_binding']))
            if (not measurement_stages(request['stages']) or payload['request'] != job['measurement_request'] or
                    payload['ledger']['input_bindings'] != ledger['input_bindings']):
                raise ValueError('A collected measurement changed its original request or context.')
            expected_inputs['measurement.json'] = provenance['measurement_input_binding']
            for source_key, selected in payload['sources'].items():
                if source_key in experiments:
                    original_experiment = experiments[source_key]
                    document = json.loads(read_file(root, original_experiment['model']['resource'], original_experiment['model']))
                    record = next((r for r in ledger['runs'] if r['plan'] == source_key), None)
                else:
                    matched = re.fullmatch(r'history/s([0-9]{4})/(p[0-9]+)', source_key)
                    if not matched:
                        raise ValueError('Invalid historical measurement source.')
                    history = json.loads(read_file(root, 'inputs/history.json'))['studies'][int(matched[1])-1]
                    original_experiment = json.loads(history['files']['plans/'+matched[2]+'/request.json'])
                    document = json.loads(history['files'][original_experiment['model']['resource']])
                    ref = next(r for r in history['runs'] if r['resource'] == 'runs/'+matched[2]+'/record.json')
                    record = {**json.loads(history['files'][ref['resource']]), **ref}
                if any(selected[name] != value for name, value in
                       (('request', original_experiment), ('document', document), ('record', record))):
                    raise ValueError('A collected measurement changed its original physical state.')
                for field in ('arrays', 'summary', 'prefixes', 'low_energy_archive'):
                    ref = record.get(field)
                    if ref is not None:
                        if selected['files'].get(ref['resource']) != {k: ref[k] for k in ('sha256', 'byte_count')}:
                            raise ValueError('A measurement archive changed its original files.')
                expected_inputs.update({selected['directory']+'/'+name: ref for name, ref in selected['files'].items()})
        else:
            if not {'task/model.json', 'task/policy.json'} <= task_bindings.keys():
                raise ValueError('The solve lost its original physical inputs.')
            experiment_id = experiments[key]
            document = json.loads(read_file(root, experiment_id["model"]["resource"], experiment_id["model"]))
            expected_inputs["experiment.json"] = binding(encoded({"document": document, "request": experiment_id}))
            for name, reference in mps_input_references(experiment_id).items():
                expected_inputs[name] = {k: reference['arrays'][k] for k in ('sha256', 'byte_count')}
        if {name.removeprefix("input/"): ref for name, ref in request["files"].items() if name.startswith("input/")} != expected_inputs:
            raise ValueError("The job's original request differs from this experiment or research input.")
        succeeded = result["state"] == "SUCCEEDED"
        output_root = source
        prefix = 'measurement/' if measurement else 'study/'
        for name, ref in result["outputs"].items():
            if succeeded and not name.startswith(prefix):
                raise ValueError("Unexpected successful numerical output.")
            storage.check_output(output_root, name.removeprefix(prefix) if succeeded else name, ref, reader=read_file)
        retained = set()
        for path in output_root.rglob("*"):
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                raise ValueError("A collected experiment contains linked or special output.")
            name = path.relative_to(output_root).as_posix()
            metadata = {"execution-result.json", "execution-request.json", 'numerical/'+storage.STATE_RETENTION} | ({'measurement-input.json'} if measurement else set())
            if path.is_file() and (not succeeded or name not in metadata):
                retained.add(prefix + name if succeeded else name)
        retained.update(prefix+name if succeeded else name for name in storage.declared_output_omissions(output_root))
        if retained != set(result["outputs"]):
            raise ValueError("A collected experiment lost or added original outputs.")
        if measurement:
            if succeeded:
                outcome = json.loads(read_file(source, 'result.json'))
                ref = provenance['measurement']
                produced = provenance['producer_measurement']
                original = read_file(source/'numerical', produced['resource'], produced)
                value = json.loads(original)
                if (ref not in ledger.get('measurements', []) or read_file(root, ref['resource'], ref) != original or
                        any(outcome[field] != produced[field] for field in ('resource', 'sha256', 'byte_count')) or
                        value['request'] != payload['request'] or value['status'] != outcome['status'] or
                        value['input_bindings'] != ledger['input_bindings']):
                    raise ValueError('Analysis changed an original measured outcome.')
            elif 'measurement' in provenance or 'producer_measurement' in provenance:
                raise ValueError('An operational measurement nonresult acquired scientific output.')
            continue
        record = next((r for r in ledger["runs"] if r["plan"] == key), None)
        if succeeded:
            reopened = reopen_numerical(source, physical, stage="computation", reader=read_file)
            original = json.loads(read_file(source, "worker/ledger.json"))["numerical_study"]
            if (provenance["ledger_binding"] != reopened["ledger_binding"] or
                    provenance["completion_binding"] != reopened["computation"] or
                    original['input_bindings'] != {k.removeprefix('task/'): v for k, v in task_bindings.items()} or
                    original["runs"] != [record] or len(original["plans"]) != 1 or
                    json.loads(reopened["files"][original["plans"][0]["resource"]]) != experiment_id):
                raise ValueError("The analysis changed an original experiment or its attempt accounting.")
            owners[key] = source / "numerical"
        elif (record is None or record.get("arrays") is not None or record["status"] != "unavailable" or
              record["reason"] != "execution_" + result["state"].lower()):
            raise ValueError("An operational nonresult acquired numerical evidence.")
    return owners


def reopen_numerical(run, physical, *, stage="analysis", reader=None):
    """Reopen bound computation, analysis or unfinished research context.

    A collected computation keeps its original producer ledger and all bytes.
    A later numerical analysis retains those attempts and binds any separately
    requested observations. Preparation and export can share their operation's
    checked reader; independent calls always create a fresh reader.
    """
    from autotqft.realization.resource_read import checked_reader
    read_file = reader or checked_reader()
    if stage not in {"analysis", "computation", "research"}:
        raise ValueError("Unknown numerical reopening stage.")
    root = storage.study_root(run)
    ledger_raw = read_file(run, "worker/ledger.json")
    worker = json.loads(ledger_raw)
    ledger = worker["numerical_study"]
    if stage == "analysis" and not ledger["analysis"]:
        raise ValueError("Initial numerical analysis must freeze before comparison.")
    if stage == "computation" and (ledger["analysis"] is not None or not ledger.get("computation")):
        raise ValueError("A separately frozen computation is required.")
    if stage == "research" and (ledger["analysis"] is not None or ledger.get("computation")):
        raise ValueError("Only unfinished research resumes; completed evidence remains frozen history.")
    files, raw_arrays = {}, []
    source = None
    job_roots = {}
    data_root = root
    source_ref = ledger.get("source_computation")
    if source_ref is not None:
        if stage != "analysis" or source_ref["resource"] != "source-computation.json":
            raise ValueError("Only an analysis may refer to a collected computation.")
        raw = read_file(root, source_ref["resource"], source_ref)
        files[source_ref["resource"]] = raw
        provenance = json.loads(raw)
        source_run = root / "computation"
        source = reopen_numerical(source_run, physical, stage="computation", reader=read_file)
        files["computation.json"] = source["files"]["computation.json"]
        result = read_file(source_run, "execution-result.json", provenance["execution_result_binding"])
        result = json.loads(result)
        if (set(provenance) - {"execution_request_binding"} !=
                {"ledger_binding", "completion_binding", "execution_result_binding"} or
                provenance["ledger_binding"] != source["ledger_binding"] or
                provenance["completion_binding"] != source["computation"] or
                result["state"] != "SUCCEEDED"):
            raise ValueError("The analysis lost its collected computation provenance.")
        execution = ledger.get("execution")
        if (not isinstance(execution, dict) or set(execution) != {"job", "request", "state", "collection"} or
                not isinstance(execution["job"], str) or not re.fullmatch(r"nexec-[0-9a-f]{32}", execution["job"]) or
                execution["request"] != result["request"] or execution["state"] != result["state"] or
                execution["collection"] != provenance["execution_result_binding"]):
            raise ValueError("The analysis execution record differs from its collected result.")
        operational_files = {"execution-result.json", "numerical/"+storage.STATE_RETENTION}
        # Older collections did not retain the request. Check their existing
        # bindings without inventing a separately verified historical job ID.
        if "execution_request_binding" in provenance:
            if provenance["execution_request_binding"] != result["request"]:
                raise ValueError("The collected request differs from its original result binding.")
            request = json.loads(read_file(source_run, "execution-request.json", result["request"]))
            if request["job"] != execution["job"]:
                raise ValueError("The analysis refers to a different numerical job.")
            operational_files.add("execution-request.json")
        # Check the complete collected study, including producer-only records.
        for name, ref in result["outputs"].items():
            if not name.startswith("study/"):
                raise ValueError("Unexpected output in the fixed numerical study job.")
            storage.check_output(source_run, name.removeprefix("study/"), ref, reader=read_file)
        retained_names = set()
        for path in source_run.rglob("*"):
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                raise ValueError("Linked or special collected outputs are forbidden.")
            name = path.relative_to(source_run).as_posix()
            if path.is_file() and name not in operational_files:
                retained_names.add("study/" + name)
        retained_names.update("study/"+name for name in storage.declared_output_omissions(source_run))
        if retained_names != set(result["outputs"]):
            raise ValueError("The copied computation differs from its complete collected inventory.")
        original = json.loads(read_file(source_run, "worker/ledger.json"))["numerical_study"]
        if any(ledger[key] != original[key] for key in ("input_bindings", "plans", "runs")):
            raise ValueError("The analysis changed the original computation or its attempt accounting.")
        data_root = source_run / "numerical"

    def read(ref):
        name = ref["resource"]
        if name.startswith('history/'):
            if name.endswith(('.npz', '.h5')):
                _, study, relative = name.split('/', 2)
                owner = storage.frame_root(root, 'history/'+study+'/'+relative.split('/')[1])
                storage.check_array(owner, {**ref, "resource": relative}, reader=read_file)
                return None
            raw = files.get(name)
            if raw is None or binding(raw) != {k: ref[k] for k in ('sha256', 'byte_count')}:
                raise ValueError('Historical numerical evidence changed its bound source.')
            return json.loads(raw)
        owner = root if name in {"analysis.json", "first-round.json"} or name.startswith(("measurements/", "size-analyses/", "sector-analyses/", "jobs/")) else data_root
        if name.startswith("runs/"):
            owner = job_roots.get(name.split("/")[1], owner)
        if name.endswith((".npz", ".h5")):
            storage.check_array(owner, ref, reader=read_file)
            raw_arrays.append(deepcopy(ref))
            return None
        raw = read_file(owner, name, ref)
        files[name] = raw
        return json.loads(raw)

    for name, ref in ledger["input_bindings"].items():
        read({"resource": "inputs/" + name, **ref})
    base = json.loads(files["inputs/model.json"])
    if 'inputs/research.json' in files:
        from autotqft.realization.research_question import validate_research
        validate_research(json.loads(files['inputs/research.json']))
    first_round = "first_round" in json.loads(files["inputs/policy.json"])
    if first_round and "inputs/first-round.json" not in files:
        raise ValueError("First-round rules and schedule are missing from the input bindings.")
    if base != physical:
        raise ValueError("Numerical input belongs to a different physical proposal.")
    history = None
    if "inputs/history.json" in files:
        from autotqft.realization.numerical_program import validate_history
        history = json.loads(files["inputs/history.json"])
        validate_history(history, physical)
        for ordinal, study in enumerate(history["studies"], 1):
            for name, text in study["files"].items():
                files["history/s%04d/" % ordinal + name] = text.encode()
    # Preserve the original optional presentation for readers of the analysis.
    # It is not an additional physical definition or numerical measurement.
    readable = data_root / "inputs/model.md"
    if readable.exists() or readable.is_symlink():
        files["inputs/model.md"] = read_file(data_root, "inputs/model.md")
    analysis = None if stage == "research" else read(ledger["analysis"] if stage == "analysis" else ledger["computation"])
    if stage == "analysis" and first_round and not analysis.get("first_round"):
        raise ValueError("The frozen first-round report is required by this study's policy.")
    if stage == "analysis" and analysis.get("first_round") is not None:
        read(analysis["first_round"])
    if analysis is not None and (analysis["role"] != ("numerical_initial_analysis" if stage == "analysis" else "numerical_computation") or
                                analysis["input_bindings"] != ledger["input_bindings"]):
        raise ValueError("Numerical analysis input bindings differ.")
    experiments = {}
    experiment_models = {}
    for ref in ledger["plans"]:
        request = read(ref)
        key = request["plan"]
        if key in experiments or not re.fullmatch(r"p[0-9]+", key):
            raise ValueError("Duplicate or invalid numerical experiment.")
        model = read(request["model"])
        expected = deepcopy(base)
        instance = request["instance"]
        if (set(instance) != set(base["instance"]) or
                set(instance.get("parameters", {})) != set(base["instance"].get("parameters", {}))):
            raise ValueError("A numerical experiment changed the physical parameter declaration.")
        from autotqft.realization.numerical_program import normalize_instance
        policy = json.loads(files["inputs/policy.json"])
        normalized, refused = normalize_instance(expected, instance, policy["max_cells"])
        if (normalized != model or (refused and
                (request["availability"] != "cell_budget_exceeded_before_expansion" or request["dimension"] is not None))):
            raise ValueError("A numerical experiment changed microscopic definitions.")
        if request["policy_binding"] != ledger["input_bindings"]["policy.json"]:
            raise ValueError("A numerical experiment changed its policy binding.")
        experiments[key] = request
        experiment_models[key] = model
    if ledger.get("jobs"):
        if source is not None or stage == "computation" or (analysis is not None and analysis.get("jobs") != ledger["jobs"]):
            raise ValueError("Submitted experiment accounting differs from the frozen analysis.")
        collected = {key: job for key, job in ledger["jobs"].items() if job.get("collection")}
        if stage == "research":
            for key, job in ledger["jobs"].items():
                measurement = 'measurement_request' in job
                valid_key = bool(re.fullmatch(r'nexec-[0-9a-f]{32}', key)) if measurement else key in experiments
                if not valid_key or (key not in collected and
                    (job.get("source") or any(r["plan"] == key for r in ledger["runs"]))):
                    raise ValueError("An unfinished job acquired uncollected scientific results.")
        else:
            collected = ledger["jobs"]
        job_roots.update(_reopen_experiment_jobs(root, {**ledger, "jobs": collected}, experiments, physical, files, read_file))
    refs, attempts = [], []
    for entry in ledger["runs"]:
        ref = {k: entry[k] for k in ("resource", "sha256", "byte_count")}
        record = read(ref)
        if record != {k: v for k, v in entry.items() if k not in ref}:
            raise ValueError("Numerical run record differs from its ledger.")
        key = record["plan"]
        if key not in experiments or key in attempts or record["model"] != experiments[key]["model"]:
            raise ValueError("Numerical run is not bound to one frozen experiment.")
        attempts.append(key)
        refs.append(ref)
        if record["status"] not in {"computed", "unavailable", "physical_check_failed", "quality_failed", "implementation_failure"}:
            raise ValueError("Unknown numerical outcome.")
        from autotqft.realization.numerical_program import read_result
        read_result(record, read, experiment_models[key], experiments[key])
        required = ("arrays", "summary") if experiments[key]["method"] == "finite_mps" else ("arrays", "summary", "prefixes")
        if record["status"] == "computed" and not all(record.get(k) for k in required):
            raise ValueError("Computed numerical output is incomplete.")
        if first_round and record["status"] == "computed" and not record.get("first_round"):
            raise ValueError("Computed first-round observations or their failure record are missing.")
    if ((stage == "analysis" and not refs and not history and
            not any(ledger.get(k) for k in ('measurements', 'size_analyses', 'sector_analyses'))) or
            (analysis is not None and analysis["runs"] != refs)):
        raise ValueError("Frozen analysis must bind every attempted run, in order.")
    from autotqft.realization.numerical_program import read_derived
    read_derived(analysis, ledger, read, ledger["input_bindings"], history=history)
    pause = ledger.get("research_pause")
    if pause is not None:
        if (stage != "research" or not isinstance(pause, dict) or
                set(pause) != {"reason", "evidence"} or not isinstance(pause["reason"], str) or
                not pause["reason"].strip() or not isinstance(pause["evidence"], list)):
            raise ValueError("A research pause is unfinished research, not a frozen analysis.")
        for ref in pause["evidence"]:
            name = ref["resource"]
            raw = files.get(name)
            if raw is None:
                raw = read_file(root, name, ref)
            elif binding(raw) != {k: ref[k] for k in ("sha256", "byte_count")}:
                raise ValueError("Research pause evidence differs from its original binding.")
            files[name] = raw
    # The ledger is the accepted view. Later invocations share these original
    # files, and an interrupted write can leave an unaccepted output. Neither
    # changes this checkpoint or makes an otherwise complete record unreadable.
    if stage != 'research':
        for field, directory in (('measurements', 'measurements'), ('size_analyses', 'size-analyses'),
                                 ('sector_analyses', 'sector-analyses')):
            path = root/directory
            present = {directory+'/'+p.name for p in path.iterdir()} if path.exists() else set()
            if present != {ref['resource'] for ref in ledger.get(field, [])}:
                raise ValueError('A frozen numerical observation is missing from its accounting.')
        path = data_root/'runs'
        present = ({p.name for p in path.iterdir() if p.is_dir()} if path.exists() else set()) | set(job_roots)
        if present != set(attempts):
            raise ValueError('A numerical attempt directory is missing from the frozen accounting.')
    local_arrays = {entry["arrays"]["resource"]: entry["arrays"] for entry in ledger["runs"] if entry.get("arrays")}
    for name, ref in storage.omitted_arrays(data_root).items():
        if name not in local_arrays or ref != {k: local_arrays[name][k] for k in ("sha256", "byte_count")}:
            raise ValueError("State retention refers to an unrecorded array.")
    return {"files": files, "raw_arrays": raw_arrays, "ledger_binding": binding(ledger_raw),
            "input_bindings": ledger["input_bindings"], "plans": ledger["plans"], "analysis": ledger["analysis"],
            "runs": refs, "attempts": [{"plan": r["plan"], "status": r["status"]} for r in ledger["runs"]],
            "request_errors": (source["request_errors"] if source else []) +
                deepcopy(ledger.get("prior_request_errors", [])) +
                [{k: e.get(k) for k in ("method", "class", "reason")} for e in worker["errors"]],
            **({"research_pause": deepcopy(pause)} if pause is not None else {}),
            **({"computation": ledger["computation"]} if stage == "computation" else {}),
            **{key: deepcopy(ledger[key]) for key in ("measurements", "size_analyses", "sector_analyses", "jobs") if key in ledger},
            **({"source_computation": source_ref} if source_ref else {})}


def export_numerical(run, output, physical, *, stage='analysis', retain_states=None):
    """Export complete scientific records and an explicit selection of state payloads.

    None retains every available state; [] creates a results-only archive.
    Other selections use the existing experiment IDs, including historical IDs.
    Original owners are never modified. Collected results become independent;
    unfinished jobs retain their original execution locations. Reopen the export
    before retiring owners, after their consumers and active jobs have finished.
    """
    from autotqft.realization.resource_read import copy_file, checked_reader
    read_file = checked_reader()
    root, output = storage.study_root(run), Path(output).absolute()
    ledger_path = Path(run)/'worker/ledger.json'
    ledger = json.loads(read_file(ledger_path.parent, ledger_path.name))['numerical_study']
    original_locations = storage.locations(root)
    pending_owners = {}
    for key, job in ledger.get('jobs', {}).items():
        if not job.get('collection'):
            location = original_locations.get('jobs', {}).get(key)
            if not isinstance(location, str) or not location:
                raise ValueError('An unfinished job lost its location; reconnect its original C execution before exporting.')
            path = Path(location)
            # A pending job may be temporarily unavailable. Retain its known
            # location without copying its mutable execution or requiring output.
            pending_owners[key] = str((path if path.is_absolute() else root/path).absolute())
    storage.require_external_output(output, storage.study_owners(run))
    if output.exists() or output.is_symlink():
        raise ValueError('Export to a fresh directory outside all original numerical owners.')
    study = reopen_numerical(run, physical, stage=stage, reader=read_file)
    if retain_states is not None and any(not job.get('collection') for job in ledger.get('jobs', {}).values()):
        raise ValueError('Collect pending jobs before selecting states for retirement.')
    # Each public state has one source owner and one location in the export.
    arrays = {}
    for ref in study['raw_arrays']:
        key = ref['resource'].split('/')[1]
        if study.get('source_computation'):
            owner, target = root/'computation/numerical', Path('numerical/computation/numerical')
        elif ledger.get('jobs', {}).get(key, {}).get('collection'):
            owner = storage.collection(root, key)[0]/'numerical'
            target = Path('numerical/executions')/key/'numerical'
        else:
            owner, target = root, Path('numerical')
        arrays[key] = (owner, target, ref)
    history = json.loads(study['files']['inputs/history.json']) if 'inputs/history.json' in study['files'] else None
    history_sources = storage.frame_sources(root, history) if history else {}
    if history:
        for key, refs in storage.frame_references(history).items():
            if key in history_sources:
                if len(refs) != 1:
                    raise ValueError('Expected one state archive per historical experiment.')
                arrays[key] = (history_sources[key], Path('numerical/history')/key.split('/')[1], refs[0])
    available = {key for key, (owner, _, ref) in arrays.items() if storage.check_array(owner, ref, reader=read_file)}
    if retain_states is None:
        selected = available
    else:
        if (not isinstance(retain_states, (list, tuple, set)) or
                any(not isinstance(key, str) for key in retain_states) or
                len(set(retain_states)) != len(retain_states)):
            raise ValueError('Select unique experiment IDs for state retention.')
        selected = set(retain_states)
        if not selected <= available:
            raise ValueError('Requested retained states are unavailable: '+', '.join(sorted(selected-available)))
    omitted = {target/ref['resource']: ref for key, (_, target, ref) in arrays.items() if key not in selected}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.numerical-export-', dir=output.parent) as temporary:
        destination = Path(temporary)/'study'
        target = destination/'numerical'
        target.mkdir(parents=True)

        def retain(source, path):
            path = Path(path)
            relative = path.relative_to(destination)
            # Do not copy large arrays merely to delete them afterward.
            if relative in omitted or path.name == storage.STATE_RETENTION:
                return str(path)
            path.parent.mkdir(parents=True, exist_ok=True)
            copy_file(source, path)
            return str(path)

        retain(ledger_path, destination/'worker/ledger.json')
        for name in study['files']:
            if not name.startswith('history/') and (root/name).is_file():
                retain(root/name, target/name)
        for ref in study['raw_arrays']:
            if (root/ref['resource']).is_file():
                retain(root/ref['resource'], target/ref['resource'])
        if study.get('source_computation'):
            shutil.copytree(root/'computation', target/'computation', copy_function=retain)
        source_owners = {}
        for key, job in ledger.get('jobs', {}).items():
            if not job.get('collection'):
                continue
            measurement, succeeded = 'measurement_request' in job, job['state'] == 'SUCCEEDED'
            source, request, result, inputs = storage.collection(root, key, measurement=measurement, succeeded=succeeded)
            owner = target/'executions'/key
            shutil.copytree(source, owner if succeeded else owner/'work', copy_function=retain)
            for original, name in ((request, 'execution-request.json'), (result, 'execution-result.json')):
                if not (owner/name).exists():
                    retain(original, owner/name)
            if measurement and not (owner/'measurement-input.json').exists():
                retain(inputs, owner/'measurement-input.json')
            # Source is small and scientifically useful. An independent result
            # should retain actual code, not just hashes pointing into a retired pool.
            source_snapshot = None
            original_job = original_locations.get('jobs', {}).get(key)
            if original_job is not None:
                source_snapshot = storage.locate(root, 'jobs', key, '')/'source'
            elif key in original_locations.get('sources', {}):
                source_snapshot = storage.locate(root, 'sources', key, '')
            if source_snapshot is not None:
                frozen_request = json.loads(request.read_bytes())
                storage.check_sources(source_snapshot, frozen_request)
                shutil.copytree(source_snapshot, target/'sources'/key, copy_function=copy_file)
                storage.check_sources(target/'sources'/key, frozen_request)
                source_owners[key] = 'sources/'+key
        if history:
            storage.retain_frames(target, history, history_sources, retain_states=selected, reader=read_file)
        if source_owners or pending_owners:
            storage.write_json(target/'storage.json', {**storage.locations(target),
                **({'sources': source_owners} if source_owners else {}),
                **({'jobs': pending_owners} if pending_owners else {})})
        declarations = {}
        for key, (_, owner, ref) in arrays.items():
            if key not in selected and not key.startswith('history/'):
                declarations.setdefault(owner, {})[ref['resource']] = {k: ref[k] for k in ('sha256', 'byte_count')}
        for owner, refs in declarations.items():
            storage.write_json(destination/owner/storage.STATE_RETENTION, {'omitted_arrays': refs})
        checked = reopen_numerical(destination, physical, stage=stage, reader=read_file)
        if checked != study:
            raise ValueError('The exported study changed its accepted scientific results.')
        if output.exists() or output.is_symlink():
            raise FileExistsError(output)
        destination.rename(output)
    return {'ledger_binding': study['ledger_binding'], 'output': str(output),
            'retained_states': sorted(selected), 'omitted_states': sorted(set(arrays)-selected),
            'omitted_state_bytes': sum(ref['byte_count'] for key, (_, _, ref) in arrays.items() if key not in selected)}


COMPARISON_BRIEF = """# Compare a frozen finite numerical study with its proposed target

Read the complete category and its separately supplied physical interpretation,
the physical definition, original frozen numerical analysis, all attempted-run
outcomes, and relevant original numerical results. Preserve each method's
complete or partial coverage and unresolved windows; empirical stability does
not establish omitted lowest indices or multiplicities. The handoff index maps original
resource references to this catalogue; references never grant filesystem access.

Assess precisely scoped predictions with their assumptions and discrimination
limits. Preserve alternative manifolds and explanations, quality failures and
missing measurements. Judge direction for the stated physical hypothesis, not
by voting over compatible/tension rows. Quality and applicability failures can
weaken or remove support without supplying contrary physical evidence; retain
them in evidence strength, robustness, adequacy and limitations. A physical
tension needs an applicable prediction and discrepancy accounting for numerical
uncertainty and finite-size effects. Compatible data need not distinguish
categories. Examine
the proposed multiplicity using internal splitting and the exterior gap,
including when the window-allocation heuristic did not select it. That
heuristic is not a multiplicity test. Ordered-spectrum coverage supports energy
estimates; accurate eigenstates are a separate requirement for state observables.
Preserve every size and competing prefix, and separate ED-scale screening from
an asymptotic claim. A larger study may be useful when small sizes cannot decide.
Record conditions for claims of alternative TQFTs. Do not invent measurements or an acceptance
score. Your comparison neither edits numerical data nor admits a phase to a DB.
Freeze a candidate summary naming the hypothesis and its physical/finite-size
scope, the existing direction/discrimination/robustness/data-adequacy assessment
axes, evidence strength with its basis, reasoning and limitations. Account for
all comparisons, including tensions and nonresults.
Do not turn compatible observations or counts of passed checks into identification
or a confidence probability. A later round may revise this interpretation while
the original assessment stays frozen.
This role has no execution or raw-state estimator; arrays remain bound in the
upstream numerical archive for a separately qualified reanalysis capability.
"""


def _legacy_numerical_model(candidate):
    """An H-only Study cannot certify a newly declared restricted problem.

    This boundary applies only to the retained Study consumers below. Ordinary
    numerical files carry conditions directly and require no Study migration.
    """
    declared = candidate['proposal'].get('physical_conditions')
    if declared is not None and declared != {'charges': []}:
        raise ValueError('This legacy Study path cannot represent physical charge restrictions; '
                         'use the ordinary-file numerical handoff with H and physical conditions.')
    return candidate['physical']


def prepare_comparison_task(output, *, proposal_run, revision, category_root, numerical_run,
                            reviews=(), candidate_reference=None):
    """Join one original proposal to one complete frozen numerical study."""
    proposal = reopen_proposal(proposal_run, revision, category_root, reference=candidate_reference)
    physical = _legacy_numerical_model(proposal)
    storage.require_external_output(output, storage.study_owners(numerical_run) |
                                    {Path(proposal_run), Path(category_root)})
    numerical = reopen_numerical(numerical_run, physical)
    files = inherited_context(proposal['context'])
    files['brief.md'] = ('brief', COMPARISON_BRIEF.encode())
    for name in proposal['files']:
        raw = proposal['files'].selected(name) if isinstance(proposal['files'], materials.Files) else proposal['files'][name]
        files["proposal-" + name] = ("reference", raw)
    from autotqft.realization.numerical_program import research_context
    history = json.loads(numerical['files'].get('inputs/history.json', b'null'))
    context = research_context(numerical['input_bindings'], history,
        research=json.loads(numerical['files'].get('inputs/research.json', b'null')))
    has_research = context['current'] is not None or bool(context['history'])
    mapping = {}
    for key, raw in numerical["files"].items():
        name = ("numerical-" if has_research else "blind-") + key.replace("/", "-")
        files[name] = ("numerical_evidence" if has_research else "blind_feedback", raw)
        mapping[key] = {"name": name, **binding(raw)}
    index = {"proposal": proposal["origin"], "model_binding": proposal["record"]["model_binding"],
             "category_binding": binding(proposal["context"]["category.json"][1]),
             "numerical": {k: v for k, v in numerical.items() if k != "files"},
             "numerical_resources": mapping, "research_context": context,
             "physical_correspondence": "checked_original_model_and_each_plan",
             "scope": "Artifact/model joins only; upstream numerical quality and access isolation require their own qualification."}
    if proposal.get("uncomputed_category_diagnostics"):
        index["uncomputed_category_diagnostics"] = proposal["uncomputed_category_diagnostics"]
    files["handoff.json"] = ("reference", json_text(index).encode())
    for i, path in enumerate(reviews):
        files["review-%04d.json" % (i + 1)] = ("reference", materials.select(Path(path).parent, Path(path).name))
    for name, item in proposal['context'].items():
        if item[0] == 'research_policy' and (files[name][0], materials.data(files[name][1])) != item:
            raise ValueError("A comparison resource would overwrite the research policy.")
    return freeze_task(output, role="target_comparison", files=files)


CHECK_FEEDBACK_BRIEF = """# Consider the independent candidate checks

Read the selected source/model and every required original check. Distinguish
source conformance, physical constraints, optional mechanism claims and checks
not performed. check-evidence.json maps original checker programs, results and
failures; retaining them does not independently qualify the checker.
Use decide to select further research, an explicit construction check, a study
of an explicitly selected candidate, or a scoped stop. Cite all required
feedback shown by describe. A changed model or source requires fresh candidate
checks; old feedback remains a reason for the change, not evidence for it.
An unchanged candidate needs no new submission. For an unchanged source,
propose can use the predecessor's source_resource without reauthoring it.
The decision records research intent, not numerical or phase evidence.
"""


def prepare_check_feedback_task(output, *, proposal_run, revision, category_root, checks, resources=(),
                                candidate_reference=None):
    """Freeze supplied independent checks with their exact retained proposal."""
    for source in (proposal_run, category_root):
        if Path(output).resolve().is_relative_to(Path(source).resolve()):
            raise ValueError("Prepare a fresh task outside the source evidence.")
    if not checks:
        raise ValueError("At least one independently produced check is required.")
    candidate = reopen_proposal(proposal_run, revision, category_root, reference=candidate_reference)
    files = candidate_inputs(candidate=candidate, checks=checks, resources=resources)
    return freeze_task(output, role="lattice_proposer", files=files)


def candidate_inputs(*, candidate, checks=(), resources=()):
    """Keep one candidate available in a fresh research context, with selected evidence.

    Empty checks request no conformance claim. The same bound candidate can be
    researched before checking or studying it, without a new model submission.
    """
    proposal = candidate
    # Old inputs remain research context, not new checks of this revision.
    files = inherited_context(proposal['context'])

    def add(name, kind, raw):
        if name in files and (files[name][0], materials.data(files[name][1])) != (kind, materials.data(raw)):
            raise ValueError("A check-feedback resource collides with an existing input.")
        files[name] = (kind, raw)

    add("brief.md", "brief", CHECK_FEEDBACK_BRIEF.encode() if checks else proposal['context']['brief.md'][1])
    repo = Path(__file__).resolve().parents[3]
    for name, path in REFERENCES.items():
        if name not in files:
            add(name, "reference", (repo / path).read_bytes())
    for name in proposal['files']:
        raw = proposal['files'].selected(name) if isinstance(proposal['files'], materials.Files) else proposal['files'][name]
        add("proposal-" + name, "reference", raw)
    names, evidence = [], {}
    for ordinal, path in enumerate(checks, 1):
        path = Path(path)
        original = materials.select(path.parent, path.name)
        report = read_proposal_check(original.raw, proposal["record"])
        name = "check-%04d.json" % ordinal
        names.append(name)
        add(name, "proposal_check", original)
        if 'evidence' in report or 'request' in report:
            # Generated reports bind their question and selected evidence.
            # Follow that product namespace, never the producing invocation.
            from autotqft.lattice.checks import read_check
            def read(ref):
                value = materials.select(original.path.parent, ref['resource'], ref)
                target = reference_name(ref['resource'], value, prefix='check-evidence')
                add(target, 'reference', value)
                evidence[name + '/' + ref['resource']] = {**ref, 'resource': 'inputs/' + target}
                return value.raw
            read_check(original.raw, subject=report['subject'], read=read)
    if evidence:
        add('check-evidence.json', 'reference', json_text({
            'resources': evidence,
            'scope': 'Original selected check evidence, keyed by report name and original resource. '
                     'Read as research material; no checker qualification or tool adoption.'}).encode())
    parent = {"origin": proposal["origin"],
              "category_binding": binding(proposal["context"]["category.json"][1]),
              "files": {name: {"name": "proposal-" + name, **binding(raw)}
                        for name, raw in proposal["files"].items()},
              "required_feedback": names}
    add("predecessor.json", "predecessor", json_text(parent).encode())
    for name, raw in resources:
        add(name, "reference", raw)
    return files


FEEDBACK_BRIEF = """# Consider the numerical evidence and independent comparison

Read the original numerical analysis, outcomes and separate target comparison.
Cite both in decide; retain their conclusions, uncertainties and alternatives.
Choose research, an explicit check, study of an explicitly selected candidate,
or stop with pause, abandon_candidate or complete_episode. Explain the next
consequential inquiry or the reason to stop. An unchanged candidate needs no
new submission; changed source/model bytes require fresh independent checks.

For a study, optional decide.numerical_research states a physical question and
selected general references with target_answers=not_supplied. Numerical research
owns parameter points, sizes, methods and precision. The question retains its
target-aware selection provenance; target answers and this transcript are not
passed to independent numerical research. A completed study's allocation does
not decide whether a new study is useful or authorized.

Preserve supported scientific conclusions at their recorded scope. Unresolved
thermodynamic proof or database admission alone does not require another round.
A different supported phase remains useful. Completing an episode can preserve
a candidate with limitations; the lattice research choice does not replace the
independent evidence assessment or grant phase/admission authority.
"""


def prepare_feedback_task(output, *, comparison_run):
    """Freeze the same observations and a separate assessment for the proposer."""
    if Path(output).resolve().is_relative_to(Path(comparison_run).resolve()):
        raise ValueError("Prepare a fresh feedback task outside the comparison run.")
    return freeze_task(output, role="lattice_proposer", files=feedback_inputs(comparison_run))


def prepare_scientific_feedback(output, *, candidate, model, question, assessment, observations,
                                comparison, comparisons=(), physical_conditions=None, checks=()):
    """Return selected scientific files and two independent reports to lattice research.

    ``candidate`` is the checked value from selected_proposal; no producing
    lattice invocation is required. Its original physical and target bytes
    remain the evidence, not a reconstructed task or ledger.

    ``model`` is the original numerical input, not a fitted or last-computed
    parameter point. Each observation retains its own model/geometry, source
    coordinates and quality. ``observations`` and ``comparisons`` are mappings
    from original citation names to files. Reports may be prose or JSON; no
    study, plan, Worker or execution archive is required from numerics.

    This host preparation binds selected bytes and their initiating candidate.
    It does not verify report reasoning, discover omitted citations, choose a
    phase or claim that other measured points equal the initiating Hamiltonian.
    Target comparisons must already have been made separately from numerics.
    Explicitly selected checks and their original evidence remain available to
    the proposer; they are neither numerical inputs nor new response obligations.
    """
    # Conditions are bound to the initiating problem, not inferred from a report
    # or the charge of a chosen state. Preserve absence for historical inputs.
    declared = candidate['proposal'].get('physical_conditions')
    if (declared is None) != (physical_conditions is None):
        raise ValueError('Select the original physical conditions with the candidate, or preserve unspecified scope.')
    expected_conditions = (prepare_numerical_study(candidate['model'], declared)['physical_conditions']
                           if declared is not None else None)
    selected = [('model', model), ('question', question), ('assessment', assessment),
                ('comparison', comparison)]
    if physical_conditions is not None:
        selected.append(('physical_conditions', physical_conditions))
    groups = [('observations', dict(observations)), ('comparisons', dict(comparisons))]
    owners = {Path(path).parent for _kind, path in selected}
    owners.update(Path(path).parent for _group, paths in groups for path in paths.values())
    storage.require_external_output(output, owners)
    files = candidate_inputs(candidate=candidate, checks=checks)
    expected = candidate['physical']
    index = {}

    def retain(path, kind, prefix):
        path = Path(path)
        if path.suffix.lower() in {'.npz', '.h5', '.hdf5'}:
            raise ValueError('Feedback takes scientific records, not state amplitudes.')
        raw = materials.select(path.parent, path.name)
        # Comparisons use small scientific records, not copied state archives.
        raw.raw.decode('utf-8')
        name = reference_name(path.name, raw, prefix=prefix)
        if name in files and (files[name][0], materials.data(files[name][1])) != (kind, materials.data(raw)):
            raise ValueError('Selected feedback files have conflicting meanings.')
        files[name] = (kind, raw)
        return {'resource': 'inputs/' + name, **binding(raw)}

    for role, path in selected:
        kind = 'target_aware_analysis' if role == 'comparison' else 'numerical_evidence'
        ref = retain(path, kind, 'numerical-' + role)
        index[role] = ref
    actual = json.loads(materials.data(files[index['model']['resource'].removeprefix('inputs/')][1]))
    if actual != expected:
        raise ValueError('The original numerical input does not match the selected candidate.')
    if physical_conditions is not None:
        actual_conditions = json.loads(materials.data(files[
            index['physical_conditions']['resource'].removeprefix('inputs/')][1]))
        if actual_conditions != expected_conditions:
            raise ValueError('The original physical conditions do not match the selected candidate.')
    for group, paths in groups:
        index[group] = {name: retain(path, 'reference', group) for name, path in paths.items()}
    index['scope'] = ('Original numerical input, question, empirical assessment and selected observations; '
                      'separate target-aware comparison. Citation names map to unchanged bytes. '
                      'No phase verdict, report qualification or completeness claim is assigned by transport.')
    files['numerical-feedback.json'] = ('reference', json_text(index).encode())
    files['brief.md'] = ('brief', (FEEDBACK_BRIEF + '\nUse numerical-feedback.json to resolve original '
        'citation names. Read each actual parameter point, physical conditions, geometry and source quality; do not '
        'treat them as repeated measurements of an unchanged model. A reported alternative phase '
        'and an operational nonresult retain their original meanings. A fixed-charge separation '
        'is not an unrestricted gap or a charge-addition/removal gap.\n').encode())
    kind, raw = files['predecessor.json']
    parent = json.loads(raw)
    parent['required_feedback'] = [index[key]['resource'].removeprefix('inputs/')
                                   for key in ('assessment', 'comparison')]
    files['predecessor.json'] = (kind, json_text(parent).encode())
    return freeze_task(output, role='lattice_proposer', files=files)


def feedback_inputs(comparison_run):
    """Compose original observations and target-aware assessment without writes."""
    reopened = reopen_comparison(comparison_run)
    manifest, inputs, assessment = reopened["manifest"], reopened["inputs"], reopened["assessment_raw"]
    files = {e["name"]: (e["kind"], inputs.selected(e["name"])) for e in manifest["files"]}
    # A previous construction guide is historical context at this new feedback
    # boundary. Preserve its exact bytes without presenting old obligations as
    # current requests for the newly studied candidate.
    for name in ("construction-feedback.json", "research-feedback.json"):
        if name in files:
            _, raw = files.pop(name)
            files["history-" + binding(raw)["sha256"] + ".json"] = ("reference", raw)
    files["brief.md"] = ("brief", FEEDBACK_BRIEF.encode())
    files["comparison.json"] = ("target_aware_analysis", materials.select(
        Path(comparison_run) / 'comparison', 'assessment.json', binding(assessment)))
    quantity_map = {}
    for key, raw in reopened["quantity_files"].items():
        name = "comparison-quantity-" + binding(raw)["sha256"] + ".json"
        if name in files and (files[name][0], materials.data(files[name][1])) != ("reference", raw):
            raise ValueError("Comparison evidence conflicts with an existing feedback input.")
        files[name] = ("reference", materials.select(Path(comparison_run) / 'comparison', key, binding(raw)))
        quantity_map[key] = {"resource": "inputs/" + name, **binding(raw)}
    if quantity_map:
        name = "comparison-quantities-" + binding(assessment)["sha256"] + ".json"
        files[name] = ("reference", json_text({"resources": quantity_map,
            "scope": "Target-aware derived comparisons, not new numerical observations or independent evidence."}).encode())
    repo = Path(__file__).resolve().parents[3]
    for name, path in REFERENCES.items():
        if name not in files:
            files[name] = ("reference", (repo / path).read_bytes())
    index = json.loads(inputs["handoff.json"])
    proposal_files = ['model.json', 'source.md', 'record.json', 'proposal.json']
    if 'physical_conditions_binding' in json.loads(inputs['proposal-record.json']):
        proposal_files.append('physical_conditions.json')
    parent = {"origin": index["proposal"], "category_binding": index["category_binding"],
              "files": {name: {"name": "proposal-" + name, **binding(inputs["proposal-" + name])}
                        for name in proposal_files},
              "required_feedback": [index["numerical_resources"][index["numerical"]["analysis"]["resource"]]["name"], "comparison.json"]}
    files["predecessor.json"] = ("predecessor", json_text(parent).encode())
    for e in manifest["files"]:
        if e["kind"] == "research_policy" and (files[e["name"]][0], materials.data(files[e["name"]][1])) != (e["kind"], inputs[e["name"]]):
            raise ValueError("A feedback resource would overwrite the research policy.")
    return files


def reopen_comparison(run):
    """Reopen a frozen assessment, its original analysis and every citation."""
    read_file = materials.read
    root = Path(run) / "comparison"
    manifest, inputs, raw_manifest = read_task(root / "inputs", role="target_comparison")
    ledger_raw = read_file(run, "worker/ledger.json")
    ledger = json.loads(ledger_raw)["target_comparison"]
    if ledger["input_binding"] != binding(raw_manifest) or not ledger["assessment"]:
        raise ValueError("A frozen comparison with its original input is required.")
    raw = read_file(root, ledger["assessment"]["resource"], ledger["assessment"])
    assessment, index = json.loads(raw), json.loads(inputs["handoff.json"])
    from autotqft.realization.comparison_program import CITATION_KINDS, SUMMARY
    if "summary" in assessment and not jsonschema.Draft202012Validator(SUMMARY).is_valid(assessment["summary"]):
        raise ValueError("Invalid candidate evidence summary.")
    if (assessment["role"] != "target_aware_comparison" or
            assessment["input_binding"] != binding(raw_manifest) or
            assessment["proposal"] != index["proposal"] or
            assessment["original_analysis"] != index["numerical"]["analysis"] or
            assessment["all_numerical_runs"] != index["numerical"]["runs"] or
            index["category_binding"] != binding(inputs["category.json"]) or
            index["model_binding"] != binding(inputs["proposal-model.json"])):
        raise ValueError("The comparison changed its original subject or frozen study.")
    kinds = {"inputs/" + entry["name"]: entry["kind"] for entry in manifest["files"]}
    resources = {"inputs/" + key: value for key, value in inputs.items()}
    array_refs = list(index['numerical']['raw_arrays'])
    history_ref = index['numerical_resources'].get('inputs/history.json')
    if history_ref:
        from autotqft.realization.numerical_program import experiment_reference
        history = json.loads(inputs[history_ref['name']])
        array_refs.extend(experiment_reference('history/s%04d/' % ordinal, ref)
                          for ordinal, study in enumerate(history['studies'], 1) for ref in study['raw_arrays'])
    quantity_files = {}
    quantities = ledger.get("quantity_comparisons", [])
    if assessment.get("quantity_comparisons", []) != quantities:
        raise ValueError("The assessment must preserve every derived quantity comparison.")
    for ordinal, ref in enumerate(quantities, 1):
        if ref["resource"] != "quantities/q%04d.json" % ordinal:
            raise ValueError("Quantity comparison order differs from its ledger.")
        material = read_file(root, ref["resource"], ref)
        quantity = json.loads(material)
        for field, allowed in (("observation", {"blind_feedback", "numerical_evidence"}),
                               ("prediction", {"physical_interpretation", "reference"})):
            cited = quantity[field]
            if (kinds.get(cited["resource"]) not in allowed or
                    binding(resources[cited["resource"]]) != {k: cited[k] for k in ("sha256", "byte_count")}):
                raise ValueError("A quantity comparison lost its original input binding.")
        for dependency in quantity["data_dependencies"].values():
            if dependency in array_refs:
                # The comparison cannot read raw arrays. The original numerical
                # reader checks them; retain their common dependency binding.
                continue
            mapped = index["numerical_resources"][dependency["resource"]]
            if binding(inputs[mapped["name"]]) != {k: dependency[k] for k in ("sha256", "byte_count")}:
                raise ValueError("A quantity comparison lost its numerical dependency.")
        kinds[ref["resource"]] = "quantity_comparison"
        quantity_files[ref["resource"]] = material
    resources.update(quantity_files)
    for row in assessment["comparisons"]:
        for field, allowed in CITATION_KINDS.items():
            for ref in row[field]:
                key = ref["resource"]
                if (kinds.get(key) not in allowed or
                        binding(resources[key]) !=
                        {k: ref[k] for k in ("sha256", "byte_count")}):
                    raise ValueError("A comparison citation no longer matches its declared resource.")
    for ref in assessment.get("registered_analyses", []) + [
            ref for item in assessment.get("tested_alternatives", [])
            for ref in [item["hypothesis_resource"], *item.get('registered_analyses', [])]]:
        if ref["resource"] not in resources or binding(resources[ref["resource"]]) != {
                k: ref[k] for k in ("sha256", "byte_count")}:
            raise ValueError("A registered analysis or tested hypothesis lost its input binding.")
    return {"manifest": manifest, "inputs": inputs, "index": index,
            "quantity_files": quantity_files,
            "assessment": assessment, "assessment_raw": raw,
            "input_binding": binding(raw_manifest), "ledger_binding": binding(ledger_raw)}


def reopen_check_feedback(run, *, candidate, checks):
    """Bind a checked response to the original candidate and every supplied check."""
    read_file = materials.read
    proposal = candidate
    result, inputs = read_lattice_run(run)
    parent = json.loads(inputs["predecessor.json"])
    if (parent["origin"] != proposal["origin"] or
            inputs["category.json"] != proposal["context"]["category.json"][1] or
            set(parent["files"]) != set(proposal["files"])):
        raise ValueError("Check feedback belongs to a different candidate.")
    for name, raw in proposal["files"].items():
        if inputs[parent["files"][name]["name"]] != raw:
            raise ValueError("Check feedback changed its predecessor.")
    reports = [read_file(Path(p).parent, Path(p).name) for p in checks]
    if not reports or [inputs[n] for n in parent["required_feedback"]] != reports:
        raise ValueError("Check feedback omitted or changed a supplied check.")
    for raw in reports:
        read_proposal_check(raw, proposal["record"])
    if result['decision'] is None or not {'inputs/' + name for name in parent['required_feedback']} <= {
            r['resource'] for r in result['decision']['sources']}:
        raise ValueError("The lattice decision must address every supplied candidate check.")
    return result


def reopen_feedback(run, comparison):
    """Retain every response; the last response must address the bound previous model."""
    read_file = materials.read
    result, inputs = read_lattice_run(run)
    index = comparison["index"]
    parent = json.loads(inputs["predecessor.json"])
    expected_files = {'model.json', 'source.md', 'record.json', 'proposal.json'}
    if 'physical_conditions_binding' in json.loads(comparison['inputs']['proposal-record.json']):
        expected_files.add('physical_conditions.json')
    if (set(parent["files"]) != expected_files or
            parent["origin"] != index["proposal"] or
            parent["category_binding"] != index["category_binding"] or
            binding(inputs["category.json"]) != index["category_binding"] or
            inputs["comparison.json"] != comparison["assessment_raw"]):
        raise ValueError("Feedback does not refer to the reopened comparison and proposal.")
    for name, ref in parent["files"].items():
        raw = inputs[ref["name"]]
        if (raw != comparison["inputs"]["proposal-" + name] or
                binding(raw) != {k: ref[k] for k in ("sha256", "byte_count")}):
            raise ValueError("Feedback predecessor bytes differ.")
    analysis_name = index["numerical_resources"][index["numerical"]["analysis"]["resource"]]["name"]
    required = {analysis_name, "comparison.json"}
    if (set(parent["required_feedback"]) != required or
            inputs[analysis_name] != comparison["inputs"][analysis_name]):
        raise ValueError("Feedback must preserve both original numerical and comparison analyses.")
    choice = result['decision']
    if choice is None or not {'inputs/' + name for name in required} <= {
            ref['resource'] for ref in choice['sources']}:
        raise ValueError('The lattice decision omitted required original feedback.')
    return result


def proposal_checks(paths, subject):
    """Reopen explicitly supplied checks without grading their scientific strength."""
    read_file = materials.read
    if not paths:
        raise ValueError("Supply the scoped checks, including explicit unavailable checks when applicable.")
    results = []
    for path in paths:
        path = Path(path)
        raw = read_file(path.parent, path.name)
        results.append({"binding": binding(raw), "report": read_proposal_check(raw, subject)})
    return results


def _candidate(*, proposal_run, revision, checks, category_run=None, validation=None, category_root=None,
               candidate_reference=None):
    from autotqft.realization.category_handoff import select_category

    category, category_root = select_category(category_run=category_run, validation=validation,
                                               category_root=category_root)
    if category_root is None:
        raise ValueError("The selected category has no retained verified result.")
    proposal = reopen_proposal(proposal_run, revision, category_root, reference=candidate_reference)
    reviews = proposal_checks(checks, proposal["record"])
    return category, proposal, reviews, category_root


def study_history(numerical, physical):
    """Export every original study, including its declared research inputs."""
    from autotqft.realization import numerical_program

    if numerical_program.binding(numerical_program.encoded(physical)) != numerical["input_bindings"]["model.json"]:
        return None
    history_raw = numerical["files"].get("inputs/history.json")
    history = json.loads(history_raw) if history_raw else {
        "model_binding": numerical["input_bindings"]["model.json"], "studies": []}
    study = {k: deepcopy(v) for k, v in numerical.items() if k != "files"}
    study["files"] = {name: raw.decode("utf-8") for name, raw in numerical["files"].items()
                      if name != "inputs/history.json" and not name.startswith("history/")}
    history["studies"].append(study)
    return history


def blind_history(numerical, physical):
    """Retain eligible history; do not infer target exposure from filenames."""
    history = study_history(numerical, physical)
    from autotqft.realization.research_question import validate_research
    for study in (history or {}).get('studies', []):
        if 'research.json' in study['input_bindings']:
            validate_research(json.loads(study['files']['inputs/research.json']), for_research=True)
    return history


def numerical_research(research, *, response=None):
    """Validate an explicitly selected packet; never import upstream context.

    The supplier owns content selection and its declaration. Neither resource
    kinds nor keyword filters can certify absence of target answers.
    """
    from autotqft.realization.research_question import validate_research
    selected = (response or {}).get("numerical_research")
    if research is not None and selected is not None and research != selected:
        raise ValueError("Explicit and lattice-selected numerical questions differ; select one research intent.")
    research = research if research is not None else selected
    if research is not None:
        validate_research(research, for_research=True)
    return deepcopy(research)


def prepare_initial_task(output, *, policy, proposal_run, revision, checks,
                         category_run=None, validation=None, category_root=None, previous_numerical_run=None,
                         research=None, candidate_reference=None):
    """Prepare a checked candidate without supplied target answers.

    The caller supplies the numerical allocation and independent check records.
    This join does not choose a candidate or qualify a generated checker.
    An explicit previous numerical run is reopened unchanged. Only an identical
    physical model receives its original history; a changed model starts fresh.
    General research enters only through research; target-aware materials
    remain with independent comparison.
    """
    from autotqft.realization import numerical_program

    research = numerical_research(research)
    owners = {Path(run) for run in (category_run, category_root, proposal_run) if run is not None}
    if previous_numerical_run is not None:
        owners.update(storage.study_owners(previous_numerical_run))
    storage.require_external_output(output, owners)
    category, proposal, reviews, _ = _candidate(category_run=category_run, validation=validation, category_root=category_root,
        proposal_run=proposal_run, revision=revision, checks=checks, candidate_reference=candidate_reference)
    route = {"episode": None, "category": category, "checks": reviews,
             "selected_proposal": proposal["origin"], "task_created": False, "input_bindings": None}
    if any(definition_or_source_defects(review["report"]) for review in reviews):
        return {**route, "status": "definition_or_source_repair_required"}
    _legacy_numerical_model(proposal)
    model = Path(proposal_run) / "lattice/revisions" / revision / "model.json"
    history = None
    if previous_numerical_run is not None:
        old_physical = json.loads(read_file(storage.study_root(previous_numerical_run), 'inputs/model.json'))
        numerical = reopen_numerical(previous_numerical_run, old_physical)
        history = blind_history(numerical, _legacy_numerical_model(proposal))
        route["previous_numerical_binding"] = numerical["ledger_binding"]
    model, _ = materials.location(model.parent, model.name)
    inputs = numerical_program.prepare_task(model, output, policy, history=history,
        history_run=previous_numerical_run if history else None,
        research=research)
    return {**route, "status": "numerical_input_ready", "task_created": True,
            "input_bindings": inputs, "history_studies": len(history["studies"]) if history else 0,
            "research_context": numerical_program.research_context(inputs, history, research=research)}


def _episode(*, proposal_run, revision, numerical_run, comparison_run, feedback_run, checks,
             category_run=None, validation=None, category_root=None, candidate_reference=None):
    category, proposal, reviews, category_root = _candidate(category_run=category_run, validation=validation, category_root=category_root,
        proposal_run=proposal_run, revision=revision, checks=checks, candidate_reference=candidate_reference)
    numerical = reopen_numerical(numerical_run, _legacy_numerical_model(proposal))
    comparison = reopen_comparison(comparison_run)
    index = comparison["index"]
    if index["proposal"] != proposal["origin"]:
        raise ValueError("Comparison belongs to a different proposal episode.")
    for name, raw in proposal["files"].items():
        if comparison["inputs"]["proposal-" + name] != raw:
            raise ValueError("Comparison proposal resources differ from the original.")
    if comparison["inputs"]["category.json"] != proposal["context"]["category.json"][1]:
        raise ValueError("Comparison changed the proposal's verified category input.")
    for name, (kind, raw) in proposal['context'].items():
        if kind == 'physical_interpretation' and comparison['inputs'].get(name) != raw:
            raise ValueError("Comparison changed the supplied physical interpretation.")
    for key in ("raw_arrays", "ledger_binding", "input_bindings", "analysis", "runs", "attempts", "request_errors"):
        if index["numerical"][key] != numerical[key]:
            raise ValueError("Comparison differs from the reopened complete numerical study.")
    if "plans" in index["numerical"] and index["numerical"]["plans"] != numerical["plans"]:
        raise ValueError("Comparison changed numerical experiment accounting.")
    if index["numerical"].get("source_computation") != numerical.get("source_computation"):
        raise ValueError("Comparison changed original computation provenance.")
    for key in ("measurements", "size_analyses", "sector_analyses", "jobs"):
        if index["numerical"].get(key) != numerical.get(key):
            raise ValueError("Comparison changed separately requested numerical evidence.")
    if set(index["numerical_resources"]) != set(numerical["files"]):
        raise ValueError("Comparison omitted or added numerical resources.")
    for name, raw in numerical["files"].items():
        ref = index["numerical_resources"][name]
        if (comparison["inputs"][ref["name"]] != raw or
                binding(raw) != {k: ref[k] for k in ("sha256", "byte_count")}):
            raise ValueError("Comparison numerical bytes differ from the original study.")
    supplied_reviews = {entry["binding"]["sha256"] for entry in reviews}
    compared_reviews = {binding(raw)["sha256"] for name, raw in comparison["inputs"].items()
                        if re.fullmatch(r"review-[0-9]+\.json", name)}
    if not supplied_reviews <= compared_reviews:
        raise ValueError("The comparison omitted a supplied independent proposal check.")
    feedback = reopen_feedback(feedback_run, comparison)
    assessment = comparison["assessment"]
    from autotqft.realization.comparison_program import RELATIONS
    summary = {"proposal": proposal["origin"], "category_binding": index["category_binding"],
               "model_binding": proposal["record"]["model_binding"],
               "source_binding": proposal["record"]["source_binding"],
               "assessment_binding": binding(comparison["assessment_raw"]),
               "original_analysis": assessment["original_analysis"],
               "summary_status": "recorded" if "summary" in assessment else "not_recorded",
               "summary": deepcopy(assessment.get("summary")),
               'target_comparison_indices': deepcopy(assessment.get('target_comparison_indices')),
               'tested_alternatives': deepcopy(assessment.get('tested_alternatives', [])),
               'research_context': deepcopy(index.get('research_context')),
               "comparison_counts": {relation: sum(row["relation"] == relation for row in assessment["comparisons"])
                                     for relation in RELATIONS},
               **{key: assessment[key] for key in ("alternatives", "missing_evidence", "feedback")},
               "authority": "Independent target-aware interpretation; no automatic confidence, phase or DB admission verdict."}
    record = {"selected_validation": validation, "category": category,
              "proposal": proposal["origin"], "checks": reviews,
              "numerical": {k: v for k, v in numerical.items() if k != "files"},
              "comparison": {"input_binding": comparison["input_binding"],
                             "ledger_binding": comparison["ledger_binding"],
                             "assessment_binding": binding(comparison["assessment_raw"])},
              "candidate_summary": summary,
              "feedback": feedback, "decision": feedback["decision"]["action"],
              "scope": "Reopened category/proposal/check/study/comparison/decision joins; no phase, novelty, scaling or upstream access-isolation verdict."}
    return record, proposal, numerical, category_root


def inspect_episode(**sources):
    """Reopen one complete research episode without executing any scientific kernel."""
    return _episode(**sources)[0]


def prepare_followup_task(output, *, policy, successor_revision=None, successor_checks=(), research=None, **sources):
    """Route a recorded decision to fresh numerical input, preserving role boundaries.

    The numerical side supplies policy. The lattice proposer chooses neither
    it nor solver settings. Target or comparison feedback must not enter.
    Informed historical evidence stays readable by independent consumers,
    but cannot become new numerical research input.
    """
    from autotqft.realization import numerical_program

    research = numerical_research(research)
    owners = {Path(sources[key]) for key in
              ('category_run', 'category_root', 'proposal_run', 'comparison_run', 'feedback_run')
              if sources.get(key) is not None}
    owners.update(storage.study_owners(sources['numerical_run']))
    storage.require_external_output(output, owners)
    episode, proposal, numerical, category_root = _episode(**sources)
    research = numerical_research(research, response=episode["feedback"]["decision"])
    route = {"episode": episode, "task_created": False, "input_bindings": None,
             "selected_proposal": proposal["origin"], "prior_model_binding": episode["numerical"]["input_bindings"]["model.json"]}
    decision = episode["decision"]
    if decision == "stop":
        return {**route, "status": "stopped_by_proposer"}
    if decision in {"research", "check"}:
        if successor_revision is not None or successor_checks:
            raise ValueError("A research continuation cannot substitute a selected model revision.")
        return {**route, "status": "research_continuation_required"}
    selected = episode['feedback']['decision'].get('revision')
    changed = decision == 'study' and selected != 'previous'
    if not changed and (successor_revision is not None or successor_checks):
        raise ValueError("An unchanged continuation cannot substitute a revised proposal.")
    model = Path(sources["proposal_run"]) / "lattice/revisions" / sources["revision"] / "model.json"
    selected_checks = episode["checks"]
    if changed:
        if successor_revision is not None and successor_revision != selected:
            raise ValueError('The supplied successor differs from the lattice decision.')
        successor_revision = selected
        if successor_revision is None:
            return {**route, "status": "revision_required"}
        successor = reopen_proposal(sources["feedback_run"], successor_revision, category_root)
        if (successor["record"]["predecessor"] != "previous" or
                successor["record"].get("predecessor_origin") != proposal["origin"]):
            raise ValueError("The selected revision does not descend from the response's subject.")
        selected_checks = proposal_checks(successor_checks, successor["record"])
        model = Path(sources["feedback_run"]) / "lattice/revisions" / successor_revision / "model.json"
        route["selected_proposal"] = successor["origin"]
        route["successor_checks"] = selected_checks
        proposal = successor
    defects = [row for review in selected_checks for row in definition_or_source_defects(review["report"])]
    if defects:
        return {**route, "status": "definition_or_source_repair_required"}
    history = blind_history(numerical, _legacy_numerical_model(proposal))
    model, _ = materials.location(model.parent, model.name)
    inputs = numerical_program.prepare_task(model, output, policy, history=history,
        history_run=sources['numerical_run'] if history else None,
        research=research)
    return {**route, "status": "numerical_input_ready", "task_created": True,
            "input_bindings": inputs,
            "history_studies": len(history["studies"]) if history else 0,
            "research_context": numerical_program.research_context(inputs, history, research=research),
            "history_scope": "same_physical_model_only; original research inputs and analyses are preserved"}


def reopen_followup(preparation, numerical_run):
    """Check a prepared transition's frozen study or explicitly paused research."""
    from autotqft.realization.resource_read import checked_reader
    reader = checked_reader()
    if preparation.get("status") != "numerical_input_ready" or not preparation.get("task_created"):
        raise ValueError("This research decision did not create a numerical task.")
    raw = reader(storage.study_root(numerical_run), "inputs/model.json",
                    preparation["input_bindings"]["model.json"])
    ledger = json.loads(reader(numerical_run, "worker/ledger.json"))["numerical_study"]
    paused = ledger.get("research_pause") is not None
    study = reopen_numerical(numerical_run, json.loads(raw), stage="research" if paused else "analysis", reader=reader)
    supplied = {k: v for k, v in study["input_bindings"].items() if k != "first-round.json"}
    if supplied != preparation["input_bindings"]:
        raise ValueError("The follow-up study did not consume its prepared numerical input.")
    episode = preparation["episode"]
    if ((episode is not None and study["ledger_binding"] == episode["numerical"]["ledger_binding"]) or
            study["ledger_binding"] == preparation.get("previous_numerical_binding")):
        raise ValueError("The old study cannot stand in for an executed follow-up.")
    if paused:
        return {"status": "numerical_research_paused", "research_pause": study["research_pause"],
                "input_bindings": study["input_bindings"], "ledger_binding": study["ledger_binding"],
                "scope": "Unfinished research; continue its original checkpoint and executor. No completed analysis or physical judgment."}
    return {"status": "followup_study_frozen" if episode is not None else "initial_study_frozen",
            "input_bindings": study["input_bindings"],
            "ledger_binding": study["ledger_binding"], "analysis": study["analysis"],
            "attempts": study["attempts"],
            "scope": "Executed and frozen attempts, including failures; no phase or evidence-strength verdict."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    compare = sub.add_parser("compare")
    for flag in ("proposal-run", "revision", "category-root", "numerical-run", "output"):
        compare.add_argument("--" + flag, required=True)
    compare.add_argument("--review", action="append", default=[])
    feedback = sub.add_parser("feedback")
    feedback.add_argument("--comparison-run", required=True)
    feedback.add_argument("--output", required=True)
    checks = sub.add_parser("check-feedback")
    for flag in ("proposal-run", "revision", "category-root", "output"):
        checks.add_argument("--" + flag, required=True)
    checks.add_argument("--check", action="append", required=True)
    for command in ("inspect-episode", "followup"):
        selected = sub.add_parser(command)
        for flag in ("proposal-run", "revision", "numerical-run", "comparison-run", "feedback-run"):
            selected.add_argument("--" + flag, required=True)
        category = selected.add_mutually_exclusive_group(required=True)
        category.add_argument("--category-run")
        category.add_argument("--category-root")
        selected.add_argument("--validation", type=int)
        selected.add_argument("--check", action="append", required=True)
        if command == "followup":
            selected.add_argument("--output", required=True)
            selected.add_argument("--policy", required=True, help="Policy supplied by the numerical side, not the proposer.")
            selected.add_argument("--successor-revision")
            selected.add_argument("--successor-check", action="append", default=[])
            selected.add_argument("--numerical-research", help="Selected question/resources JSON with a target_answers declaration.")
    complete = sub.add_parser("followup-complete")
    complete.add_argument("--preparation", required=True)
    complete.add_argument("--numerical-run", required=True)
    a = parser.parse_args()
    if a.command == "compare":
        result = prepare_comparison_task(a.output, proposal_run=a.proposal_run, revision=a.revision,
                                         category_root=a.category_root, numerical_run=a.numerical_run, reviews=a.review)
    elif a.command == "feedback":
        result = prepare_feedback_task(a.output, comparison_run=a.comparison_run)
    elif a.command == "check-feedback":
        result = prepare_check_feedback_task(a.output, proposal_run=a.proposal_run,
                    revision=a.revision, category_root=a.category_root, checks=a.check)
    elif a.command == "followup-complete":
        path = Path(a.preparation)
        result = reopen_followup(json.loads(read_file(path.parent, path.name)), a.numerical_run)
    else:
        if (a.category_run is not None) != (a.validation is not None):
            parser.error("Supply --validation only with --category-run.")
        sources = {key: getattr(a, key) for key in (
            "category_run", "validation", "category_root", "proposal_run", "revision", "numerical_run", "comparison_run", "feedback_run")
            if getattr(a, key) is not None}
        sources["checks"] = a.check
        if a.command == "inspect-episode":
            result = inspect_episode(**sources)
        else:
            path = Path(a.policy)
            result = prepare_followup_task(a.output, policy=json.loads(read_file(path.parent, path.name)),
                        successor_revision=a.successor_revision, successor_checks=a.successor_check,
                        research=json.loads(Path(a.numerical_research).read_bytes()) if a.numerical_research else None, **sources)
    print(json_text(result), end="")


if __name__ == "__main__":
    main()
