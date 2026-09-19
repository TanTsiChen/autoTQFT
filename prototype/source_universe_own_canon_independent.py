"""Independent replay of the pre-genesis own-reference universe.

This checker imports neither the primary own-canon adapter nor the historical
KB loaders.  It independently scans the declared repository members, folds and
content-checks the validity log, reconstructs source-local record membership,
and compares every exact rank/fusion-tensor profile to the raw bytes.

The replay proves inventory and mapping authenticity only.  It does not
re-grade debug assertions, prove category validity/equivalence, or authorize a
product database.
"""

import argparse
from collections import Counter
import hashlib
import json
import os

import source_universe as SOURCE
from autotqft.evidence import exact_json as CI


DEFAULT_CONTRACT = os.path.join(
    SOURCE.REPO, "sources", "own_canon_universe_manifest_v1.json")
_DEFINITION_ID = "autotqft-pre-genesis-own-reference-universe-v1"
_NEGATIVE = {"no_categorification"}
_NONTERMINAL = {"INPUT_INCOMPLETE", "UNSUPPORTED"}


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _load(path, label, *, allow_float):
    raw = _read(path)
    return CI.loads_source_json(
        raw, label, allow_float=allow_float), raw


def _contract(path):
    value, _raw = _load(
        path, "independent own-canon contract", allow_float=False)
    expected = {
        "schema": "own-canon-source-universe-manifest@v1",
        "id": _DEFINITION_ID,
        "source_id": "own_canon",
    }
    if any(value.get(key) != wanted for key, wanted in expected.items()):
        raise ValueError("independent own-canon contract identity is stale")
    snapshot = value.get("snapshot_membership", {})
    if snapshot != {
            "object_tree": "kb/objects",
            "support_files": [
                "kb/events.jsonl",
                "kb/registry/profiles.json",
                "kb/validity_events.jsonl"],
            "validity_evidence_files": (
                "all evidence paths named by every validated append-only "
                "validity event"),
            "snapshot_identity": "autotqft-own-reference-snapshot@v1",
    }:
        raise ValueError("independent own-canon snapshot contract is stale")
    policy = value.get("scientific_policy", {})
    if not (
            policy.get("release_scope") ==
            "pre_genesis_novelty_reference_only_not_product_canon" and
            policy.get("preserve_source_membership_before_entity_resolution")
            is True and
            policy.get("deduplicate_before_accounting") is False and
            policy.get("debug_phase_assertion_is_product_admission") is False and
            policy.get("exact_comparison_basis") ==
            "integer fusion tensors and ranks only" and
            policy.get("legacy_finite_root_selector_is_promoted_to_spec_v3")
            is False and
            policy.get("source_correctness_or_category_validity_granted_by_inventory")
            is False and
            policy.get("successor_clean_product_snapshot_required_at_genesis")
            is True and
            policy.get("rank_or_multiplicity_bound") is None):
        raise ValueError("independent own-canon scientific policy is stale")
    return value


def _repo_file(repo, relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        raise ValueError("independent own-canon path is nonportable")
    direct = os.path.abspath(os.path.join(repo, *relative.split("/")))
    resolved = os.path.realpath(direct)
    root = os.path.realpath(repo)
    if (
            os.path.commonpath([root, resolved]) != root or
            direct != resolved or not os.path.isfile(resolved)):
        raise ValueError("independent own-canon member is absent or unsafe")
    return resolved


def _object_paths(repo):
    root = os.path.join(repo, "kb", "objects")
    if not os.path.isdir(root) or os.path.islink(root):
        raise ValueError("independent own-canon object root is unsafe")
    paths = []
    for directory, dirnames, filenames in os.walk(
            root, topdown=True, followlinks=False):
        dirnames.sort()
        if any(os.path.islink(os.path.join(directory, name))
               for name in dirnames):
            raise ValueError("independent object root contains a symlink")
        for filename in sorted(filenames):
            path = os.path.join(directory, filename)
            if (
                    not filename.endswith(".json") or os.path.islink(path) or
                    not os.path.isfile(path)):
                raise ValueError("independent object root has an invalid item")
            paths.append(os.path.relpath(path, repo).replace(os.sep, "/"))
    if not paths:
        raise ValueError("independent object root is empty")
    return sorted(paths)


def _event_id(body):
    return "EV-" + _digest(_canonical(body))[:24]


def _events(repo):
    path = _repo_file(repo, "kb/validity_events.jsonl")
    events = []
    for sequence, raw_line in enumerate(_read(path).splitlines(), 1):
        if not raw_line:
            raise ValueError("independent validity log contains a blank line")
        event = CI.loads_source_json(
            raw_line, "independent validity event", allow_float=False)
        required = {
            "schema", "seq", "event_id", "subject_id",
            "subject_payload_sha256", "evidence_validity", "reason_code",
            "evidence",
        }
        if (
                set(event) != required or
                event["schema"] != "kb-evidence-validity-event@v1" or
                event["seq"] != sequence or
                not isinstance(event["evidence"], list) or
                not event["evidence"]):
            raise ValueError("independent validity event shape is invalid")
        body = dict(event)
        claimed = body.pop("event_id")
        if claimed != _event_id(body):
            raise ValueError("independent validity event identity is stale")
        for reference in event["evidence"]:
            if set(reference) != {"path", "sha256", "profile", "outcome"}:
                raise ValueError("independent evidence reference is malformed")
            actual = _digest(_read(_repo_file(repo, reference["path"])))
            if actual != reference["sha256"]:
                raise ValueError("independent evidence reference hash is stale")
        events.append(event)
    return events


def _snapshot(repo, contract, paths):
    members = []
    for relative in paths:
        raw = _read(_repo_file(repo, relative))
        members.append({
            "path": relative,
            "byte_length": len(raw),
            "sha256": _digest(raw),
        })
    identity = contract["snapshot_membership"]["snapshot_identity"]
    digest = _digest(_canonical({
        "identity_algorithm": identity,
        "members": members,
    }))
    return members, {
        "identity_kind": "repository_tree_sha256",
        "identity": identity,
        "sha256": digest,
    }


def _item(relative):
    return "own_canon:item-sha256:" + _digest(
        b"autoTQFT\0own-canon-source-item@v1\0" +
        relative.encode("utf-8"))


def _record(entry_id):
    return "own_canon:kb-entry-sha256:" + _digest(
        b"autoTQFT\0own-canon-kb-entry@v1\0" +
        entry_id.encode("utf-8"))


def _witness(event_id, index):
    return "own_canon:validity-witness:%s:%d" % (event_id, index)


def _fusion(obj, label):
    if not isinstance(obj, dict):
        raise ValueError("%s lacks an exact object" % label)
    rank, labels, unit, rows = (
        obj.get("rank"), obj.get("labels"), obj.get("unit"), obj.get("N"))
    if (
            not isinstance(rank, int) or isinstance(rank, bool) or rank < 1 or
            not isinstance(labels, list) or len(labels) != rank or
            len(labels) != len(set(labels)) or
            not all(isinstance(value, str) and value for value in labels) or
            unit not in labels or not isinstance(rows, list)):
        raise ValueError("%s has malformed fusion metadata" % label)
    order = {value: index for index, value in enumerate(labels)}
    coefficients, seen = [], set()
    for row in rows:
        if (
                not isinstance(row, list) or len(row) != 4 or
                any(value not in order for value in row[:3]) or
                not isinstance(row[3], int) or isinstance(row[3], bool) or
                row[3] < 1 or tuple(row[:3]) in seen):
            raise ValueError("%s has malformed/duplicate fusion data" % label)
        seen.add(tuple(row[:3]))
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


def _entry(repo, relative):
    value, _raw = _load(
        _repo_file(repo, relative), "independent KB object",
        allow_float=True)
    schema = value.get("schema")
    if schema == "kb-entry@v1":
        obj = value.get("object")
    elif schema == "kb-entry@v2":
        payload = value.get("payload")
        if not isinstance(payload, dict):
            raise ValueError("independent v2 KB entry lacks payload")
        expected = hashlib.sha256(json.dumps(
            payload, sort_keys=True).encode()).hexdigest()
        if value.get("payload_sha256") != expected:
            raise ValueError("independent v2 KB payload hash is stale")
        obj = payload.get("object")
    else:
        raise ValueError("independent KB entry schema is unknown")
    if not (
            isinstance(value.get("id"), str) and value["id"] and
            isinstance(value.get("phase"), str) and
            isinstance(value.get("classification"), dict) and
            isinstance(value["classification"].get("type"), str)):
        raise ValueError("independent KB entry envelope is malformed")
    _fusion(obj, value["id"])
    return value, obj


def _assertions(raw_item, values):
    return sorted([
        {"raw_item_id": raw_item, "field": key, "value": str(value)}
        for key, value in values.items()
    ], key=lambda row: (row["raw_item_id"], row["field"], row["value"]))


def _diagnostics(raw_item, values):
    return [
        {"code": value, "raw_item_ids": [raw_item]}
        for value in sorted(set(values))
    ]


def _check_mapping(record, obj, artifact_root):
    mappings = record["comparison_mappings"]
    if len(mappings) != 1:
        raise ValueError("independent own-canon record has !=1 mapping")
    mapping = mappings[0]
    record_id = record["record_id"]
    expected_mapping_id = record_id + ":exact-N"
    if (
            mapping.get("mapping_id") != expected_mapping_id or
            mapping.get("mapping_kind") != "exact_necessary_invariants" or
            mapping.get("state") != "AVAILABLE"):
        raise ValueError("independent own-canon mapping semantics changed")
    artifact = mapping["artifact"]
    document, _raw = _load(
        os.path.join(artifact_root, *artifact["file"].split("/")),
        "independent own-canon invariant", allow_float=False)
    SOURCE.validate_exact_reference_invariants(document)
    expected_body = {
        "authority": SOURCE.INVARIANT_AUTHORITY,
        "source_id": "own_canon",
        "source_record_id": record_id,
        "mapping_id": expected_mapping_id,
        "invariants": _fusion(obj, record_id),
        "comparison_authority": (
            "necessary_invariants_may_prove_distinctness_but_never_equivalence"),
    }
    if document["body"] != expected_body:
        raise ValueError("independent own-canon exact-N mapping differs")


def replay(universe_path, *, repo, artifact_root,
           contract_path=DEFAULT_CONTRACT):
    repo = os.path.realpath(repo)
    artifact_root = os.path.realpath(artifact_root)
    contract = _contract(contract_path)
    universe, _comparisons = SOURCE.load_source_universe(
        universe_path, artifact_root=artifact_root)
    body = universe["body"]
    if (
            body["source_id"] != "own_canon" or
            body["universe_definition_id"] != _DEFINITION_ID):
        raise ValueError("independent own-canon universe identity changed")

    events = _events(repo)
    object_paths = _object_paths(repo)
    paths = sorted(
        object_paths + contract["snapshot_membership"]["support_files"] +
        [reference["path"] for event in events
         for reference in event["evidence"]])
    if len(paths) != len(set(paths)):
        raise ValueError("independent own-canon membership contains duplicates")
    members, snapshot = _snapshot(repo, contract, paths)
    if body["snapshot"] != snapshot:
        raise ValueError("independent own-canon snapshot digest differs")

    entries, by_path = {}, {}
    for relative in object_paths:
        entry, obj = _entry(repo, relative)
        if entry["id"] in entries:
            raise ValueError("independent own-canon entry IDs collide")
        entries[entry["id"]] = {
            "entry": entry, "object": obj, "relative": relative}
        by_path[relative] = entries[entry["id"]]

    selected = {
        entry_id: row for entry_id, row in entries.items()
        if row["entry"]["classification"]["type"] not in _NEGATIVE
    }
    record_ids = {entry_id: _record(entry_id) for entry_id in selected}
    expected_records = {}
    attachments = {}
    kind_counts = Counter()
    for entry_id in sorted(selected):
        row = selected[entry_id]
        entry = row["entry"]
        relative = row["relative"]
        raw_item = _item(relative)
        class_type = entry["classification"]["type"]
        kind = (
            "source_metadata_record" if class_type in _NONTERMINAL else
            "categorification_record")
        kind_counts[kind] += 1
        diagnostics = []
        if entry["phase"] == "debug":
            diagnostics.append("DEBUG_PHASE_ASSERTION_NOT_PRODUCT_ADMISSION")
        if entry["schema"] == "kb-entry@v1":
            diagnostics.append("LEGACY_PRESENTATION_NOT_PROMOTED_TO_SPEC_V3")
        if class_type in _NONTERMINAL:
            diagnostics.append("NONTERMINAL_KB_CLASSIFICATION")
        parent = entry.get("parent_id") or entry.get("parent")
        parents = []
        assertions = {
            "kb.classification_type": class_type,
            "kb.entry_id": entry_id,
            "kb.entry_schema": entry["schema"],
            "kb.phase": entry["phase"],
        }
        if parent:
            assertions["kb.parent_id"] = parent
            if parent in record_ids:
                parents.append(record_ids[parent])
            else:
                diagnostics.append("PARENT_ENTRY_NOT_IN_REFERENCE_CHANNEL")
        record_id = record_ids[entry_id]
        expected_records[record_id] = {
            "record_id": record_id,
            "record_kind": kind,
            "source_locator": relative,
            "raw_item_ids": [raw_item],
            "source_identity_assertions": _assertions(raw_item, assertions),
            "source_diagnostics": _diagnostics(raw_item, diagnostics),
            "parent_record_ids": sorted(parents),
            "parse_state": "OWN_CANON_PRESENT",
        }
        attachments.setdefault(relative, set()).add(record_id)

    validity_path = "kb/validity_events.jsonl"
    validity_item = _item(validity_path)
    positive_witnesses = 0
    witness_paths = set()
    for event in events:
        subject = entries.get(event["subject_id"])
        if (
                subject is None or
                subject["entry"].get("payload_sha256") !=
                event["subject_payload_sha256"]):
            raise ValueError(
                "independent validity event does not bind a KB payload")
        if not (
                event["evidence_validity"] == "INVALIDATED" and
                event["subject_id"].startswith("NOCAT:")):
            continue
        for index, reference in enumerate(event["evidence"], 1):
            if reference["outcome"] != "PROVED":
                continue
            witness_document, _raw = _load(
                _repo_file(repo, reference["path"]),
                "independent positive validity witness", allow_float=True)
            if witness_document.get("schema") not in {
                    "spec@v1", "spec@v3",
                    "fusion-category-realization@v1"}:
                raise ValueError("independent positive witness schema is unknown")
            obj = dict(witness_document)
            obj["rank"] = len(witness_document.get("labels", []))
            _fusion(obj, event["event_id"])
            record_id = _witness(event["event_id"], index)
            evidence_item = _item(reference["path"])
            expected_records[record_id] = {
                "record_id": record_id,
                "record_kind": "categorification_record",
                "source_locator": "%s#evidence-%d" % (
                    validity_path, index),
                "raw_item_ids": sorted([validity_item, evidence_item]),
                "source_identity_assertions": _assertions(validity_item, {
                    "validity.event_id": event["event_id"],
                    "validity.evidence_profile": reference["profile"],
                    "validity.subject_id": event["subject_id"],
                    "validity.witness_schema": witness_document["schema"],
                }),
                "source_diagnostics": [{
                    "code": "POSITIVE_COUNTEREXAMPLE_NOT_PRODUCT_ENTRY",
                    "raw_item_ids": [evidence_item],
                }],
                "parent_record_ids": [],
                "parse_state": "OWN_CANON_PRESENT",
            }
            expected_records[record_id]["_object"] = obj
            attachments.setdefault(validity_path, set()).add(record_id)
            attachments.setdefault(reference["path"], set()).add(record_id)
            witness_paths.add(reference["path"])
            positive_witnesses += 1

    actual_records = {row["record_id"]: row for row in body["records"]}
    if set(actual_records) != set(expected_records):
        raise ValueError("independent own-canon record membership differs")
    for record_id, expected in expected_records.items():
        obj = expected.pop("_object", None)
        actual = actual_records[record_id]
        comparison = dict(actual)
        comparison.pop("comparison_mappings")
        if comparison != expected:
            raise ValueError(
                "independent own-canon record envelope differs")
        if obj is None:
            entry_id = next(
                entry_id for entry_id, rid in record_ids.items()
                if rid == record_id)
            obj = selected[entry_id]["object"]
        _check_mapping(actual, obj, artifact_root)

    expected_items = []
    for member in members:
        relative = member["path"]
        attached = sorted(attachments.get(relative, set()))
        if relative in by_path and attached:
            classification = "record_payload"
        elif relative == validity_path and attached:
            classification = "shared_record_support"
        elif relative in witness_paths and attached:
            classification = "record_payload"
        else:
            classification = "source_auxiliary"
        expected_items.append({
            "item_id": _item(relative),
            "relative_path": relative,
            "byte_length": member["byte_length"],
            "sha256": member["sha256"],
            "classification": classification,
            "record_ids": attached,
        })
    if body["source_items"] != expected_items:
        raise ValueError("independent own-canon source-item accounting differs")
    enumeration = body["enumeration"]
    if (
            enumeration["source_item_count"] != len(expected_items) or
            enumeration["source_record_count"] != len(expected_records) or
            enumeration["unresolved_source_item_count"] != 0 or
            enumeration["unresolved_source_record_count"] != 0):
        raise ValueError("independent own-canon enumeration counts differ")
    return {
        "source_item_count": len(expected_items),
        "source_record_count": len(expected_records),
        "category_assertion_record_count": kind_counts[
            "categorification_record"],
        "nonterminal_assertion_record_count": kind_counts[
            "source_metadata_record"],
        "positive_validity_witness_record_count": positive_witnesses,
        "negative_assertion_item_count": sum(
            row["entry"]["classification"]["type"] in _NEGATIVE
            for row in entries.values()),
    }


def _main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--universe", required=True)
    parser.add_argument("--repo", default=SOURCE.REPO)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--contract", default=DEFAULT_CONTRACT)
    args = parser.parse_args()
    summary = replay(
        args.universe, repo=args.repo, artifact_root=args.artifact_root,
        contract_path=args.contract)
    print(
        "source_universe_own_canon_independent=PASS "
        "records=%d items=%d positive_witnesses=%d" % (
            summary["source_record_count"], summary["source_item_count"],
            summary["positive_validity_witness_record_count"]))


if __name__ == "__main__":
    _main()
