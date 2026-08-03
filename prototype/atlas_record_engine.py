"""Version-neutral exact dependency-graph mechanics for Atlas records.

Record-family adapters own scientific validation and the meaning of each
dependency role.  This module only constructs a closed canonical graph,
rejects identity collisions and cycles, and computes exact graph projections.
It mints no identity and grants no admission, state, writer, or product
authority.
"""

import copy
import hashlib
from collections.abc import Mapping
from functools import cmp_to_key

import canonical_identity as CI
import kb_identity_v2 as K2


class RecordGraphConflict(ValueError):
    """A supplied exact record graph cannot have one coherent closure."""


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _stream_identity_digest(envelope):
    """Streaming digest injection point for collision-path qualification."""
    return CI.iterative_canonical_sha256(envelope)


def iterative_canonical_compare(left, right):
    """Lexicographically compare exact canonical streams without materializing."""
    left_chunks = iter(CI.iter_canonical_bytes(left))
    right_chunks = iter(CI.iter_canonical_bytes(right))
    left_chunk = b""
    right_chunk = b""
    left_offset = 0
    right_offset = 0
    left_done = False
    right_done = False
    while True:
        if left_offset == len(left_chunk) and not left_done:
            try:
                left_chunk = next(left_chunks)
                left_offset = 0
            except StopIteration:
                left_done = True
        if right_offset == len(right_chunk) and not right_done:
            try:
                right_chunk = next(right_chunks)
                right_offset = 0
            except StopIteration:
                right_done = True
        if left_done or right_done:
            if left_done and right_done:
                return 0
            return -1 if left_done else 1
        length = min(
            len(left_chunk) - left_offset,
            len(right_chunk) - right_offset)
        left_part = left_chunk[left_offset:left_offset + length]
        right_part = right_chunk[right_offset:right_offset + length]
        if left_part != right_part:
            return -1 if left_part < right_part else 1
        left_offset += length
        right_offset += length


def mint_identity_streaming(domain, namespace, payload):
    """Mint the unchanged canonical-identity@v1 bytes from an exact stream."""
    envelope = CI.canonical_envelope(domain, namespace, payload)
    digest = _stream_identity_digest(envelope)
    return {
        "schema": CI.SCHEMA,
        "domain": domain,
        "namespace": namespace,
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": CI.DIGEST_ALGORITHM,
        "digest": digest,
        "id": CI.identity_id(namespace, digest),
        "payload": payload,
    }


def validate_identity_streaming(
        identity, expected_domain=None, expected_namespace=None):
    """Validate canonical-identity@v1 without materializing its envelope."""
    required = {
        "schema", "domain", "namespace", "canonicalizer",
        "digest_algorithm", "digest", "id", "payload",
    }
    if not isinstance(identity, dict) or set(identity) != required:
        raise ValueError("invalid canonical identity shape")
    if (
            identity["schema"] != CI.SCHEMA or
            identity["canonicalizer"] != CI.CANONICALIZER or
            identity["digest_algorithm"] != CI.DIGEST_ALGORITHM):
        raise ValueError("unsupported canonical identity contract")
    domain = identity["domain"]
    namespace = identity["namespace"]
    envelope = CI.canonical_envelope(domain, namespace, identity["payload"])
    if expected_domain is not None and domain != expected_domain:
        raise ValueError("canonical identity domain mismatch")
    if expected_namespace is not None and namespace != expected_namespace:
        raise ValueError("canonical identity namespace mismatch")
    digest = _stream_identity_digest(envelope)
    if identity["digest"] != digest:
        raise ValueError("canonical identity digest does not bind its payload")
    if identity["id"] != CI.identity_id(namespace, digest):
        raise ValueError("canonical identity ID does not bind its digest")
    return identity


def compare_identity_for_write_streaming(existing, incoming):
    """Collision-check complete identity envelopes without materialization."""
    validate_identity_streaming(existing)
    validate_identity_streaming(incoming)
    if existing["id"] != incoming["id"]:
        return False
    left = CI.canonical_envelope(
        existing["domain"], existing["namespace"], existing["payload"])
    right = CI.canonical_envelope(
        incoming["domain"], incoming["namespace"], incoming["payload"])
    if iterative_canonical_compare(left, right) != 0:
        raise CI.IdentityCollisionError(
            "equal canonical identity has different canonical bytes")
    return True


def _validate_identity(identity, streaming):
    validator = (
        validate_identity_streaming if streaming else CI.validate_identity)
    return validator(identity)


def _validate_identity_reference(reference, streaming):
    if not streaming:
        return K2.validate_identity_reference(reference)
    if (
            not isinstance(reference, dict) or
            set(reference) != {"schema", "id", "canonical_identity"} or
            reference.get("schema") != K2.IDENTITY_REFERENCE_SCHEMA or
            not isinstance(reference.get("id"), str)):
        raise ValueError("invalid canonical identity reference")
    identity = validate_identity_streaming(reference["canonical_identity"])
    if reference["id"] != identity["id"]:
        raise ValueError("identity reference address/envelope mismatch")
    return reference


def canonical_sort(values, *, streaming=False):
    """Sort exact JSON values by canonical bytes with an opt-in stream path."""
    if streaming:
        values.sort(key=cmp_to_key(iterative_canonical_compare))
    else:
        values.sort(key=CI.canonical_json)
    return values


def identity_reference(identity, *, streaming=False, copy_identity=True):
    _validate_identity(identity, streaming)
    canonical = _copy_exact(identity) if copy_identity else identity
    return {
        "schema": K2.IDENTITY_REFERENCE_SCHEMA,
        "id": canonical["id"],
        "canonical_identity": canonical,
    }


def same_identity(left, right, label, *, streaming=False):
    _validate_identity(left, streaming)
    _validate_identity(right, streaming)
    compare = (
        compare_identity_for_write_streaming
        if streaming else CI.compare_identity_for_write)
    if (
            left["id"] != right["id"] or
            not compare(left, right)):
        raise CI.IdentityCollisionError(label + " identities differ")
    return left


def validate_record_map(records, *, streaming=False):
    if not isinstance(records, Mapping):
        raise ValueError("record graph requires an exact identity map")
    result = {}
    for address, identity in records.items():
        if not isinstance(address, str):
            raise ValueError("record graph address is not a string")
        _validate_identity(identity, streaming)
        if address != identity["id"]:
            raise ValueError("record graph address differs from its identity")
        prior = result.get(address)
        if prior is not None:
            same_identity(
                prior, identity, "record graph", streaming=streaming)
        result[address] = identity
    return result


def accounting_sha256(value, *, streaming=False):
    if streaming:
        return CI.iterative_canonical_sha256(value)
    return hashlib.sha256(CI.canonical_bytes(value)).hexdigest()


def collect_admission_records(
        receipt_references, record_from_receipt, *, streaming=False):
    """Resolve one exact receipt and one unique record per supplied reference."""
    if not isinstance(receipt_references, (list, tuple)):
        raise ValueError("admission receipts are not an exact array")
    if not callable(record_from_receipt):
        raise ValueError("admission record adapter is not callable")
    receipts = {}
    records = {}
    for reference in receipt_references:
        _validate_identity_reference(reference, streaming)
        receipt = reference["canonical_identity"]
        prior_receipt = receipts.setdefault(receipt["id"], receipt)
        same_identity(
            prior_receipt, receipt, "admission receipt", streaming=streaming)
        record = record_from_receipt(receipt)
        _validate_identity(record, streaming)
        if record["id"] in records:
            raise ValueError("one record has multiple admission receipts")
        records[record["id"]] = record
    return receipts, records


def build_admission_graph(
        receipt_references, record_from_receipt, dependency_rows, *,
        edge_schema, dependency_field, dependent_field, streaming=False):
    receipts, records = collect_admission_records(
        receipt_references, record_from_receipt, streaming=streaming)
    edges = build_dependency_edges(
        records, dependency_rows, edge_schema=edge_schema,
        dependency_field=dependency_field, dependent_field=dependent_field,
        streaming=streaming)
    validate_acyclic(
        records, edges, dependency_field=dependency_field,
        dependent_field=dependent_field, streaming=streaming)
    return {
        "receipts": receipts,
        "records": records,
        "dependency_edges": edges,
        "receipt_accounting_sha256": accounting_sha256(
            receipt_references, streaming=streaming),
        "dependency_accounting_sha256": accounting_sha256(
            edges, streaming=streaming),
    }


def build_dependency_edges(
        records, dependency_rows, *, edge_schema, dependency_field,
        dependent_field, streaming=False):
    """Build one canonical, closed edge index from a family adapter.

    ``dependency_rows(record)`` must return ordered ``(role, identity)``
    pairs whose scientific meaning has already been validated by the adapter.
    The final edge set is canonicalized independently of record iteration
    order, so it can be shared by legacy and successor record families.
    """
    records = validate_record_map(records, streaming=streaming)
    if not callable(dependency_rows):
        raise ValueError("record dependency adapter is not callable")
    rows = []
    for dependent in records.values():
        dependencies = dependency_rows(dependent)
        if not isinstance(dependencies, (list, tuple)):
            raise ValueError("record dependency adapter returned no exact list")
        for item in dependencies:
            if (
                    not isinstance(item, (list, tuple)) or len(item) != 2 or
                    not isinstance(item[0], str) or not item[0]):
                raise ValueError("record dependency adapter returned a bad row")
            role, dependency = item
            _validate_identity(dependency, streaming)
            if dependency["id"] not in records:
                raise ValueError(
                    "admission manifest is not closed under record "
                    "dependencies")
            same_identity(
                dependency, records[dependency["id"]],
                "admission-manifest dependency", streaming=streaming)
            canonical_dependency = records[dependency["id"]]
            rows.append({
                "schema": edge_schema,
                "role": role,
                dependency_field: identity_reference(
                    canonical_dependency, streaming=streaming,
                    copy_identity=not streaming),
                dependent_field: identity_reference(
                    dependent, streaming=streaming,
                    copy_identity=not streaming),
            })
    canonical_sort(rows, streaming=streaming)
    if streaming:
        keys = {
            (
                row["schema"], row["role"],
                row[dependency_field]["id"], row[dependent_field]["id"])
            for row in rows}
    else:
        keys = {CI.canonical_json(row) for row in rows}
    if len(keys) != len(rows):
        raise ValueError("admission manifest has duplicate dependency edges")
    return rows


def dependency_sets(
        records, edges, *, dependency_field, dependent_field,
        streaming=False):
    records = validate_record_map(records, streaming=streaming)
    dependencies = {record_id: set() for record_id in records}
    for edge in edges:
        if (
                not isinstance(edge, dict) or
                dependency_field not in edge or dependent_field not in edge):
            raise ValueError("record dependency edge has an invalid shape")
        dependency = edge[dependency_field]
        dependent = edge[dependent_field]
        _validate_identity_reference(dependency, streaming)
        _validate_identity_reference(dependent, streaming)
        dependency_id = dependency["id"]
        dependent_id = dependent["id"]
        if dependency_id not in records or dependent_id not in records:
            raise ValueError("record dependency edge escapes its record map")
        same_identity(
            dependency["canonical_identity"], records[dependency_id],
            "dependency edge endpoint", streaming=streaming)
        same_identity(
            dependent["canonical_identity"], records[dependent_id],
            "dependent edge endpoint", streaming=streaming)
        dependencies[dependent_id].add(dependency_id)
    return dependencies


def validate_acyclic(
        records, edges, *, dependency_field, dependent_field,
        streaming=False):
    dependencies = dependency_sets(
        records, edges, dependency_field=dependency_field,
        dependent_field=dependent_field, streaming=streaming)
    state = {}

    def visit(record_id):
        if state.get(record_id) == "visiting":
            raise RecordGraphConflict("admitted record dependency graph has a cycle")
        if state.get(record_id) == "done":
            return
        state[record_id] = "visiting"
        for dependency_id in sorted(dependencies[record_id]):
            visit(dependency_id)
        state[record_id] = "done"

    for record_id in sorted(dependencies):
        visit(record_id)
    return edges


def dependency_descendants(
        target_id, records, edges, *, dependency_field, dependent_field,
        streaming=False):
    records = validate_record_map(records, streaming=streaming)
    if target_id not in records:
        raise ValueError("dependency target is outside the record graph")
    dependencies = dependency_sets(
        records, edges, dependency_field=dependency_field,
        dependent_field=dependent_field, streaming=streaming)
    dependents = {record_id: set() for record_id in records}
    for dependent_id, dependency_ids in dependencies.items():
        for dependency_id in dependency_ids:
            dependents[dependency_id].add(dependent_id)
    affected = set()
    frontier = list(sorted(dependents[target_id]))
    while frontier:
        record_id = frontier.pop(0)
        if record_id in affected:
            continue
        affected.add(record_id)
        frontier.extend(sorted(dependents[record_id] - affected))
    return [records[record_id] for record_id in sorted(affected)]
