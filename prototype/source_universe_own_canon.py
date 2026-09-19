"""Lossless pre-genesis autoTQFT own-reference universe.

This adapter inventories the complete canonical debug-KB object layer and the
append-only evidence needed to interpret it.  It is deliberately conservative
for novelty: every positive or nonterminal object assertion remains a distinct
reference record, and every exact positive witness that invalidated a historical
``NOCAT`` assertion is added as its own occurrence.  Negative assertions are
accounted as source items but are not category records.

Only exact integer fusion tensors and ranks are exposed as comparison
invariants.  Historical finite root selectors are never upgraded to ``spec@v3``
by this adapter.  Enumeration and mapping replay therefore grant no product
admission, category-validity, equivalence, or genesis authority.  The clean
product snapshot must replace this pre-genesis reference scope at genesis.
"""

import argparse
from collections import Counter
import hashlib
import json
import os
import tempfile

import jsonschema

from autotqft.evidence import category_contract as DBS
import kb_validity as VALIDITY
import source_universe as SOURCE
from autotqft.evidence import exact_json as CI


UNIVERSE_DEFINITION_ID = (
    "autotqft-pre-genesis-own-reference-universe-v1")
CONTRACT_PATH = os.path.join(
    SOURCE.REPO, "sources", "own_canon_universe_manifest_v1.json")
CONTRACT_SCHEMA_PATH = os.path.join(
    os.path.dirname(__file__), "schemas",
    "own_canon_source_universe_manifest_v1.schema.json")
KB_V1_SCHEMA_PATH = os.path.join(
    os.path.dirname(__file__), "schemas", "kb_entry.schema.json")
KB_V2_SCHEMA_PATH = os.path.join(
    os.path.dirname(__file__), "schemas", "kb_entry_v2.schema.json")

_NEGATIVE_TYPES = {"no_categorification"}
_NONTERMINAL_TYPES = {"INPUT_INCOMPLETE", "UNSUPPORTED"}


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _write_json(path, document):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=1, sort_keys=True)
        handle.write("\n")


def _load_contract(path=CONTRACT_PATH):
    raw = _read(path)
    contract = CI.loads_source_json(
        raw, "own-canon universe contract", allow_float=False)
    schema = json.load(open(CONTRACT_SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(contract)
    return contract, raw


def _portable_repo_path(repo, relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ValueError("own-canon snapshot contains a nonportable path")
    direct = os.path.abspath(os.path.join(repo, *relative.split("/")))
    resolved = os.path.realpath(direct)
    root = os.path.realpath(repo)
    if (
            os.path.commonpath([root, resolved]) != root or
            direct != resolved or not os.path.isfile(resolved)):
        raise ValueError(
            "own-canon snapshot member is absent, symlinked, or escapes repo")
    return resolved


def _object_paths(repo, contract):
    relative_root = contract["snapshot_membership"]["object_tree"]
    root = os.path.join(repo, *relative_root.split("/"))
    if not os.path.isdir(root) or os.path.islink(root):
        raise ValueError("own-canon object tree is absent or symlinked")
    paths = []
    for directory, dirnames, filenames in os.walk(
            root, topdown=True, followlinks=False):
        dirnames.sort()
        for dirname in dirnames:
            if os.path.islink(os.path.join(directory, dirname)):
                raise ValueError("own-canon object tree contains a symlink")
        for filename in sorted(filenames):
            path = os.path.join(directory, filename)
            if (
                    not filename.endswith(".json") or
                    os.path.islink(path) or not os.path.isfile(path)):
                raise ValueError(
                    "own-canon object tree contains a non-JSON/nonregular item")
            paths.append(
                os.path.relpath(path, repo).replace(os.sep, "/"))
    if not paths:
        raise ValueError("own-canon object tree is empty")
    return sorted(paths)


def _validity_events(repo):
    return VALIDITY.load_events(
        kb=os.path.join(repo, "kb"), repo=repo)


def _snapshot_paths(repo, contract, events):
    paths = _object_paths(repo, contract)
    paths.extend(contract["snapshot_membership"]["support_files"])
    paths.extend(
        reference["path"]
        for event in events for reference in event["evidence"])
    paths = sorted(paths)
    if len(paths) != len(set(paths)):
        raise ValueError("own-canon snapshot membership contains duplicates")
    for relative in paths:
        _portable_repo_path(repo, relative)
    return paths


def _snapshot(repo, contract, paths):
    members = []
    for relative in paths:
        raw = _read(_portable_repo_path(repo, relative))
        members.append({
            "path": relative,
            "byte_length": len(raw),
            "sha256": _sha256(raw),
        })
    identity = contract["snapshot_membership"]["snapshot_identity"]
    digest = _sha256(_canonical_bytes({
        "identity_algorithm": identity,
        "members": members,
    }))
    return members, {
        "identity_kind": "repository_tree_sha256",
        "identity": identity,
        "sha256": digest,
    }


def _item_id(relative):
    return "own_canon:item-sha256:" + _sha256(
        b"autoTQFT\0own-canon-source-item@v1\0" +
        relative.encode("utf-8"))


def _kb_record_id(entry_id):
    return "own_canon:kb-entry-sha256:" + _sha256(
        b"autoTQFT\0own-canon-kb-entry@v1\0" +
        entry_id.encode("utf-8"))


def _witness_record_id(event_id, evidence_index):
    return "own_canon:validity-witness:%s:%d" % (
        event_id, evidence_index)


def _mapping_id(record_id):
    return record_id + ":exact-N"


def _mapping_filename(record_id):
    return "mappings/own-canon-%s.invariants.json" % _sha256(
        record_id.encode("utf-8"))


def _artifact_binding(artifact_root, relative):
    raw = _read(os.path.join(artifact_root, *relative.split("/")))
    return {
        "file": relative,
        "byte_length": len(raw),
        "sha256": _sha256(raw),
        "schema": SOURCE.INVARIANT_SCHEMA,
        "artifact_layer": "own_canon",
        "source_assertion": False,
    }


def _fusion_tensor(obj, label):
    if not isinstance(obj, dict):
        raise ValueError("%s has no object payload" % label)
    rank = obj.get("rank")
    labels = obj.get("labels")
    unit = obj.get("unit")
    rows = obj.get("N")
    if (
            not isinstance(rank, int) or isinstance(rank, bool) or rank < 1 or
            not isinstance(labels, list) or len(labels) != rank or
            len(labels) != len(set(labels)) or
            not all(isinstance(value, str) and value for value in labels) or
            unit not in labels or not isinstance(rows, list)):
        raise ValueError("%s has a malformed exact fusion tensor" % label)
    order = {value: index for index, value in enumerate(labels)}
    coefficients = []
    seen = set()
    for row in rows:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(value not in order for value in row[:3]) or
                not isinstance(row[3], int) or isinstance(row[3], bool) or
                row[3] < 1):
            raise ValueError("%s has a malformed fusion coefficient" % label)
        coordinate = tuple(row[:3])
        if coordinate in seen:
            raise ValueError("%s has a duplicate fusion coordinate" % label)
        seen.add(coordinate)
        coefficients.append(list(row))
    coefficients.sort(
        key=lambda row: (order[row[0]], order[row[1]], order[row[2]]))
    return {
        "rank": rank,
        "fusion_tensor": {
            "labels": labels,
            "unit": unit,
            "coefficients": coefficients,
            "zero_coefficients_implicit": True,
        },
        "exact_comparison_fields": ["rank", "fusion_tensor"],
        "field_provenance": [
            {"field": "rank", "basis": "SOURCE_EXACT_FIELD"},
            {"field": "fusion_tensor", "basis": "SOURCE_EXACT_FIELD"},
        ],
    }


def _profile(record_id, obj, artifact_root):
    mapping_id = _mapping_id(record_id)
    document = SOURCE.seal_exact_reference_invariants({
        "authority": SOURCE.INVARIANT_AUTHORITY,
        "source_id": "own_canon",
        "source_record_id": record_id,
        "mapping_id": mapping_id,
        "invariants": _fusion_tensor(obj, record_id),
        "comparison_authority": (
            "necessary_invariants_may_prove_distinctness_but_never_equivalence"),
    })
    relative = _mapping_filename(record_id)
    _write_json(os.path.join(artifact_root, *relative.split("/")), document)
    return {
        "mapping_id": mapping_id,
        "mapping_kind": "exact_necessary_invariants",
        "state": "AVAILABLE",
        "artifact": _artifact_binding(artifact_root, relative),
    }


def _entry_validators():
    schemas = [
        json.load(open(KB_V1_SCHEMA_PATH, encoding="utf-8")),
        json.load(open(KB_V2_SCHEMA_PATH, encoding="utf-8")),
    ]
    return {
        "kb-entry@v1": jsonschema.validators.validator_for(schemas[0])(
            schemas[0]),
        "kb-entry@v2": jsonschema.validators.validator_for(schemas[1])(
            schemas[1]),
    }


def _load_entries(repo, object_paths):
    validators = _entry_validators()
    by_id = {}
    by_path = {}
    for relative in object_paths:
        raw = _read(_portable_repo_path(repo, relative))
        entry = CI.loads_source_json(
            raw, "own-canon KB object", allow_float=True)
        validator = validators.get(entry.get("schema"))
        if validator is None:
            raise ValueError("own-canon KB object has an unknown schema")
        validator.validate(entry)
        if entry["schema"] == "kb-entry@v2":
            expected = hashlib.sha256(json.dumps(
                entry["payload"], sort_keys=True).encode()).hexdigest()
            if entry["payload_sha256"] != expected:
                raise ValueError("own-canon v2 payload hash is stale")
            obj = entry["payload"]["object"]
        else:
            obj = entry["object"]
        _fusion_tensor(obj, entry["id"])
        if entry["id"] in by_id:
            raise ValueError("own-canon KB has duplicate entry IDs")
        row = {"entry": entry, "object": obj, "relative_path": relative}
        by_id[entry["id"]] = row
        by_path[relative] = row
    return by_id, by_path


def _assertions(raw_item_id, values):
    return sorted([
        {"raw_item_id": raw_item_id, "field": field, "value": str(value)}
        for field, value in values.items()
    ], key=lambda row: (row["raw_item_id"], row["field"], row["value"]))


def _diagnostics(raw_item_id, codes):
    return [
        {"code": code, "raw_item_ids": [raw_item_id]}
        for code in sorted(set(codes))
    ]


def _kb_records(entries, artifact_root):
    selected = {
        entry_id: row for entry_id, row in entries.items()
        if row["entry"]["classification"]["type"] not in _NEGATIVE_TYPES
    }
    record_ids = {
        entry_id: _kb_record_id(entry_id) for entry_id in selected
    }
    records = []
    attachments = {}
    counters = Counter()
    for entry_id in sorted(selected):
        row = selected[entry_id]
        entry = row["entry"]
        relative = row["relative_path"]
        raw_item_id = _item_id(relative)
        class_type = entry["classification"]["type"]
        record_kind = (
            "source_metadata_record"
            if class_type in _NONTERMINAL_TYPES else
            "categorification_record")
        counters[record_kind] += 1
        diagnostics = []
        if entry.get("phase") == "debug":
            diagnostics.append("DEBUG_PHASE_ASSERTION_NOT_PRODUCT_ADMISSION")
        if entry["schema"] == "kb-entry@v1":
            diagnostics.append(
                "LEGACY_PRESENTATION_NOT_PROMOTED_TO_SPEC_V3")
        if class_type in _NONTERMINAL_TYPES:
            diagnostics.append("NONTERMINAL_KB_CLASSIFICATION")
        parent = entry.get("parent_id") or entry.get("parent")
        parents = []
        assertion_values = {
            "kb.classification_type": class_type,
            "kb.entry_id": entry_id,
            "kb.entry_schema": entry["schema"],
            "kb.phase": entry["phase"],
        }
        if parent:
            assertion_values["kb.parent_id"] = parent
            if parent in record_ids:
                parents.append(record_ids[parent])
            else:
                diagnostics.append("PARENT_ENTRY_NOT_IN_REFERENCE_CHANNEL")
        record_id = record_ids[entry_id]
        records.append({
            "record_id": record_id,
            "record_kind": record_kind,
            "source_locator": relative,
            "raw_item_ids": [raw_item_id],
            "source_identity_assertions": _assertions(
                raw_item_id, assertion_values),
            "source_diagnostics": _diagnostics(
                raw_item_id, diagnostics),
            "parent_record_ids": sorted(parents),
            "parse_state": "OWN_CANON_PRESENT",
            "comparison_mappings": [
                _profile(record_id, row["object"], artifact_root)],
        })
        attachments.setdefault(relative, set()).add(record_id)
    return records, attachments, counters


def _positive_witness_object(repo, reference):
    relative = reference["path"]
    raw = _read(_portable_repo_path(repo, relative))
    document = CI.loads_source_json(
        raw, "own-canon positive validity witness", allow_float=True)
    if document.get("schema") in (DBS.SPEC_V1, DBS.SPEC_V3):
        DBS.validate_scalar_spec(document)
        obj = dict(document)
        obj["rank"] = len(document["labels"])
    elif document.get("schema") == DBS.FUSION_CATEGORY_REALIZATION_V1:
        DBS.validate_fusion_realization(document)
        obj = dict(document)
        obj["rank"] = len(document["labels"])
    else:
        raise ValueError(
            "positive validity evidence is not an exact supported witness")
    return document, obj


def _witness_records(repo, events, artifact_root):
    records = []
    attachments = {}
    validity_path = "kb/validity_events.jsonl"
    validity_item = _item_id(validity_path)
    for event in events:
        if not (
                event["evidence_validity"] == "INVALIDATED" and
                event["subject_id"].startswith("NOCAT:")):
            continue
        for index, reference in enumerate(event["evidence"], 1):
            if reference["outcome"] != "PROVED":
                continue
            document, obj = _positive_witness_object(repo, reference)
            record_id = _witness_record_id(event["event_id"], index)
            evidence_item = _item_id(reference["path"])
            records.append({
                "record_id": record_id,
                "record_kind": "categorification_record",
                "source_locator": "%s#evidence-%d" % (
                    validity_path, index),
                "raw_item_ids": sorted([validity_item, evidence_item]),
                "source_identity_assertions": _assertions(validity_item, {
                    "validity.event_id": event["event_id"],
                    "validity.evidence_profile": reference["profile"],
                    "validity.subject_id": event["subject_id"],
                    "validity.witness_schema": document["schema"],
                }),
                "source_diagnostics": [{
                    "code": "POSITIVE_COUNTEREXAMPLE_NOT_PRODUCT_ENTRY",
                    "raw_item_ids": [evidence_item],
                }],
                "parent_record_ids": [],
                "parse_state": "OWN_CANON_PRESENT",
                "comparison_mappings": [
                    _profile(record_id, obj, artifact_root)],
            })
            attachments.setdefault(validity_path, set()).add(record_id)
            attachments.setdefault(reference["path"], set()).add(record_id)
    return records, attachments


def generate(repo, artifact_root, contract_path=CONTRACT_PATH):
    repo = os.path.realpath(repo)
    artifact_root = os.path.realpath(artifact_root)
    os.makedirs(artifact_root, exist_ok=True)
    contract, _raw = _load_contract(contract_path)
    if contract["id"] != UNIVERSE_DEFINITION_ID:
        raise ValueError("own-canon universe definition is stale")
    events = _validity_events(repo)
    paths = _snapshot_paths(repo, contract, events)
    snapshot_members, snapshot = _snapshot(repo, contract, paths)
    object_root = contract["snapshot_membership"]["object_tree"] + "/"
    object_paths = [
        relative for relative in paths if relative.startswith(object_root)]
    entries, by_path = _load_entries(repo, object_paths)

    records, attachments, counters = _kb_records(entries, artifact_root)
    witness_records, witness_attachments = _witness_records(
        repo, events, artifact_root)
    records.extend(witness_records)
    for relative, record_ids in witness_attachments.items():
        attachments.setdefault(relative, set()).update(record_ids)
    records.sort(key=lambda row: row["record_id"])
    if len(records) != len({row["record_id"] for row in records}):
        raise ValueError("own-canon record IDs collide")

    record_ids = {row["record_id"] for row in records}
    source_items = []
    for member in snapshot_members:
        relative = member["path"]
        attached = sorted(attachments.get(relative, set()))
        if not set(attached).issubset(record_ids):
            raise ValueError("own-canon item attachment is stale")
        if relative in by_path and attached:
            classification = "record_payload"
        elif relative == "kb/validity_events.jsonl" and attached:
            classification = "shared_record_support"
        elif relative in witness_attachments and attached:
            classification = "record_payload"
        else:
            classification = "source_auxiliary"
        source_items.append({
            "item_id": _item_id(relative),
            "relative_path": relative,
            "byte_length": member["byte_length"],
            "sha256": member["sha256"],
            "classification": classification,
            "record_ids": attached,
        })

    body = {
        "authority": SOURCE.UNIVERSE_AUTHORITY,
        "source_id": "own_canon",
        "universe_role": "own_canon",
        "snapshot": snapshot,
        "universe_definition_id": contract["id"],
        "enumeration": {
            "entire_pinned_snapshot": True,
            "source_item_accounting_complete": True,
            "source_local_record_identity_preserved": True,
            "deduplicated_before_accounting": False,
            "source_item_count": len(source_items),
            "source_record_count": len(records),
            "unresolved_source_item_count": 0,
            "unresolved_source_record_count": 0,
        },
        "source_items": source_items,
        "records": records,
    }
    document = SOURCE.seal_source_universe(
        body, artifact_root=artifact_root)
    document["_generation_summary"] = {
        "category_assertion_records": counters["categorification_record"],
        "nonterminal_assertion_records": counters["source_metadata_record"],
        "positive_validity_witness_records": len(witness_records),
    }
    # Generation-only diagnostics are not part of the released schema or ID.
    summary = document.pop("_generation_summary")
    return document, summary


def replay(document, *, repo, artifact_root, contract_path=CONTRACT_PATH):
    SOURCE.validate_source_universe(
        document, artifact_root=artifact_root)
    with tempfile.TemporaryDirectory() as fresh_root:
        reconstructed, summary = generate(
            repo, fresh_root, contract_path=contract_path)
    return reconstructed == document, summary


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=SOURCE.REPO)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--contract", default=CONTRACT_PATH)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if args.replay:
        document, _comparisons = SOURCE.load_source_universe(
            args.output, artifact_root=args.artifact_root)
        matched, summary = replay(
            document, repo=args.repo, artifact_root=args.artifact_root,
            contract_path=args.contract)
        if not matched:
            raise SystemExit("source_universe_own_canon=FAIL replay mismatch")
    else:
        document, summary = generate(
            args.repo, args.artifact_root, contract_path=args.contract)
        _write_json(args.output, document)
    print(
        "source_universe_own_canon=PASS records=%d items=%d "
        "category_assertions=%d nonterminal=%d positive_witnesses=%d" % (
            len(document["body"]["records"]),
            len(document["body"]["source_items"]),
            summary["category_assertion_records"],
            summary["nonterminal_assertion_records"],
            summary["positive_validity_witness_records"]))


if __name__ == "__main__":
    _main()
