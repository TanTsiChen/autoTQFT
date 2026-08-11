"""Independent replay for the fail-closed own-canon v2 candidate.

This checker deliberately imports neither own-canon generator.  It scans the
raw repository occurrence-by-occurrence, applies a separately hard-coded
routing contract, and compares the resulting expectations with a generic
source-local universe envelope.  Its conclusions are limited to lossless
historical/novelty-reference accounting and exact necessary invariants; they
grant no category validity, equivalence, admission, release, or product
authority.
"""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os

import source_universe as SOURCE


DEFAULT_CONTRACT = os.path.join(
    SOURCE.REPO, "sources",
    "own_canon_universe_manifest_v2_candidate.json")
DEFINITION_ID = (
    "autotqft-pre-genesis-own-reference-universe-v2-candidate")
BRAIDED_TERMINAL_ROUTING_CONTRACT_ID = (
    "ring-result-v2-braided-terminal-routing@v1")
CURRENT_BRAIDED_TERMINAL_VERDICTS = frozenset({
    "MTC_pseudounitary",
    "degenerate_braided_nonunitary",
    "nondegenerate_braided_nonunitary",
    "premodular",
    "symmetric",
    "symmetric_nonunitary",
})

CATEGORY_ASSERTION_TYPES = frozenset({
    "MTC_nonunitary",
    "MTC_pseudounitary",
    "UMTC",
    "degenerate_braided_nonunitary",
    "fusion",
    "fusion_nonunitary",
    "nondegenerate_braided_nonunitary",
    "pentagon_PROVED",
    "premodular",
    "premodular_nonunitary",
    "symmetric",
    "symmetric_nonunitary",
})
NEGATIVE_ASSERTION_TYPES = frozenset({
    "DISPROVED", "no_categorification",
})
KNOWN_QUARANTINE_TYPES = frozenset({
    "ERROR",
    "GATE_FAILED",
    "INPUT_INCOMPLETE",
    "INPUT_INVALID",
    "UNCLASSIFIED",
    "UNRESOLVED",
    "UNSUPPORTED",
})

ROUTE_CATEGORY = "allowlisted_category_assertion_reference"
ROUTE_NEGATIVE = "negative_assertion_quarantine"
ROUTE_KNOWN = "known_assessment_quarantine"
ROUTE_UNKNOWN = "unknown_classification_quarantine"

DIAGNOSTIC_CATEGORY = (
    "CATEGORY_ASSERTION_REFERENCE_ONLY_NO_VALIDITY_AUTHORITY")
DIAGNOSTIC_NEGATIVE = (
    "NEGATIVE_ASSERTION_QUARANTINED_NOT_CATEGORY_RECORD")
DIAGNOSTIC_KNOWN = (
    "KNOWN_NONTERMINAL_OR_OPERATIONAL_TAG_QUARANTINED")
DIAGNOSTIC_UNKNOWN = (
    "UNKNOWN_CLASSIFICATION_TAG_QUARANTINED_FAIL_CLOSED")
DIAGNOSTIC_WITNESS = (
    "POSITIVE_COUNTEREXAMPLE_REFERENCE_ONLY_NO_PRODUCT_OR_VALIDITY_AUTHORITY")


EXPECTED_CONTRACT = {
    "schema": "own-canon-source-universe-manifest@v2-candidate",
    "id": DEFINITION_ID,
    "source_id": "own_canon",
    "snapshot_membership": {
        "object_tree": "kb/objects",
        "support_files": [
            "kb/events.jsonl",
            "kb/registry/profiles.json",
            "kb/validity_events.jsonl",
            "sources/own_canon_universe_manifest_v2_candidate.json",
        ],
        "validity_evidence_files": (
            "all evidence paths named by every validated append-only "
            "validity event"),
        "snapshot_identity": (
            "autotqft-own-reference-snapshot@v2-candidate"),
    },
    "classification_routing": {
        "upstream_braided_terminal_contract": {
            "contract_id": BRAIDED_TERMINAL_ROUTING_CONTRACT_ID,
            "current_braided_terminal_verdicts": sorted(
                CURRENT_BRAIDED_TERMINAL_VERDICTS),
        },
        "category_assertion_types": sorted(CATEGORY_ASSERTION_TYPES),
        "negative_assertion_types": sorted(NEGATIVE_ASSERTION_TYPES),
        "quarantined_assessment_types": sorted(KNOWN_QUARANTINE_TYPES),
        "unknown_classification_policy": (
            "source_metadata_record_with_"
            "UNKNOWN_CLASSIFICATION_TAG_QUARANTINED_FAIL_CLOSED"),
        "occurrence_identity": (
            "raw-relative-path-plus-asserted-entry-id-sha256@v2-candidate"),
    },
    "record_channels": {
        "category_assertions": {
            "record_kind": "categorification_record",
            "semantics": (
                "allowlisted historical source assertion only; no "
                "category-validity, equivalence, admission, current-view, "
                "or product authority"),
        },
        "negative_assertions": {
            "record_kind": "source_metadata_record",
            "semantics": (
                "negative occurrence retained and quarantined; never a "
                "known-category record"),
        },
        "quarantined_assessments": {
            "record_kind": "source_metadata_record",
            "semantics": (
                "operational, nonterminal, unclassified, and unknown "
                "occurrences retained fail-closed"),
        },
        "positive_validity_witnesses": {
            "record_kind": "categorification_record",
            "semantics": (
                "separate exact positive-reference occurrence; inventory "
                "routing itself grants no validity or product authority"),
        },
    },
    "scientific_policy": {
        "activation": "candidate-only",
        "release_scope": (
            "pre_genesis_novelty_reference_candidate_only_not_product_canon"),
        "preserve_source_membership_before_entity_resolution": True,
        "preserve_every_raw_occurrence": True,
        "deduplicate_before_accounting": False,
        "classification_routing_grants_category_validity": False,
        "classification_routing_grants_equivalence": False,
        "classification_routing_grants_product_authority": False,
        "unknown_classification_tag_fails_closed": True,
        "debug_phase_assertion_is_product_admission": False,
        "exact_comparison_basis": "integer fusion tensors and ranks only",
        "legacy_finite_root_selector_is_promoted_to_spec_v3": False,
        "successor_clean_product_snapshot_required_at_genesis": True,
        "rank_or_multiplicity_bound": None,
    },
}


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _load_bytes(raw, label, *, allow_float):
    def pairs(values):
        result = {}
        for key, value in values:
            if key in result:
                raise ValueError("%s contains a duplicate JSON key" % label)
            result[key] = value
        return result

    def forbidden(number):
        raise ValueError("%s contains a non-exact JSON number %s" % (
            label, number))

    try:
        value = json.loads(
            raw.decode("utf-8"), object_pairs_hook=pairs,
            parse_float=float if allow_float else forbidden,
            parse_constant=forbidden)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("%s is not canonical JSON input" % label) from exc
    if not isinstance(value, dict):
        raise ValueError("%s must be a JSON object" % label)
    return value


def _load(path, label, *, allow_float):
    raw = _read(path)
    return _load_bytes(raw, label, allow_float=allow_float), raw


def _contract(path):
    value, _raw = _load(
        path, "independent own-canon v2 contract", allow_float=False)
    if value != EXPECTED_CONTRACT:
        raise ValueError(
            "independent own-canon v2 routing/scientific contract changed")
    routing = value["classification_routing"]
    category = set(routing["category_assertion_types"])
    negative = set(routing["negative_assertion_types"])
    quarantine = set(routing["quarantined_assessment_types"])
    upstream = routing["upstream_braided_terminal_contract"]
    runtime = set(upstream["current_braided_terminal_verdicts"])
    if (
            upstream["contract_id"] !=
            BRAIDED_TERMINAL_ROUTING_CONTRACT_ID or
            runtime != CURRENT_BRAIDED_TERMINAL_VERDICTS or
            not runtime <= category or
            category & negative or category & quarantine or
            negative & quarantine):
        raise ValueError(
            "independent own-canon v2 routing partitions/contract drifted")
    return value


def _repo_file(repo, relative):
    if (
            not isinstance(relative, str) or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..")
                for part in relative.split("/"))):
        raise ValueError("independent own-canon v2 path is nonportable")
    direct = os.path.abspath(os.path.join(repo, *relative.split("/")))
    resolved = os.path.realpath(direct)
    root = os.path.realpath(repo)
    if (
            os.path.commonpath([root, resolved]) != root or
            direct != resolved or not os.path.isfile(resolved)):
        raise ValueError(
            "independent own-canon v2 member is absent or unsafe")
    return resolved


def _object_paths(repo):
    root = os.path.join(repo, "kb", "objects")
    if not os.path.isdir(root) or os.path.islink(root):
        raise ValueError("independent own-canon v2 object tree is unsafe")
    result = []
    for directory, dirnames, filenames in os.walk(
            root, topdown=True, followlinks=False):
        dirnames.sort()
        if any(os.path.islink(os.path.join(directory, name))
               for name in dirnames):
            raise ValueError(
                "independent own-canon v2 object tree contains a symlink")
        for filename in sorted(filenames):
            path = os.path.join(directory, filename)
            if (
                    not filename.endswith(".json") or os.path.islink(path) or
                    not os.path.isfile(path)):
                raise ValueError(
                    "independent own-canon v2 object tree has an invalid item")
            result.append(os.path.relpath(path, repo).replace(os.sep, "/"))
    if not result:
        raise ValueError("independent own-canon v2 object tree is empty")
    return sorted(result)


def _event_id(body):
    return "EV-" + _digest(_canonical(body))[:24]


def _events(repo):
    raw = _read(_repo_file(repo, "kb/validity_events.jsonl"))
    result = []
    for sequence, raw_line in enumerate(raw.splitlines(), 1):
        if not raw_line:
            raise ValueError(
                "independent own-canon v2 validity log has a blank line")
        event = _load_bytes(
            raw_line, "independent own-canon v2 validity event",
            allow_float=False)
        if set(event) != {
                "schema", "seq", "event_id", "subject_id",
                "subject_payload_sha256", "evidence_validity",
                "reason_code", "evidence"}:
            raise ValueError(
                "independent own-canon v2 validity event shape changed")
        if not (
                event["schema"] == "kb-evidence-validity-event@v1" and
                event["seq"] == sequence and
                isinstance(event["event_id"], str) and
                isinstance(event["subject_id"], str) and
                event["subject_id"] and
                isinstance(event["subject_payload_sha256"], str) and
                len(event["subject_payload_sha256"]) == 64 and
                isinstance(event["evidence_validity"], str) and
                isinstance(event["reason_code"], str) and
                isinstance(event["evidence"], list) and event["evidence"]):
            raise ValueError(
                "independent own-canon v2 validity event is malformed")
        body = dict(event)
        claimed = body.pop("event_id")
        if claimed != _event_id(body):
            raise ValueError(
                "independent own-canon v2 validity event ID is stale")
        for reference in event["evidence"]:
            if set(reference) != {"path", "sha256", "profile", "outcome"}:
                raise ValueError(
                    "independent own-canon v2 evidence reference is malformed")
            if not all(isinstance(reference[key], str) and reference[key]
                       for key in reference):
                raise ValueError(
                    "independent own-canon v2 evidence field is empty")
            raw_evidence = _read(_repo_file(repo, reference["path"]))
            if (
                    len(reference["sha256"]) != 64 or
                    reference["sha256"] != _digest(raw_evidence)):
                raise ValueError(
                    "independent own-canon v2 evidence hash is stale")
        result.append(event)
    return result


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
    return members, {
        "identity_kind": "repository_tree_sha256",
        "identity": identity,
        "sha256": _digest(_canonical({
            "identity_algorithm": identity,
            "members": members,
        })),
    }


def _item_id(relative):
    return "own_canon_v2:item-sha256:" + _digest(
        b"autoTQFT\0own-canon-source-item@v2-candidate\0" +
        relative.encode("utf-8"))


def _record_id(relative, asserted_entry_id):
    return "own_canon_v2:kb-occurrence-sha256:" + _digest(
        b"autoTQFT\0own-canon-kb-occurrence@v2-candidate\0" +
        relative.encode("utf-8") + b"\0" +
        asserted_entry_id.encode("utf-8"))


def _witness_id(event_id, index):
    return "own_canon_v2:validity-witness-sha256:" + _digest(
        b"autoTQFT\0own-canon-validity-witness@v2-candidate\0" +
        event_id.encode("utf-8") + b"\0" + str(index).encode("ascii"))


def _mapping_filename(record_id):
    return "mappings/own-canon-v2-%s.invariants.json" % _digest(
        record_id.encode("utf-8"))


def _fusion(obj, label):
    if not isinstance(obj, dict):
        raise ValueError("%s lacks an exact object" % label)
    rank = obj.get("rank")
    labels = obj.get("labels")
    unit = obj.get("unit")
    rows = obj.get("N")
    if not (
            isinstance(rank, int) and not isinstance(rank, bool) and rank >= 1 and
            isinstance(labels, list) and len(labels) == rank and
            len(labels) == len(set(labels)) and
            all(isinstance(value, str) and value for value in labels) and
            unit in labels and isinstance(rows, list)):
        raise ValueError("%s has malformed fusion metadata" % label)
    order = {value: index for index, value in enumerate(labels)}
    coefficients = []
    seen = set()
    for row in rows:
        if not (
                isinstance(row, list) and len(row) == 4 and
                all(value in order for value in row[:3]) and
                isinstance(row[3], int) and not isinstance(row[3], bool) and
                row[3] >= 1 and tuple(row[:3]) not in seen):
            raise ValueError("%s has malformed/duplicate fusion data" % label)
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


def _entry(repo, relative):
    value, _raw = _load(
        _repo_file(repo, relative), "independent own-canon v2 KB occurrence",
        allow_float=True)
    schema = value.get("schema")
    entry_id = value.get("id")
    phase = value.get("phase")
    classification = value.get("classification")
    if not (
            isinstance(entry_id, str) and entry_id and
            isinstance(classification, dict) and
            isinstance(classification.get("type"), str) and
            classification["type"]):
        raise ValueError(
            "independent own-canon v2 KB envelope is malformed")
    if schema == "kb-entry@v1":
        required = {
            "schema", "id", "phase", "object", "classification", "grades",
            "provenance"}
        if not required.issubset(value) or phase not in {"debug", "ledger"}:
            raise ValueError(
                "independent own-canon v2 legacy envelope is malformed")
        if "parent" in value and not isinstance(value["parent"], str):
            raise ValueError("independent own-canon v2 parent is malformed")
        obj = value["object"]
    elif schema == "kb-entry@v2":
        required = {
            "schema", "id", "phase", "spine_id", "classification", "grades",
            "window", "provenance", "payload", "payload_sha256"}
        payload = value.get("payload")
        if not (
                required.issubset(value) and phase in {"debug", "T", "R"} and
                isinstance(payload, dict) and
                set(payload) == {"object_schema", "object"} and
                isinstance(payload["object_schema"], str) and
                isinstance(value.get("payload_sha256"), str)):
            raise ValueError(
                "independent own-canon v2 modern envelope is malformed")
        if "parent_id" in value and not isinstance(value["parent_id"], str):
            raise ValueError("independent own-canon v2 parent is malformed")
        expected = _digest(json.dumps(
            payload, sort_keys=True).encode("utf-8"))
        if value["payload_sha256"] != expected:
            raise ValueError(
                "independent own-canon v2 payload hash is stale")
        obj = payload["object"]
    else:
        raise ValueError(
            "independent own-canon v2 KB schema is unsupported")
    _fusion(obj, entry_id)
    return {
        "entry": value,
        "object": obj,
        "relative": relative,
        "record_id": _record_id(relative, entry_id),
    }


def _route(class_type):
    if class_type in CATEGORY_ASSERTION_TYPES:
        return ROUTE_CATEGORY, "categorification_record", DIAGNOSTIC_CATEGORY
    if class_type in NEGATIVE_ASSERTION_TYPES:
        return ROUTE_NEGATIVE, "source_metadata_record", DIAGNOSTIC_NEGATIVE
    if class_type in KNOWN_QUARANTINE_TYPES:
        return ROUTE_KNOWN, "source_metadata_record", DIAGNOSTIC_KNOWN
    return ROUTE_UNKNOWN, "source_metadata_record", DIAGNOSTIC_UNKNOWN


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


def _witness_object(repo, reference):
    value, _raw = _load(
        _repo_file(repo, reference["path"]),
        "independent own-canon v2 positive witness", allow_float=True)
    if value.get("schema") not in {
            "spec@v1", "spec@v3", "fusion-category-realization@v1"}:
        raise ValueError(
            "independent own-canon v2 witness schema is unsupported")
    labels = value.get("labels")
    if not isinstance(labels, list):
        raise ValueError("independent own-canon v2 witness lacks labels")
    obj = dict(value)
    obj["rank"] = len(labels)
    _fusion(obj, reference["path"])
    return value, obj


def _check_mapping(record, obj, artifact_root):
    mappings = record["comparison_mappings"]
    record_id = record["record_id"]
    mapping_id = record_id + ":exact-N"
    if len(mappings) != 1:
        raise ValueError(
            "independent own-canon v2 record does not have one exact-N map")
    mapping = mappings[0]
    expected_file = _mapping_filename(record_id)
    if not (
            mapping.get("mapping_id") == mapping_id and
            mapping.get("mapping_kind") == "exact_necessary_invariants" and
            mapping.get("state") == "AVAILABLE" and
            mapping.get("artifact", {}).get("file") == expected_file):
        raise ValueError(
            "independent own-canon v2 mapping identity changed")
    document, _raw = _load(
        os.path.join(artifact_root, *expected_file.split("/")),
        "independent own-canon v2 exact-N mapping", allow_float=False)
    expected_body = {
        "authority": SOURCE.INVARIANT_AUTHORITY,
        "source_id": "own_canon",
        "source_record_id": record_id,
        "mapping_id": mapping_id,
        "invariants": _fusion(obj, record_id),
        "comparison_authority": (
            "necessary_invariants_may_prove_distinctness_but_never_equivalence"),
    }
    if document.get("body") != expected_body:
        raise ValueError(
            "independent own-canon v2 exact-N mapping differs from raw N")


def replay(universe_path, *, repo, artifact_root,
           contract_path=DEFAULT_CONTRACT):
    """Replay one candidate universe from raw bytes without regenerating it."""
    repo = os.path.realpath(repo)
    artifact_root = os.path.realpath(artifact_root)
    contract = _contract(contract_path)
    universe = SOURCE.load_source_universe(
        universe_path, artifact_root=artifact_root)
    body = universe["body"]
    if not (
            body["authority"] == SOURCE.UNIVERSE_AUTHORITY and
            body["source_id"] == "own_canon" and
            body["universe_role"] == "own_canon" and
            body["universe_definition_id"] == DEFINITION_ID):
        raise ValueError(
            "independent own-canon v2 universe authority/identity changed")

    events = _events(repo)
    object_paths = _object_paths(repo)
    evidence_paths = [
        reference["path"] for event in events
        for reference in event["evidence"]]
    paths = sorted(set(
        object_paths +
        contract["snapshot_membership"]["support_files"] +
        evidence_paths))
    members, expected_snapshot = _snapshot(repo, contract, paths)
    if body["snapshot"] != expected_snapshot:
        raise ValueError(
            "independent own-canon v2 snapshot differs from raw bytes")

    occurrences = [_entry(repo, relative) for relative in object_paths]
    if len({row["record_id"] for row in occurrences}) != len(occurrences):
        raise ValueError(
            "independent own-canon v2 path-scoped occurrence IDs collide")
    by_asserted_id = defaultdict(list)
    for row in occurrences:
        by_asserted_id[row["entry"]["id"]].append(row)

    expected_records = {}
    expected_objects = {}
    attachments = defaultdict(set)
    route_counts = Counter()
    for row in occurrences:
        entry = row["entry"]
        relative = row["relative"]
        raw_item_id = _item_id(relative)
        record_id = row["record_id"]
        class_type = entry["classification"]["type"]
        channel, record_kind, route_diagnostic = _route(class_type)
        route_counts[channel] += 1
        diagnostics = [route_diagnostic]
        if entry["phase"] == "debug":
            diagnostics.append("DEBUG_PHASE_ASSERTION_NOT_PRODUCT_ADMISSION")
        if entry["schema"] == "kb-entry@v1":
            diagnostics.append("LEGACY_PRESENTATION_NOT_PROMOTED_TO_SPEC_V3")

        assertions = {
            "kb.classification_type": class_type,
            "kb.entry_id": entry["id"],
            "kb.entry_schema": entry["schema"],
            "kb.phase": entry["phase"],
            "own_canon.v2_routing_channel": channel,
        }
        parent = entry.get("parent_id") or entry.get("parent")
        parent_record_ids = []
        if parent:
            assertions["kb.parent_id"] = parent
            candidates = by_asserted_id.get(parent, [])
            if len(candidates) == 1 and candidates[0]["record_id"] != record_id:
                parent_record_ids = [candidates[0]["record_id"]]
            elif len(candidates) == 1:
                diagnostics.append("SELF_PARENT_ASSERTION_QUARANTINED")
            elif not candidates:
                diagnostics.append("PARENT_ENTRY_NOT_IN_REFERENCE_CHANNEL")
            else:
                diagnostics.append("AMBIGUOUS_PARENT_ENTRY_ID_NOT_LINKED")

        expected_records[record_id] = {
            "record_id": record_id,
            "record_kind": record_kind,
            "source_locator": relative,
            "raw_item_ids": [raw_item_id],
            "source_identity_assertions": _assertions(
                raw_item_id, assertions),
            "source_diagnostics": _diagnostics(
                [raw_item_id], diagnostics),
            "parent_record_ids": sorted(parent_record_ids),
            "parse_state": "OWN_CANON_PRESENT",
        }
        expected_objects[record_id] = row["object"]
        attachments[relative].add(record_id)

    validity_path = "kb/validity_events.jsonl"
    validity_item_id = _item_id(validity_path)
    witness_paths = set()
    witness_count = 0
    for event in events:
        subjects = by_asserted_id.get(event["subject_id"], [])
        if not (
                len(subjects) == 1 and
                subjects[0]["entry"].get("schema") == "kb-entry@v2" and
                subjects[0]["entry"].get("payload_sha256") ==
                event["subject_payload_sha256"]):
            raise ValueError(
                "independent own-canon v2 validity subject is absent, "
                "ambiguous, or payload-stale")
        if not (
                event["evidence_validity"] == "INVALIDATED" and
                event["subject_id"].startswith("NOCAT:")):
            continue
        for index, reference in enumerate(event["evidence"], 1):
            if reference["outcome"] != "PROVED":
                continue
            witness, obj = _witness_object(repo, reference)
            record_id = _witness_id(event["event_id"], index)
            evidence_item_id = _item_id(reference["path"])
            expected_records[record_id] = {
                "record_id": record_id,
                "record_kind": "categorification_record",
                "source_locator": "%s#%s/evidence-%d" % (
                    validity_path, event["event_id"], index),
                "raw_item_ids": sorted([
                    validity_item_id, evidence_item_id]),
                "source_identity_assertions": _assertions(
                    validity_item_id, {
                        "own_canon.v2_routing_channel":
                            "positive_validity_witness_reference",
                        "validity.event_id": event["event_id"],
                        "validity.evidence_profile": reference["profile"],
                        "validity.subject_id": event["subject_id"],
                        "validity.witness_schema": witness["schema"],
                    }),
                "source_diagnostics": _diagnostics(
                    [evidence_item_id], [DIAGNOSTIC_WITNESS]),
                "parent_record_ids": [],
                "parse_state": "OWN_CANON_PRESENT",
            }
            expected_objects[record_id] = obj
            attachments[validity_path].add(record_id)
            attachments[reference["path"]].add(record_id)
            witness_paths.add(reference["path"])
            witness_count += 1

    actual_records = {
        record["record_id"]: record for record in body["records"]}
    if set(actual_records) != set(expected_records):
        raise ValueError(
            "independent own-canon v2 record occurrence membership differs")
    for record_id, expected in expected_records.items():
        actual = actual_records[record_id]
        envelope = dict(actual)
        envelope.pop("comparison_mappings")
        if envelope != expected:
            raise ValueError(
                "independent own-canon v2 routed record envelope differs")
        _check_mapping(actual, expected_objects[record_id], artifact_root)

    object_path_set = set(object_paths)
    expected_items = []
    for member in members:
        relative = member["path"]
        record_ids = sorted(attachments.get(relative, set()))
        if relative in object_path_set:
            if len(record_ids) != 1:
                raise ValueError(
                    "independent own-canon v2 lost/merged a raw occurrence")
            classification = "record_payload"
        elif relative == validity_path and record_ids:
            classification = "shared_record_support"
        elif relative in witness_paths and record_ids:
            classification = "record_payload"
        else:
            classification = "source_auxiliary"
        expected_items.append({
            "item_id": _item_id(relative),
            "relative_path": relative,
            "byte_length": member["byte_length"],
            "sha256": member["sha256"],
            "classification": classification,
            "record_ids": record_ids,
        })
    if body["source_items"] != expected_items:
        raise ValueError(
            "independent own-canon v2 source-item accounting differs")
    expected_enumeration = {
        "entire_pinned_snapshot": True,
        "source_item_accounting_complete": True,
        "source_local_record_identity_preserved": True,
        "deduplicated_before_accounting": False,
        "source_item_count": len(expected_items),
        "source_record_count": len(expected_records),
        "unresolved_source_item_count": 0,
        "unresolved_source_record_count": 0,
    }
    if body["enumeration"] != expected_enumeration:
        raise ValueError(
            "independent own-canon v2 enumeration statement differs")

    return {
        "source_item_count": len(expected_items),
        "source_record_count": len(expected_records),
        "category_assertion_reference_records": route_counts[ROUTE_CATEGORY],
        "negative_assertion_metadata_records": route_counts[ROUTE_NEGATIVE],
        "known_quarantine_metadata_records": route_counts[ROUTE_KNOWN],
        "unknown_quarantine_metadata_records": route_counts[ROUTE_UNKNOWN],
        "positive_validity_witness_reference_records": witness_count,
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
        "source_universe_own_canon_v2_independent=PASS "
        "records=%d items=%d category_refs=%d negative_metadata=%d "
        "known_quarantine=%d unknown_quarantine=%d witness_refs=%d" % (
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
