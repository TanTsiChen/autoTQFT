"""Fail-closed own-canon v2 historical/novelty-reference candidate.

Every raw KB object is retained as one path-scoped occurrence.  Only the
finite classification allowlist in the candidate manifest routes an occurrence
to ``categorification_record``.  Negative, operational, nonterminal,
unclassified, and unknown tags remain typed ``source_metadata_record``
occurrences.  In particular, routing is not a category-validity, equivalence,
admission, current-view, release, migration, or product decision.

This candidate does not alter or regenerate the v1 release.  It writes only a
caller-selected derived artifact directory when explicitly invoked.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
import tempfile

import jsonschema

import db_schema as DBS
import kb_validity as VALIDITY
import source_universe as SOURCE
import theory_candidate as CANDIDATE


UNIVERSE_DEFINITION_ID = (
    "autotqft-pre-genesis-own-reference-universe-v2-candidate")
CONTRACT_PATH = os.path.join(
    SOURCE.REPO, "sources",
    "own_canon_universe_manifest_v2_candidate.json")
CONTRACT_SCHEMA_PATH = os.path.join(
    os.path.dirname(__file__), "schemas",
    "own_canon_source_universe_manifest_v2_candidate.schema.json")
KB_V1_SCHEMA_PATH = os.path.join(
    os.path.dirname(__file__), "schemas", "kb_entry.schema.json")
KB_V2_SCHEMA_PATH = os.path.join(
    os.path.dirname(__file__), "schemas", "kb_entry_v2.schema.json")

ROUTE_CATEGORY = "allowlisted_category_assertion_reference"
ROUTE_NEGATIVE = "negative_assertion_quarantine"
ROUTE_KNOWN_QUARANTINE = "known_assessment_quarantine"
ROUTE_UNKNOWN_QUARANTINE = "unknown_classification_quarantine"

DIAGNOSTIC_CATEGORY = (
    "CATEGORY_ASSERTION_REFERENCE_ONLY_NO_VALIDITY_AUTHORITY")
DIAGNOSTIC_NEGATIVE = (
    "NEGATIVE_ASSERTION_QUARANTINED_NOT_CATEGORY_RECORD")
DIAGNOSTIC_KNOWN_QUARANTINE = (
    "KNOWN_NONTERMINAL_OR_OPERATIONAL_TAG_QUARANTINED")
DIAGNOSTIC_UNKNOWN = (
    "UNKNOWN_CLASSIFICATION_TAG_QUARANTINED_FAIL_CLOSED")
DIAGNOSTIC_POSITIVE_WITNESS = (
    "POSITIVE_COUNTEREXAMPLE_REFERENCE_ONLY_NO_PRODUCT_OR_VALIDITY_AUTHORITY")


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
    contract = CANDIDATE._load_json_bytes(
        raw, "own-canon v2 candidate manifest", allow_float=False)
    schema = json.load(open(CONTRACT_SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(contract)
    if contract["id"] != UNIVERSE_DEFINITION_ID:
        raise ValueError("own-canon v2 candidate definition is stale")
    routing = contract["classification_routing"]
    groups = [
        routing["category_assertion_types"],
        routing["negative_assertion_types"],
        routing["quarantined_assessment_types"],
    ]
    if any(values != sorted(values) or len(values) != len(set(values))
           for values in groups):
        raise ValueError("own-canon v2 routing sets are not finite and canonical")
    if set(groups[0]) & set(groups[1]) or set(groups[0]) & set(groups[2]) or \
            set(groups[1]) & set(groups[2]):
        raise ValueError("own-canon v2 routing sets overlap")
    upstream = routing["upstream_braided_terminal_contract"]
    runtime_types = sorted(DBS.CURRENT_BRAIDED_TERMINAL_VERDICTS)
    if (
            upstream["contract_id"] !=
            DBS.BRAIDED_TERMINAL_ROUTING_CONTRACT_ID or
            upstream["current_braided_terminal_verdicts"] != runtime_types):
        raise ValueError(
            "own-canon v2 upstream braided routing contract drifted")
    if not set(runtime_types) <= set(groups[0]):
        raise ValueError(
            "own-canon v2 runtime terminal types are not a historical-"
            "reference subset")
    return contract, raw


def _safe_repo_file(repo, relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ValueError("own-canon v2 snapshot path is not portable")
    direct = os.path.abspath(os.path.join(repo, *relative.split("/")))
    resolved = os.path.realpath(direct)
    root = os.path.realpath(repo)
    if (
            os.path.commonpath([root, resolved]) != root or
            direct != resolved or not os.path.isfile(resolved)):
        raise ValueError(
            "own-canon v2 snapshot member is absent, symlinked, or escapes repo")
    return resolved


def _object_paths(repo, contract):
    relative_root = contract["snapshot_membership"]["object_tree"]
    root = os.path.join(repo, *relative_root.split("/"))
    if not os.path.isdir(root) or os.path.islink(root):
        raise ValueError("own-canon v2 object tree is absent or symlinked")
    paths = []
    for directory, dirnames, filenames in os.walk(
            root, topdown=True, followlinks=False):
        dirnames.sort()
        if any(os.path.islink(os.path.join(directory, name))
               for name in dirnames):
            raise ValueError("own-canon v2 object tree contains a symlink")
        for filename in sorted(filenames):
            path = os.path.join(directory, filename)
            if (
                    not filename.endswith(".json") or os.path.islink(path) or
                    not os.path.isfile(path)):
                raise ValueError(
                    "own-canon v2 object tree contains a non-JSON/nonregular item")
            paths.append(os.path.relpath(path, repo).replace(os.sep, "/"))
    if not paths:
        raise ValueError("own-canon v2 object tree is empty")
    return sorted(paths)


def _validity_events(repo):
    return VALIDITY.load_events(
        kb=os.path.join(repo, "kb"), repo=repo)


def _snapshot_paths(repo, contract, events):
    paths = set(_object_paths(repo, contract))
    paths.update(contract["snapshot_membership"]["support_files"])
    paths.update(
        reference["path"]
        for event in events for reference in event["evidence"])
    paths = sorted(paths)
    for relative in paths:
        _safe_repo_file(repo, relative)
    return paths


def _snapshot(repo, contract, paths):
    members = []
    for relative in paths:
        raw = _read(_safe_repo_file(repo, relative))
        members.append({
            "path": relative,
            "byte_length": len(raw),
            "sha256": _sha256(raw),
        })
    identity = contract["snapshot_membership"]["snapshot_identity"]
    return members, {
        "identity_kind": "repository_tree_sha256",
        "identity": identity,
        "sha256": _sha256(_canonical_bytes({
            "identity_algorithm": identity,
            "members": members,
        })),
    }


def _item_id(relative):
    return "own_canon_v2:item-sha256:" + _sha256(
        b"autoTQFT\0own-canon-source-item@v2-candidate\0" +
        relative.encode("utf-8"))


def _occurrence_record_id(relative, asserted_entry_id):
    return "own_canon_v2:kb-occurrence-sha256:" + _sha256(
        b"autoTQFT\0own-canon-kb-occurrence@v2-candidate\0" +
        relative.encode("utf-8") + b"\0" +
        asserted_entry_id.encode("utf-8"))


def _witness_record_id(event_id, evidence_index):
    return "own_canon_v2:validity-witness-sha256:" + _sha256(
        b"autoTQFT\0own-canon-validity-witness@v2-candidate\0" +
        event_id.encode("utf-8") + b"\0" +
        str(evidence_index).encode("ascii"))


def _mapping_id(record_id):
    return record_id + ":exact-N"


def _mapping_filename(record_id):
    return "mappings/own-canon-v2-%s.invariants.json" % _sha256(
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
                row[3] < 1 or tuple(row[:3]) in seen):
            raise ValueError("%s has malformed or duplicate fusion data" % label)
        seen.add(tuple(row[:3]))
        coefficients.append(list(row))
    coefficients.sort(
        key=lambda row: (order[row[0]], order[row[1]], order[row[2]]))
    return {
        "rank": rank,
        "fusion_tensor": {
            "labels": list(labels),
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


def _load_occurrences(repo, object_paths):
    validators = _entry_validators()
    rows = []
    for relative in object_paths:
        raw = _read(_safe_repo_file(repo, relative))
        entry = CANDIDATE._load_json_bytes(
            raw, "own-canon v2 KB occurrence", allow_float=True)
        validator = validators.get(entry.get("schema"))
        if validator is None:
            raise ValueError("own-canon v2 KB occurrence has an unknown schema")
        validator.validate(entry)
        class_type = entry["classification"]["type"]
        if not isinstance(class_type, str) or not class_type:
            raise ValueError("own-canon v2 classification tag is empty")
        if entry["schema"] == "kb-entry@v2":
            expected = _sha256(json.dumps(
                entry["payload"], sort_keys=True).encode())
            if entry["payload_sha256"] != expected:
                raise ValueError("own-canon v2 payload hash is stale")
            obj = entry["payload"]["object"]
        else:
            obj = entry["object"]
        _fusion_tensor(obj, entry["id"])
        rows.append({
            "relative": relative,
            "entry": entry,
            "object": obj,
            "record_id": _occurrence_record_id(relative, entry["id"]),
        })
    if len({row["record_id"] for row in rows}) != len(rows):
        raise ValueError("own-canon v2 path-scoped occurrence IDs collide")
    return rows


def _route(class_type, contract):
    routing = contract["classification_routing"]
    if class_type in routing["category_assertion_types"]:
        return ROUTE_CATEGORY, "categorification_record", DIAGNOSTIC_CATEGORY
    if class_type in routing["negative_assertion_types"]:
        return ROUTE_NEGATIVE, "source_metadata_record", DIAGNOSTIC_NEGATIVE
    if class_type in routing["quarantined_assessment_types"]:
        return (
            ROUTE_KNOWN_QUARANTINE, "source_metadata_record",
            DIAGNOSTIC_KNOWN_QUARANTINE)
    return (
        ROUTE_UNKNOWN_QUARANTINE, "source_metadata_record",
        DIAGNOSTIC_UNKNOWN)


def _assertions(raw_item_id, values):
    return sorted([
        {"raw_item_id": raw_item_id, "field": field, "value": str(value)}
        for field, value in values.items()
    ], key=lambda row: (row["raw_item_id"], row["field"], row["value"]))


def _diagnostics(raw_item_ids, codes):
    raw_item_ids = sorted(raw_item_ids)
    return sorted([
        {"code": code, "raw_item_ids": raw_item_ids}
        for code in set(codes)
    ], key=lambda row: (row["code"], tuple(row["raw_item_ids"])))


def _occurrence_records(occurrences, contract, artifact_root):
    by_asserted_id = defaultdict(list)
    for row in occurrences:
        by_asserted_id[row["entry"]["id"]].append(row["record_id"])

    records = []
    attachments = defaultdict(set)
    counts = Counter()
    for row in occurrences:
        entry = row["entry"]
        relative = row["relative"]
        record_id = row["record_id"]
        raw_item_id = _item_id(relative)
        class_type = entry["classification"]["type"]
        channel, record_kind, route_diagnostic = _route(class_type, contract)
        counts[channel] += 1
        diagnostics = [route_diagnostic]
        if entry.get("phase") == "debug":
            diagnostics.append("DEBUG_PHASE_ASSERTION_NOT_PRODUCT_ADMISSION")
        if entry["schema"] == "kb-entry@v1":
            diagnostics.append("LEGACY_PRESENTATION_NOT_PROMOTED_TO_SPEC_V3")

        parent = entry.get("parent_id") or entry.get("parent")
        parent_records = []
        assertions = {
            "kb.classification_type": class_type,
            "kb.entry_id": entry["id"],
            "kb.entry_schema": entry["schema"],
            "kb.phase": entry["phase"],
            "own_canon.v2_routing_channel": channel,
        }
        if parent:
            assertions["kb.parent_id"] = parent
            candidates = by_asserted_id.get(parent, [])
            if len(candidates) == 1 and candidates[0] != record_id:
                parent_records = candidates
            elif len(candidates) == 1:
                diagnostics.append("SELF_PARENT_ASSERTION_QUARANTINED")
            elif not candidates:
                diagnostics.append("PARENT_ENTRY_NOT_IN_REFERENCE_CHANNEL")
            else:
                diagnostics.append("AMBIGUOUS_PARENT_ENTRY_ID_NOT_LINKED")

        records.append({
            "record_id": record_id,
            "record_kind": record_kind,
            "source_locator": relative,
            "raw_item_ids": [raw_item_id],
            "source_identity_assertions": _assertions(
                raw_item_id, assertions),
            "source_diagnostics": _diagnostics(
                [raw_item_id], diagnostics),
            "parent_record_ids": sorted(parent_records),
            "parse_state": "OWN_CANON_PRESENT",
            "comparison_mappings": [
                _profile(record_id, row["object"], artifact_root)],
        })
        attachments[relative].add(record_id)
    return records, attachments, counts


def _positive_witness_object(repo, reference):
    raw = _read(_safe_repo_file(repo, reference["path"]))
    document = CANDIDATE._load_json_bytes(
        raw, "own-canon v2 positive validity witness", allow_float=True)
    if document.get("schema") in (DBS.SPEC_V1, DBS.SPEC_V3):
        DBS.validate_scalar_spec(document)
    elif document.get("schema") == DBS.FUSION_CATEGORY_REALIZATION_V1:
        DBS.validate_fusion_realization(document)
    else:
        raise ValueError("own-canon v2 positive witness schema is unsupported")
    obj = dict(document)
    obj["rank"] = len(document["labels"])
    _fusion_tensor(obj, reference["path"])
    return document, obj


def _validate_event_subjects(events, occurrences):
    by_asserted_id = defaultdict(list)
    for row in occurrences:
        by_asserted_id[row["entry"]["id"]].append(row)
    for event in events:
        candidates = by_asserted_id.get(event["subject_id"], [])
        if len(candidates) != 1:
            raise ValueError(
                "own-canon v2 validity subject is absent or occurrence-ambiguous")
        entry = candidates[0]["entry"]
        if (
                entry.get("schema") != "kb-entry@v2" or
                entry.get("payload_sha256") !=
                event["subject_payload_sha256"]):
            raise ValueError(
                "own-canon v2 validity event does not bind one exact KB payload")


def _witness_records(repo, events, artifact_root):
    records = []
    attachments = defaultdict(set)
    validity_path = "kb/validity_events.jsonl"
    validity_item_id = _item_id(validity_path)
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
            evidence_item_id = _item_id(reference["path"])
            raw_item_ids = sorted([validity_item_id, evidence_item_id])
            records.append({
                "record_id": record_id,
                "record_kind": "categorification_record",
                "source_locator": "%s#%s/evidence-%d" % (
                    validity_path, event["event_id"], index),
                "raw_item_ids": raw_item_ids,
                "source_identity_assertions": _assertions(
                    validity_item_id, {
                        "own_canon.v2_routing_channel":
                            "positive_validity_witness_reference",
                        "validity.event_id": event["event_id"],
                        "validity.evidence_profile": reference["profile"],
                        "validity.subject_id": event["subject_id"],
                        "validity.witness_schema": document["schema"],
                    }),
                "source_diagnostics": _diagnostics(
                    [evidence_item_id], [DIAGNOSTIC_POSITIVE_WITNESS]),
                "parent_record_ids": [],
                "parse_state": "OWN_CANON_PRESENT",
                "comparison_mappings": [
                    _profile(record_id, obj, artifact_root)],
            })
            attachments[validity_path].add(record_id)
            attachments[reference["path"]].add(record_id)
    return records, attachments


def generate(repo, artifact_root, contract_path=CONTRACT_PATH):
    repo = os.path.realpath(repo)
    artifact_root = os.path.realpath(artifact_root)
    os.makedirs(artifact_root, exist_ok=True)
    contract, _raw = _load_contract(contract_path)
    events = _validity_events(repo)
    paths = _snapshot_paths(repo, contract, events)
    snapshot_members, snapshot = _snapshot(repo, contract, paths)
    object_prefix = contract["snapshot_membership"]["object_tree"] + "/"
    object_paths = [
        relative for relative in paths if relative.startswith(object_prefix)]
    occurrences = _load_occurrences(repo, object_paths)
    _validate_event_subjects(events, occurrences)

    records, attachments, route_counts = _occurrence_records(
        occurrences, contract, artifact_root)
    witness_records, witness_attachments = _witness_records(
        repo, events, artifact_root)
    records.extend(witness_records)
    for relative, record_ids in witness_attachments.items():
        attachments[relative].update(record_ids)
    records.sort(key=lambda row: row["record_id"])
    if len(records) != len({row["record_id"] for row in records}):
        raise ValueError("own-canon v2 record IDs collide")

    known_record_ids = {row["record_id"] for row in records}
    source_items = []
    for member in snapshot_members:
        relative = member["path"]
        attached = sorted(attachments.get(relative, set()))
        if not set(attached).issubset(known_record_ids):
            raise ValueError("own-canon v2 item attachment is stale")
        if relative.startswith(object_prefix):
            if len(attached) != 1:
                raise ValueError(
                    "own-canon v2 did not preserve exactly one record per KB occurrence")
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
    summary = {
        "source_item_count": len(source_items),
        "source_record_count": len(records),
        "category_assertion_reference_records":
            route_counts[ROUTE_CATEGORY],
        "negative_assertion_metadata_records":
            route_counts[ROUTE_NEGATIVE],
        "known_quarantine_metadata_records":
            route_counts[ROUTE_KNOWN_QUARANTINE],
        "unknown_quarantine_metadata_records":
            route_counts[ROUTE_UNKNOWN_QUARANTINE],
        "positive_validity_witness_reference_records": len(witness_records),
    }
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
        document = SOURCE.load_source_universe(
            args.output, artifact_root=args.artifact_root)
        matched, summary = replay(
            document, repo=args.repo, artifact_root=args.artifact_root,
            contract_path=args.contract)
        if not matched:
            raise SystemExit("source_universe_own_canon_v2_candidate=FAIL")
    else:
        document, summary = generate(
            args.repo, args.artifact_root, contract_path=args.contract)
        _write_json(args.output, document)
    print(
        "source_universe_own_canon_v2_candidate=PASS records=%d items=%d "
        "category_refs=%d negative_metadata=%d known_quarantine=%d "
        "unknown_quarantine=%d positive_witness_refs=%d" % (
            summary["source_record_count"],
            summary["source_item_count"],
            summary["category_assertion_reference_records"],
            summary["negative_assertion_metadata_records"],
            summary["known_quarantine_metadata_records"],
            summary["unknown_quarantine_metadata_records"],
            summary["positive_validity_witness_reference_records"],
        ))


if __name__ == "__main__":
    _main()
