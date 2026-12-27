"""Read a selected physical candidate independently of its research session.

The physical reader checks model/source correspondence. The selection reader
also resolves original bound context. Neither recovers a Worker, requalifies a
category, reruns definition checks or assigns phase/check authority.
"""

import hashlib
import json
from pathlib import PurePosixPath

from autotqft.lattice.expressions import loads
from autotqft.lattice.checks import binding


def read_calculation(raw, *, read):
    """Resolve one original program attempt, including failed attempts.

    The caller binds the selected record. Its declared files are the source,
    inputs and outputs of this attempt; unrelated research is not required.
    Retention and successful execution grant no scientific authority.
    """
    record = json.loads(raw)
    if record.get('operation') != 'proposal_calculation':
        raise ValueError('Select a retained research program attempt.')
    files = {}
    for ref in record['files']:
        payload = read(ref)
        if binding(payload) != {key: ref[key] for key in ('sha256', 'byte_count')}:
            raise ValueError('Missing or changed calculation evidence: ' + ref['resource'])
        files[ref['resource']] = payload
    if record['code_binding'] not in [{key: ref[key] for key in ('sha256', 'byte_count')}
                                     for ref in record['files']]:
        raise ValueError('The calculation is missing its original source code.')
    return {'record': record, 'files': files}


def read_candidate(raw, *, model, source):
    """Read the original proposal and its two explicitly selected payloads.

    A directory, ledger, task and model provider are unnecessary. Source prose
    and assembly notes remain declarations. Scientific interpretation of the
    physical definition belongs to its selected interpreter or numerical tool;
    target correspondence and research continuation have separate consumers.
    """
    proposal = json.loads(raw)
    if proposal.get("status") != "development_hamiltonian_proposal_not_a_realization_claim":
        raise ValueError("Expected a retained physical candidate, not a phase claim.")
    for name, payload in (("model", model), ("source", source)):
        expected = {"sha256": hashlib.sha256(payload).hexdigest(), "byte_count": len(payload)}
        if proposal.get(name, {}).get("binding") != expected:
            raise ValueError("Proposal source/model binding differs.")
    # Path.read_text used by authoring preserves text with universal newlines.
    text = source.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    if proposal["source"].get("text") != text:
        raise ValueError("The proposal's source text differs from its bound original.")
    document = loads(model.decode("utf-8"))
    if not isinstance(document, dict) or document.get("format") != proposal["model"].get("format"):
        raise ValueError("The proposal's model format differs from its bound original.")
    return {"proposal": proposal, "model": document,
            **({'physical_conditions': proposal['physical_conditions']}
               if 'physical_conditions' in proposal else {})}


def read_selection(reference, *, read):
    """Read one bound candidate record and its selected scientific context.

    ``read(reference)`` resolves original resource bytes. The owner may use a
    directory or an in-memory collection; no invocation/task discovery occurs.
    The record commits the full proposal, which binds model, source, target and
    any retained context. All are declarations, not scientific qualification.
    """
    def checked(ref):
        raw = read(ref)
        if {"sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)} != {
                key: ref[key] for key in ("sha256", "byte_count")}:
            raise ValueError("Changed selected candidate resource: " + ref["resource"])
        return raw

    raw = checked(reference)
    record = json.loads(raw)
    if record.get('status') != 'definition_valid_proposal' or 'proposal_binding' not in record:
        raise ValueError('Select an independently bound candidate record; older invocation records need their archive reader.')
    parent = PurePosixPath(reference['resource']).parent
    files = {'record.json': raw}
    for name, field in (('proposal.json','proposal_binding'), ('model.json','model_binding'), ('source.md','source_binding')):
        files[name] = checked({'resource': str(parent/name), **record[field]})
    if 'physical_conditions_binding' in record:
        files['physical_conditions.json'] = checked({
            'resource': str(parent/'physical_conditions.json'), **record['physical_conditions_binding']})
    candidate = read_candidate(files['proposal.json'], model=files['model.json'], source=files['source.md'])
    proposal = candidate['proposal']
    context = {}
    subject = proposal['category_resource']
    kind = 'target' if subject['resource'] == 'inputs/target.json' else 'category'
    references = [{'kind': kind, **subject}, *proposal.get('research_context', [])]
    for ref in references:
        name = PurePosixPath(ref['resource']).name
        if name in context:
            raise ValueError('Selected candidate context contains colliding names.')
        context[name] = (ref['kind'], checked(ref))
    return {**candidate, 'record':record, 'files':files, 'context':context,
            'reference': dict(reference)}
