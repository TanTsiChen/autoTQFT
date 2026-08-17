"""Candidate Kac-native profiles for one pinned finite query projection.

The adapter inventories the exact field object retained for every observation
and each of the five Kac output fields.  It also binds the pinned query
manifest and the repository capture generator, backend, and capture schema.
Those construction links are metadata, not scientific assertions.  The
normalized transcript is replay evidence for the independent checker and is
not counted a second time as another scientific field occurrence.

This module never reads validation-derived Kac data.  It grants no source
correctness, exact-S reconstruction, category mapping/equivalence, external
error, reproduction, release, admission, writer, product, or union authority.
The finite query projection is not a Kac capability boundary.
"""

import hashlib
import os

import jsonschema

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import gen_kac_reference as KAC_CAPTURE
import source_universe as SOURCE


SEMANTIC_SCHEMA = "kac-native-claim-semantics@v1-candidate"
SEMANTIC_AUTHORITY = (
    "candidate_source_semantics_and_construction_links_only_no_source_"
    "correctness_no_exact_s_reconstruction_no_category_mapping_no_"
    "equivalence_no_external_error_no_reproduction_no_release_no_writer_no_"
    "product_no_union_authority")
PARSE_ENVELOPE_SCHEMA = "kac-native-claim-parse-envelope@v1-candidate"
ASSERTION_PAYLOAD_SCHEMA = "kac-source-assertion-payload@v1-candidate"
CONSTRUCTION_SCHEMA = "kac-source-query-construction-links@v1-candidate"
RAW_FIELD_SCHEMA = "kac-source-field-object@v1-candidate"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
SEMANTIC_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "kac_native_claim_semantics_v1_candidate.schema.json")
DEFAULT_SEMANTIC_PROFILE_PATH = os.path.join(
    _REPO, "sources", "kac_native_claim_semantics_v1_candidate.json")

_FIELDS = ("header", "display", "central_charge", "s_matrix", "fusion")
_LOGICAL_CAPTURE_PATH = "kac_source_capture.json"
_PRESENT = "SOURCE_PRESENT_PARSED"
_NON_ASSERTION_KIND = {
    "SOURCE_FIELD_ABSENT": "SOURCE_FIELD_ABSENT",
    "SOURCE_NOT_REQUESTED": "SOURCE_NOT_REQUESTED",
    "SOURCE_PARSE_UNRESOLVED": "SOURCE_PARSE_UNRESOLVED",
    "SOURCE_CALL_FAILED": "SOURCE_PARSE_UNRESOLVED",
}
_FALSE_BOUNDARIES = {
    "source_correctness_authority",
    "exact_s_reconstruction_authority",
    "category_classification_authority",
    "exact_category_mapping_authority",
    "category_equivalence_authority",
    "external_error_authority",
    "native_profile_reproduction_authority",
    "release_authority",
    "admission_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
}
_PINNED_ARTIFACT_CONTRACT = {
    "capture_backend": {
        "path": "prototype/kac_backend.py",
        "artifact_role": "pinned_capture_execution_and_raw_parser_implementation",
    },
    "capture_generator": {
        "path": "prototype/gen_kac_reference.py",
        "artifact_role": "pinned_query_capture_and_source_layer_generator",
    },
    "capture_schema": {
        "path": "prototype/schemas/kac_source_capture_v1.schema.json",
        "artifact_role": "pinned_external_source_capture_schema",
    },
    "query_manifest": {
        "path": "sources/kac_query_manifest_v2.json",
        "artifact_role": "pinned_finite_query_projection_and_data_depth_policy",
    },
}


class KacNativeClaimRejected(ValueError):
    """The Kac source, query, construction, or native profile failed closed."""


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _exact_json(raw, label):
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise KacNativeClaimRejected(label + " is not exact JSON") from exc


def _canonical_document_sha(document):
    return _sha256(CI.canonical_bytes(document))


def validate_semantic_profile(document):
    """Validate the source-specific candidate semantics without authority."""
    try:
        CI.canonical_bytes(document)
        schema = _exact_json(
            _read(SEMANTIC_SCHEMA_PATH), "Kac native semantic schema")
        jsonschema.Draft202012Validator(schema).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise KacNativeClaimRejected(
            "Kac native semantics failed their schema") from exc
    if (
            document["schema"] != SEMANTIC_SCHEMA or
            document["authority"] != SEMANTIC_AUTHORITY or
            set(document["observation_contract"]["field_order"]) !=
                set(_FIELDS) or
            document["observation_contract"]["field_order"] != list(_FIELDS)):
        raise KacNativeClaimRejected("Kac native semantic identity changed")
    boundaries = document["authority_boundaries"]
    if set(boundaries) != _FALSE_BOUNDARIES or any(boundaries.values()):
        raise KacNativeClaimRejected(
            "Kac native semantics escaped their no-authority boundary")
    pins = document["pinned_artifacts"]
    if set(pins) != set(_PINNED_ARTIFACT_CONTRACT):
        raise KacNativeClaimRejected(
            "Kac pinned construction artifact roles changed")
    for role, contract in _PINNED_ARTIFACT_CONTRACT.items():
        if any(pins[role].get(field) != value
               for field, value in contract.items()):
            raise KacNativeClaimRejected(
                "Kac semantic profile changed the " + role + " contract")
    return document


def _load_semantic_profile(path):
    raw = _read(path)
    return validate_semantic_profile(
        _exact_json(raw, "Kac native semantic profile")), raw


def _bound_artifacts(semantic):
    """Resolve only repository-relative, hash-pinned construction bytes."""
    resolved = {}
    for role, binding in semantic["pinned_artifacts"].items():
        path = os.path.join(_REPO, *binding["path"].split("/"))
        raw = _read(path)
        if _sha256(raw) != binding["sha256"]:
            raise KacNativeClaimRejected(
                "Kac pinned construction bytes changed for " + role)
        resolved[role] = raw
    return resolved


def _query_key(query):
    return (
        query["algebra_type"], query["lie_rank"], query["level"])


def _capture_record_id(manifest_id, query):
    return "KAC:%s:%s:%d:%d" % (
        manifest_id, query["algebra_type"], query["lie_rank"],
        query["level"])


def _occurrence_id(record_id):
    if not record_id.startswith("KAC:"):
        raise KacNativeClaimRejected("Kac source record ID prefix changed")
    return "kac:" + record_id.split(":", 1)[1]


def _artifact(artifacts, schema, raw, *, media_type="application/json"):
    reference = NATIVE.artifact_reference(
        schema, raw, media_type=media_type)
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise KacNativeClaimRejected(
            "one Kac native artifact identity aliases unequal bytes")
    artifacts[reference["artifact_id"]] = raw
    return reference


def _validate_registry_and_capture(
        source_registry, semantic, capture, capture_raw, query, query_raw,
        construction_raw):
    try:
        source = source_registry["sources"]["kac"]
        snapshot = source["source_capture_snapshot"]
        registered_query = source["query_manifest"]
        implementation = source["capture_implementation"]
    except (KeyError, TypeError) as exc:
        raise KacNativeClaimRejected(
            "Kac source registry binding is incomplete") from exc
    scope = semantic["source_scope"]
    if (
            source_registry.get("schema") != "sources-manifest@v3" or
            snapshot.get("schema") != scope["source_capture_schema"] or
            snapshot.get("sha256") != _sha256(capture_raw) or
            snapshot.get("document_sha256") !=
                _canonical_document_sha(capture) or
            snapshot.get("n_records") != len(capture["records"]) or
            registered_query != {
                "id": scope["query_manifest_id"],
                "schema": scope["query_manifest_schema"],
                "sha256": _sha256(query_raw),
            } or
            source.get("pristine_binary_sha256") !=
                source.get("archive_member_sha256")):
        raise KacNativeClaimRejected(
            "Kac source/capture/query registry binding changed")
    pins = semantic["pinned_artifacts"]
    for role, registry_role in (
            ("capture_backend", "backend"),
            ("capture_generator", "generator")):
        expected = pins[role]
        actual = implementation.get(registry_role)
        if actual != {
                "path": expected["path"], "sha256": expected["sha256"]}:
            raise KacNativeClaimRejected(
                "Kac registry construction binding changed for " + role)
    if (
            query.get("schema") != scope["query_manifest_schema"] or
            query.get("id") != scope["query_manifest_id"] or
            query.get("source_database") != scope["source_database"] or
            query.get("query_family") !=
                scope["query_family_source_value"] or
            query.get("capability_boundary") is not False or
            query.get("retain_every_query_point") is not True or
            query.get("admission_window", {}).get(
                "source_membership_boundary") is not False or
            query.get("admission_window", {}).get(
                "kac_capability_boundary") is not False):
        raise KacNativeClaimRejected(
            "Kac query scope or non-boundary semantics changed")
    contract = capture.get("query_contract", {})
    if (
            capture.get("schema") != scope["source_capture_schema"] or
            capture.get("source_database") != scope["source_database"] or
            contract.get("schema") != query["schema"] or
            contract.get("id") != query["id"] or
            contract.get("manifest_sha256") != _sha256(query_raw) or
            contract.get("capability_boundary") is not False or
            contract.get("source_membership_boundary") is not False):
        raise KacNativeClaimRejected(
            "Kac capture is not bound to the pinned query contract")
    if not construction_raw:
        raise KacNativeClaimRejected("Kac construction artifact closure is empty")
    return source


def _validate_query_partition(capture, query):
    points = query.get("query_points")
    if not isinstance(points, list) or not points:
        raise KacNativeClaimRejected("Kac query manifest has no explicit points")
    keys = []
    point_by_key = {}
    for index, point in enumerate(points):
        if set(point) != {
                "algebra_type", "lie_rank", "level", "selection_sources"}:
            raise KacNativeClaimRejected("Kac query point shape changed")
        key = (point["algebra_type"], point["lie_rank"], point["level"])
        keys.append(key)
        point_by_key[key] = (index, point)
    if keys != sorted(set(keys)):
        raise KacNativeClaimRejected(
            "Kac query points are duplicated or not canonical")
    records = capture.get("records")
    if not isinstance(records, list) or len(records) != len(points):
        raise KacNativeClaimRejected(
            "Kac capture does not exhaust the query projection")
    expected_ids = [
        _capture_record_id(query["id"], {
            "algebra_type": key[0], "lie_rank": key[1], "level": key[2]})
        for key in keys]
    actual_ids = [record.get("source_record_id") for record in records]
    if actual_ids != expected_ids:
        raise KacNativeClaimRejected(
            "Kac capture record order/identity differs from the query projection")
    return point_by_key


def _validate_observation(
        record, observation_key, observation, expected_binary_sha):
    if (
            observation.get("query") != record["query"] or
            observation.get("source_binary_sha256") != expected_binary_sha or
            set(observation.get("fields", {})) != set(_FIELDS)):
        raise KacNativeClaimRejected(
            "Kac observation source/query/field binding changed")
    expected_requested = (
        list(_FIELDS) if observation_key == "full_capture"
        else list(_FIELDS[:3])
        if observation_key in {"metadata_capture", "metadata_probe"}
        else None)
    requested = observation.get("requested_fields")
    if requested != expected_requested:
        raise KacNativeClaimRejected(
            "Kac requested fields differ from their observation role")
    states = [
        observation["fields"][field_name].get("state")
        for field_name in _FIELDS]
    if "SOURCE_CALL_FAILED" in states:
        if (
                any(state != "SOURCE_CALL_FAILED" for state in states) or
                observation.get("capture_status") != "SOURCE_CALL_FAILED" or
                observation.get("normalized_transcript") is not None or
                observation.get("normalized_transcript_sha256") is not None or
                any(observation["fields"][name] != {
                    "state": "SOURCE_CALL_FAILED"} for name in _FIELDS)):
            raise KacNativeClaimRejected(
                "Kac call failure is not a whole-observation state")
        return
    for field_name in _FIELDS:
        state = observation["fields"][field_name].get("state")
        if state not in {_PRESENT, *_NON_ASSERTION_KIND}:
            raise KacNativeClaimRejected("Kac source field state is unknown")
        if field_name in requested and state == "SOURCE_NOT_REQUESTED":
            raise KacNativeClaimRejected(
                "a requested Kac field is marked not requested")
        if field_name not in requested and state != "SOURCE_NOT_REQUESTED":
            raise KacNativeClaimRejected(
                "an unrequested Kac field acquired source content")


def _validate_capture_record(record, expected_binary_sha):
    if (
            record.get("source_database") != "Kac" or
            record.get("source_membership") != "RETAINED_QUERY_POINT" or
            record.get("query", {}).get("family") !=
                "single_factor_affine_wzw" or
            record.get("canonical_observation") not in
                record.get("observations", {})):
        raise KacNativeClaimRejected("Kac source record scope changed")
    for observation_key, observation in record["observations"].items():
        _validate_observation(
            record, observation_key, observation, expected_binary_sha)


def _source_item(universe, record_id):
    record_matches = [
        row for row in universe["body"]["records"]
        if row["record_id"] == record_id]
    if len(record_matches) != 1:
        raise KacNativeClaimRejected(
            "Kac universe does not contain exactly one requested record")
    record = record_matches[0]
    if record["record_kind"] != "wzw_query_record":
        raise KacNativeClaimRejected("Kac universe record kind changed")
    if len(record["raw_item_ids"]) != 1:
        raise KacNativeClaimRejected("Kac universe record support changed")
    raw_item_id = record["raw_item_ids"][0]
    item_matches = [
        row for row in universe["body"]["source_items"]
        if row["item_id"] == raw_item_id]
    if (
            len(item_matches) != 1 or
            record_id not in item_matches[0]["record_ids"]):
        raise KacNativeClaimRejected(
            "Kac universe source item is not mutually bound to its record")
    return record, item_matches[0]


def _capture_item_id():
    return "kac:item-sha256:" + _sha256(
        b"autoTQFT\0kac-source-item@v1\0" +
        _LOGICAL_CAPTURE_PATH.encode("ascii"))


def _capture_assertions(source_record, raw_item_id, binary_sha):
    query = source_record["query"]
    values = {
        "query.algebra_type": query["algebra_type"],
        "query.lie_rank": str(query["lie_rank"]),
        "query.level": str(query["level"]),
        "source_binary_sha256": binary_sha,
    }
    return [
        {"raw_item_id": raw_item_id, "field": field, "value": value}
        for field, value in sorted(values.items())]


def _validate_universe_capture_projection(
        universe, capture_records, capture_raw, binary_sha):
    """Bind every native-consumed universe field back to capture bytes."""
    item_id = _capture_item_id()
    expected_item = {
        "item_id": item_id,
        "relative_path": _LOGICAL_CAPTURE_PATH,
        "byte_length": len(capture_raw),
        "sha256": _sha256(capture_raw),
        "classification": "shared_record_support",
        "record_ids": sorted(capture_records),
    }
    if universe["body"]["source_items"] != [expected_item]:
        raise KacNativeClaimRejected(
            "Kac universe shared source item differs from the pinned capture")
    records = {row["record_id"]: row for row in universe["body"]["records"]}
    for record_id, source_record in capture_records.items():
        record = records[record_id]
        query = source_record["query"]
        locator = "%s%d_%d" % (
            query["algebra_type"], query["lie_rank"], query["level"])
        if (
                record["record_kind"] != "wzw_query_record" or
                record["source_locator"] != locator or
                record["raw_item_ids"] != [item_id] or
                record["source_identity_assertions"] !=
                    _capture_assertions(source_record, item_id, binary_sha) or
                record["parent_record_ids"] != [] or
                any(row.get("raw_item_ids") != [item_id]
                    for row in record["source_diagnostics"])):
            raise KacNativeClaimRejected(
                "Kac universe record differs from its capture projection")


def _payload(artifacts, body):
    raw = CI.canonical_bytes({"schema": ASSERTION_PAYLOAD_SCHEMA, **body})
    return _artifact(artifacts, ASSERTION_PAYLOAD_SCHEMA, raw)


def _raw_field(
        artifacts, occurrence, bindings, *, key, raw_item_id, locator, raw,
        schema=RAW_FIELD_SCHEMA):
    reference = _artifact(artifacts, schema, raw)
    return NATIVE.build_raw_field(
        occurrence, bindings, key, raw_item_id,
        NATIVE.build_field_locator(
            "source-specific-logical-key@v1", locator), reference)


def _assertion(
        occurrence, bindings, *, item_key, field, payload, rule,
        source_subject_key):
    ordering = (
        NATIVE.explicit_profiles("NOT_APPLICABLE")
        if rule["coordinate_ordering_profile"] is None else
        NATIVE.explicit_profiles(
            "DECLARED", [rule["coordinate_ordering_profile"]]))
    return NATIVE.build_assertion_item(
        occurrence, bindings, item_key,
        [field["source_field_occurrence_key"]], [field["raw_field_id"]],
        assertion_profile=rule["assertion_profile"],
        assertion_payload=payload,
        subject_level=rule["subject_level"],
        source_subject_key=source_subject_key,
        epistemic_qualifier="source-explicit-assertion@v1-candidate",
        conventions=NATIVE.explicit_profiles(
            "DECLARED", [rule["convention_profile"]]),
        units=NATIVE.explicit_profiles(
            "DECLARED", ["dimensionless-source-output@v1-candidate"]),
        coordinate_ordering=ordering,
        comparison_mode=rule["comparison_mode"])


class KacNativeClaimCandidate:
    """In-memory candidate profile and its exact, no-writer artifact closure."""

    __slots__ = ("_profile_raw", "_artifacts")

    def __init__(self, profile, artifacts):
        self._profile_raw = CI.canonical_bytes(profile)
        self._artifacts = dict(artifacts)
        NATIVE.loads_exact_profile(self._profile_raw)
        NATIVE.validate_artifact_closure(profile, self._artifacts)

    @property
    def profile(self):
        return NATIVE.loads_exact_profile(self._profile_raw)

    @property
    def profile_raw(self):
        return bytes(self._profile_raw)

    def artifact_bytes(self, artifact_id):
        try:
            return bytes(self._artifacts[artifact_id])
        except KeyError as exc:
            raise KacNativeClaimRejected("unknown Kac native artifact") from exc

    def artifact_closure(self):
        return {key: bytes(value) for key, value in self._artifacts.items()}


def _build_candidate(
        *, universe, universe_record, source_item, source_record, point_index,
        query_point, semantic, semantic_raw, semantic_schema_raw,
        construction_bytes, capture_snapshot_raw, adapter_raw, source_pin):
    record_id = source_record["source_record_id"]
    local_id = _occurrence_id(record_id)
    artifacts = {}
    snapshot_ref = _artifact(
        artifacts, "kac-source-snapshot-binding@v1-candidate",
        capture_snapshot_raw)
    record_ref = _artifact(
        artifacts, "kac-source-record@v1-candidate",
        CI.canonical_bytes(source_record))
    occurrence = NATIVE.build_source_occurrence(
        "kac", local_id,
        NATIVE.build_source_locator(
            "SOURCE_LOCAL_LOGICAL_KEY",
            "records/" + "/".join(local_id.split(":")[1:])),
        snapshot_ref, record_ref)

    construction_refs = {}
    for role, raw in construction_bytes.items():
        binding = semantic["pinned_artifacts"][role]
        construction_refs[role] = _artifact(
            artifacts, "kac-pinned-" + role.replace("_", "-") + "@v1",
            raw, media_type=(
                "application/json"
                if binding["path"].endswith(".json") else "text/plain"))
    construction_body = {
        "schema": CONSTRUCTION_SCHEMA,
        "source_record_id": record_id,
        "source_capture": {
            "schema": universe["body"]["snapshot"]["identity"],
            "sha256": universe["body"]["snapshot"]["sha256"],
        },
        "source_binary": {
            "pristine_binary_sha256": source_pin["pristine_binary_sha256"],
            "archive_member": source_pin["archive_member"],
            "archive_member_sha256": source_pin["archive_member_sha256"],
            "archive_sha256": source_pin["archive_sha256"],
        },
        "query_manifest": {
            "schema": semantic["source_scope"]["query_manifest_schema"],
            "id": semantic["source_scope"]["query_manifest_id"],
            "query_point_index": point_index,
            "query_point": query_point,
            "artifact": construction_refs["query_manifest"],
            "finite_projection_is_capability_boundary": False,
            "data_depth_is_source_membership_boundary": False,
        },
        "capture_construction": {
            role: construction_refs[role]
            for role in (
                "capture_backend", "capture_generator", "capture_schema")
        },
        "authority": {
            "source_correctness": False,
            "category_classification": False,
            "category_mapping_or_equivalence": False,
            "external_error": False,
            "release_writer_product_or_union": False,
        },
    }
    construction_raw = CI.canonical_bytes(construction_body)
    construction_ref = _artifact(
        artifacts, CONSTRUCTION_SCHEMA, construction_raw)

    field_keys = ["construction/pinned-source-query-links"]
    for observation_key in sorted(source_record["observations"]):
        field_keys.extend(
            "observations/%s/fields/%s" % (observation_key, field_name)
            for field_name in _FIELDS)
    parse_envelope = {
        "schema": PARSE_ENVELOPE_SCHEMA,
        "source_record_id": record_id,
        "source_local_occurrence_id": local_id,
        "universe_record_id": universe_record["record_id"],
        "query": source_record["query"],
        "query_point_index": point_index,
        "query_point": query_point,
        "capture_depth": source_record["capture_depth"],
        "canonical_observation": source_record["canonical_observation"],
        "observation_keys": sorted(source_record["observations"]),
        "source_field_occurrence_keys": sorted(field_keys),
        "construction_link_artifact": construction_ref,
        "transcript_is_independent_replay_evidence_not_second_occurrence": True,
        "finite_projection_is_capability_boundary": False,
    }
    bindings = {
        "parse_envelope": _artifact(
            artifacts, PARSE_ENVELOPE_SCHEMA,
            CI.canonical_bytes(parse_envelope)),
        "source_schema": _artifact(
            artifacts, SEMANTIC_SCHEMA, semantic_schema_raw),
        "source_adapter": _artifact(
            artifacts, "kac-native-claim-adapter-source@v1-candidate",
            adapter_raw, media_type="text/plain"),
        "semantic_profile": _artifact(
            artifacts, SEMANTIC_SCHEMA, semantic_raw),
    }

    raw_fields = []
    items = []
    construction_field = _raw_field(
        artifacts, occurrence, bindings,
        key="construction/pinned-source-query-links",
        raw_item_id=source_item["item_id"],
        locator="construction/pinned-source-query-links",
        raw=construction_raw, schema=CONSTRUCTION_SCHEMA)
    raw_fields.append(construction_field)
    items.append(NATIVE.build_non_assertion_item(
        occurrence, bindings, "construction:pinned-source-query-links",
        "SOURCE_METADATA_NONASSERTION",
        [construction_field["source_field_occurrence_key"]],
        [construction_field["raw_field_id"]],
        detail_profile="kac-pinned-source-query-construction-links@v1-candidate",
        evidence_artifacts=tuple(construction_refs.values())))

    field_rules = semantic["observation_contract"]["field_profiles"]
    state_rules = semantic["observation_contract"]["state_profiles"]
    for observation_key in sorted(source_record["observations"]):
        observation = source_record["observations"][observation_key]
        for field_name in _FIELDS:
            source_field = observation["fields"][field_name]
            state = source_field["state"]
            key = "observations/%s/fields/%s" % (
                observation_key, field_name)
            item_key = "observation:%s:field:%s" % (
                observation_key, field_name)
            if state == _PRESENT:
                field = _raw_field(
                    artifacts, occurrence, bindings, key=key,
                    raw_item_id=source_item["item_id"], locator=key,
                    raw=CI.canonical_bytes(source_field))
                raw_fields.append(field)
                payload = _payload(artifacts, {
                    "claim_kind": "kac_program_%s_source_output" % field_name,
                    "source_record_id": record_id,
                    "observation_key": observation_key,
                    "query": source_record["query"],
                    "source_field": source_field,
                    "source_correctness_authority_asserted": False,
                    "exact_reconstruction_authority_asserted": False,
                    "category_identity_or_equivalence_asserted": False,
                    "external_error_asserted": False,
                })
                items.append(_assertion(
                    occurrence, bindings, item_key=item_key, field=field,
                    payload=payload, rule=field_rules[field_name],
                    source_subject_key=record_id + ":" + observation_key))
                continue
            try:
                native_kind = _NON_ASSERTION_KIND[state]
                detail = state_rules[state]
            except KeyError as exc:
                raise KacNativeClaimRejected(
                    "Kac source field state lacks a typed residual") from exc
            evidence = ()
            if native_kind == "SOURCE_PARSE_UNRESOLVED":
                evidence = (record_ref,)
            items.append(NATIVE.build_non_assertion_item(
                occurrence, bindings, item_key, native_kind, [key], [],
                detail_profile=detail, evidence_artifacts=evidence))

    profile = NATIVE.build_profile(
        source_occurrence=occurrence,
        bindings=bindings,
        raw_fields=raw_fields,
        items=items,
        adapter_declared_native_item_keys=sorted(
            item["native_item_key"] for item in items),
        adapter_declared_raw_field_occurrence_keys=sorted(
            field["source_field_occurrence_key"] for field in raw_fields),
        adapter_declared_source_field_occurrence_keys=sorted(field_keys))
    return KacNativeClaimCandidate(profile, artifacts)


class KacNativeClaimSession:
    """Validate the pinned source context once and stream explicit records."""

    __slots__ = (
        "_universe", "_records", "_capture_records", "_points", "_semantic",
        "_semantic_raw", "_semantic_schema_raw", "_construction_bytes",
        "_capture_snapshot_raw", "_adapter_raw", "_source_pin")

    def __init__(
            self, universe, *, capture_path, artifact_root, source_registry,
            semantic_profile_path=DEFAULT_SEMANTIC_PROFILE_PATH):
        exact_universe = CI.loads_exact_json(CI.canonical_json(universe))
        SOURCE.validate_source_universe(
            exact_universe, artifact_root=artifact_root,
            source_registry=source_registry)
        if exact_universe["body"]["source_id"] != "kac":
            raise KacNativeClaimRejected(
                "Kac native adapter received another source universe")
        semantic, semantic_raw = _load_semantic_profile(
            semantic_profile_path)
        construction_bytes = _bound_artifacts(semantic)
        capture_raw = _read(capture_path)
        capture = _exact_json(capture_raw, "Kac source capture")
        try:
            KAC_CAPTURE._validate_source_capture(capture)
        except (KeyError, TypeError, ValueError) as exc:
            raise KacNativeClaimRejected(
                "Kac source capture failed its source-layer validator") from exc
        query_raw = construction_bytes["query_manifest"]
        query = _exact_json(query_raw, "Kac query manifest")
        source_pin = _validate_registry_and_capture(
            source_registry, semantic, capture, capture_raw, query, query_raw,
            construction_bytes)
        points = _validate_query_partition(capture, query)
        expected_binary_sha = source_pin["pristine_binary_sha256"]
        capture_records = {}
        for source_record in capture["records"]:
            _validate_capture_record(source_record, expected_binary_sha)
            record_id = source_record["source_record_id"]
            if record_id in capture_records:
                raise KacNativeClaimRejected(
                    "Kac source capture contains duplicate records")
            capture_records[record_id] = source_record
        records = {
            row["record_id"]: row
            for row in exact_universe["body"]["records"]}
        if (
                len(records) != len(exact_universe["body"]["records"]) or
                set(records) != set(capture_records)):
            raise KacNativeClaimRejected(
                "Kac source universe and capture record sets differ")
        _validate_universe_capture_projection(
            exact_universe, capture_records, capture_raw,
            expected_binary_sha)
        for record_id in records:
            _source_item(exact_universe, record_id)
        self._universe = exact_universe
        self._records = records
        self._capture_records = capture_records
        self._points = points
        self._semantic = semantic
        self._semantic_raw = semantic_raw
        self._semantic_schema_raw = _read(SEMANTIC_SCHEMA_PATH)
        self._construction_bytes = construction_bytes
        self._capture_snapshot_raw = CI.canonical_bytes(
            exact_universe["body"]["snapshot"])
        self._adapter_raw = _read(__file__)
        self._source_pin = source_pin

    def supported_record_ids(self):
        """Return this pinned finite projection, never a capability bound."""
        return tuple(sorted(self._capture_records))

    def build(self, record_id):
        try:
            source_record = self._capture_records[record_id]
            universe_record = self._records[record_id]
            point_index, query_point = self._points[
                _query_key(source_record["query"])]
        except KeyError as exc:
            raise KacNativeClaimRejected(
                "Kac native session has no requested source record") from exc
        checked_record, source_item = _source_item(self._universe, record_id)
        if checked_record != universe_record:
            raise KacNativeClaimRejected("Kac universe record index changed")
        return _build_candidate(
            universe=self._universe, universe_record=universe_record,
            source_item=source_item, source_record=source_record,
            point_index=point_index, query_point=query_point,
            semantic=self._semantic, semantic_raw=self._semantic_raw,
            semantic_schema_raw=self._semantic_schema_raw,
            construction_bytes=self._construction_bytes,
            capture_snapshot_raw=self._capture_snapshot_raw,
            adapter_raw=self._adapter_raw, source_pin=self._source_pin)

    def build_many(self, record_ids):
        if isinstance(record_ids, (str, bytes)):
            raise KacNativeClaimRejected(
                "Kac bulk record request must be an explicit sequence")
        requested = list(record_ids)
        if (
                any(not isinstance(value, str) or not value
                    for value in requested) or
                len(requested) != len(set(requested))):
            raise KacNativeClaimRejected(
                "Kac bulk record request contains invalid or duplicate IDs")
        return {record_id: self.build(record_id)
                for record_id in sorted(requested)}


def build_record_profile(
        universe, record_id, *, capture_path, artifact_root, source_registry,
        semantic_profile_path=DEFAULT_SEMANTIC_PROFILE_PATH):
    session = KacNativeClaimSession(
        universe, capture_path=capture_path, artifact_root=artifact_root,
        source_registry=source_registry,
        semantic_profile_path=semantic_profile_path)
    return session.build(record_id)


def build_record_profiles(
        universe, record_ids, *, capture_path, artifact_root, source_registry,
        semantic_profile_path=DEFAULT_SEMANTIC_PROFILE_PATH):
    session = KacNativeClaimSession(
        universe, capture_path=capture_path, artifact_root=artifact_root,
        source_registry=source_registry,
        semantic_profile_path=semantic_profile_path)
    return session.build_many(record_ids)
