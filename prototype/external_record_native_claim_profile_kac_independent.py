"""Independent oracle for the candidate Kac-native claim profile.

This module does not import the primary Kac adapter, the Kac backend, the Kac
capture generator, or the Kac source-universe adapter.  It independently
parses every retained normalized transcript, checks the capture's exact query
partition and construction pins, and then checks each candidate field/item
against that independent projection.  Shared generic native-profile and
source-universe code is used only for envelope/hash validation.

Agreement is candidate replay evidence.  It is not source correctness, exact-S
reconstruction, category mapping/equivalence, an external-error decision, or
release/writer/product/union authority.
"""

import hashlib
import os
import re

import jsonschema

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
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
PRIMARY_ADAPTER_PATH = os.path.join(
    _HERE, "external_record_native_claim_profile_kac.py")

_FIELDS = ("header", "display", "central_charge", "s_matrix", "fusion")
_LOGICAL_CAPTURE_PATH = "kac_source_capture.json"
_PRESENT = "SOURCE_PRESENT_PARSED"
_ABSENT = "SOURCE_FIELD_ABSENT"
_UNRESOLVED = "SOURCE_PARSE_UNRESOLVED"
_NOT_REQUESTED = "SOURCE_NOT_REQUESTED"
_CALL_FAILED = "SOURCE_CALL_FAILED"
_NON_ASSERTION_KIND = {
    _ABSENT: _ABSENT,
    _NOT_REQUESTED: _NOT_REQUESTED,
    _UNRESOLVED: _UNRESOLVED,
    _CALL_FAILED: _UNRESOLVED,
}
_PINNED_ARTIFACT_CONTRACT = {
    "capture_backend": (
        "prototype/kac_backend.py",
        "pinned_capture_execution_and_raw_parser_implementation"),
    "capture_generator": (
        "prototype/gen_kac_reference.py",
        "pinned_query_capture_and_source_layer_generator"),
    "capture_schema": (
        "prototype/schemas/kac_source_capture_v1.schema.json",
        "pinned_external_source_capture_schema"),
    "query_manifest": (
        "sources/kac_query_manifest_v2.json",
        "pinned_finite_query_projection_and_data_depth_policy"),
}
_NORMALIZATION = (
    "PTY CRLF/CR converted to LF; blank-only pagination lines and operational "
    "CPU/memory footer removed; final LF canonicalized")

_DECIMAL = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?"
_DISPLAY = re.compile(
    r"^\s*(\d+)\s+(\([^)]*\))\s+(%s)\s+(-?\d+(?:/\d+)?)\s*$" %
    _DECIMAL)
_S_ROW = re.compile(
    r"^\s*S\((\d+),(\d+)\)\s*=\s*(%s)"
    r"(?:\s*\+\s*(%s)\s+i(?:\s+\(phase:\s*(%s)\))?)?\s*$" %
    (_DECIMAL, _DECIMAL, _DECIMAL))
_FUSION_ROW = re.compile(
    r"^\s*\((\d+)\)\s+x\s+\((\d+)\)\s*=\s*(.*?)\s*$")
_FUSION_TERM = re.compile(r"(?:(\d+)\s+x\s+)?\((\d+)\)")


class KacNativeClaimIndependentRejected(ValueError):
    """The independently replayed source/profile projection disagreed."""


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _exact_json(raw, label):
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise KacNativeClaimIndependentRejected(
            label + " is not exact JSON") from exc


def _profile(profile_or_raw):
    if isinstance(profile_or_raw, bytes):
        return NATIVE.loads_exact_profile(profile_or_raw)
    return NATIVE.validate_profile(
        CI.loads_exact_json(CI.canonical_json(profile_or_raw)))


def _artifact_bytes(artifacts, reference, label):
    try:
        raw = artifacts[reference["artifact_id"]]
    except (KeyError, TypeError) as exc:
        raise KacNativeClaimIndependentRejected(
            label + " artifact is absent") from exc
    if not isinstance(raw, bytes):
        raise KacNativeClaimIndependentRejected(label + " is not frozen bytes")
    if NATIVE.artifact_reference(
            reference["artifact_schema"], raw,
            media_type=reference["media_type"]) != reference:
        raise KacNativeClaimIndependentRejected(
            label + " artifact reference differs from its bytes")
    return raw


def _reference(schema, raw, media_type="application/json"):
    return NATIVE.artifact_reference(schema, raw, media_type=media_type)


def _validate_semantic(document, schema_raw):
    try:
        schema = _exact_json(schema_raw, "independent Kac semantic schema")
        jsonschema.Draft202012Validator(schema).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise KacNativeClaimIndependentRejected(
            "independent Kac semantics failed their schema") from exc
    if (
            document.get("schema") != SEMANTIC_SCHEMA or
            document.get("authority") != SEMANTIC_AUTHORITY or
            document["observation_contract"]["field_order"] != list(_FIELDS) or
            any(document["authority_boundaries"].values()) or
            set(document["pinned_artifacts"]) !=
                set(_PINNED_ARTIFACT_CONTRACT)):
        raise KacNativeClaimIndependentRejected(
            "independent Kac semantic authority changed")
    for role, (path, artifact_role) in _PINNED_ARTIFACT_CONTRACT.items():
        binding = document["pinned_artifacts"][role]
        if (
                binding.get("path") != path or
                binding.get("artifact_role") != artifact_role):
            raise KacNativeClaimIndependentRejected(
                "independent Kac semantic artifact contract changed")
    return document


def _section(lines, command):
    marker = "> " + command
    try:
        start = lines.index(marker) + 1
    except ValueError:
        return None
    end = next((index for index in range(start, len(lines))
                if lines[index].startswith("> ")), len(lines))
    return lines[start:end]


def _field_state(requested, seen, parsed, expected, unparsed):
    if not requested:
        return _NOT_REQUESTED
    if not seen or parsed == 0:
        return _ABSENT
    if unparsed or (expected is not None and parsed != expected):
        return _UNRESOLVED
    return _PRESENT


def _fusion_terms(text):
    parts = re.split(r"\s+\+\s+", text.strip())
    if not parts or parts == [""]:
        return None
    terms = []
    for part in parts:
        match = _FUSION_TERM.fullmatch(part.strip())
        if match is None:
            return None
        terms.append({
            "multiplicity": int(match.group(1) or "1"),
            "label": int(match.group(2)),
        })
    return terms


def _parse_transcript(transcript, include_full):
    """Independent exact parser for the retained normalized source text."""
    if not isinstance(transcript, str) or not transcript.endswith("\n"):
        raise KacNativeClaimIndependentRejected(
            "Kac normalized transcript framing changed")
    if "\r" in transcript or any(not line.strip()
                                   for line in transcript.splitlines()):
        raise KacNativeClaimIndependentRejected(
            "Kac normalized transcript contains noncanonical lines")
    lines = transcript.splitlines()
    requested = {
        "header": True,
        "display": True,
        "central_charge": True,
        "s_matrix": include_full,
        "fusion": include_full,
    }

    header_matches = [
        match for line in lines
        if (match := re.fullmatch(
            r"CFT\s+(.+?);\s+(\d+)\s+primar(?:y|ies)"
            r"(?:\s+\((\d+)\s+simple currents?\))?", line))]
    header = {"state": _ABSENT}
    rank = None
    if len(header_matches) == 1:
        match = header_matches[0]
        rank = int(match.group(2))
        header = {
            "state": _PRESENT,
            "cft_token": match.group(1),
            "n_primaries": rank,
            "n_simple_currents": (
                int(match.group(3)) if match.group(3) is not None else None),
            "raw_line": match.group(0),
        }
    elif len(header_matches) > 1:
        header = {"state": _UNRESOLVED}

    display_section = _section(lines, "Display")
    display_rows = []
    display_unparsed = []
    for line in display_section or []:
        if re.match(r"^\s*(?:L\.|Lbl\.)\s+.*\bWts\.\s*$", line):
            continue
        match = _DISPLAY.fullmatch(line)
        if match is None:
            display_unparsed.append(line)
            continue
        display_rows.append({
            "label": int(match.group(1)),
            "dynkin_label_token": match.group(2),
            "weight_decimal_token": match.group(3),
            "conformal_weight_token": match.group(4),
            "raw_line": line,
        })
    display = {
        "state": _field_state(
            True, display_section is not None, len(display_rows), rank,
            len(display_unparsed)),
        "rows": display_rows,
        "unparsed_lines": display_unparsed,
    }
    if (
            display["state"] == _PRESENT and
            [row["label"] for row in display_rows] != list(range(rank or 0))):
        display["state"] = _UNRESOLVED

    central_matches = [
        match for line in lines
        if (match := re.fullmatch(
            r"Central charge\s+(%s)" % _DECIMAL, line))]
    central = {
        "state": (
            _PRESENT if len(central_matches) == 1 else
            _ABSENT if not central_matches else _UNRESOLVED)}
    if central_matches:
        central.update({
            "token": central_matches[0].group(1),
            "raw_line": central_matches[0].group(0),
            "n_matching_lines": len(central_matches),
        })

    expected_triangle = (
        rank * (rank + 1) // 2 if rank is not None else None)
    s_section = _section(lines, "S")
    s_entries = []
    s_unparsed = []
    for line in s_section or []:
        match = _S_ROW.fullmatch(line)
        if match is None:
            s_unparsed.append(line)
            continue
        s_entries.append({
            "row": int(match.group(1)),
            "column": int(match.group(2)),
            "real_token": match.group(3),
            "imag_token": match.group(4) or "0",
            "phase_token": match.group(5),
            "raw_line": line,
        })
    s_matrix = {
        "state": _field_state(
            include_full, s_section is not None, len(s_entries),
            expected_triangle, len(s_unparsed)),
        "storage": "upper_triangle_as_printed",
        "entries": s_entries,
        "unparsed_lines": s_unparsed,
    }
    if any(
            row["row"] > row["column"] or
            (rank is not None and row["column"] >= rank)
            for row in s_entries):
        s_matrix["state"] = _UNRESOLVED

    fusion_section = _section(lines, "Fusion")
    logical = []
    fusion_unparsed = []
    for line in fusion_section or []:
        if re.match(r"^\s*\(\d+\)\s+x\s+\(\d+\)\s*=", line):
            logical.append({"text": line, "raw_lines": [line]})
        elif line.lstrip().startswith("+") and logical:
            logical[-1]["text"] += " " + line.strip()
            logical[-1]["raw_lines"].append(line)
        else:
            fusion_unparsed.append(line)
    fusion_rows = []
    for logical_row in logical:
        match = _FUSION_ROW.fullmatch(logical_row["text"])
        terms = _fusion_terms(match.group(3)) if match else None
        if match is None or terms is None:
            fusion_unparsed.extend(logical_row["raw_lines"])
            continue
        fusion_rows.append({
            "left": int(match.group(1)),
            "right": int(match.group(2)),
            "terms": terms,
            "raw_lines": logical_row["raw_lines"],
        })
    fusion = {
        "state": _field_state(
            include_full, fusion_section is not None, len(fusion_rows),
            expected_triangle, len(fusion_unparsed)),
        "storage": "commutative_pairs_as_printed",
        "rows": fusion_rows,
        "unparsed_lines": fusion_unparsed,
    }
    if any(
            row["left"] > row["right"] or
            (rank is not None and (
                row["right"] >= rank or
                any(term["label"] >= rank for term in row["terms"])))
            for row in fusion_rows):
        fusion["state"] = _UNRESOLVED

    fields = {
        "header": header,
        "display": display,
        "central_charge": central,
        "s_matrix": s_matrix,
        "fusion": fusion,
    }
    requested_states = [
        fields[name]["state"] for name, selected in requested.items()
        if selected]
    status = (
        "SOURCE_CAPTURE_COMPLETE"
        if requested_states and all(state == _PRESENT
                                    for state in requested_states) else
        "SOURCE_CAPTURE_HAS_ABSENT_FIELD"
        if _ABSENT in requested_states else _UNRESOLVED)
    return {
        "capture_status": status,
        "normalized_transcript": transcript,
        "normalized_transcript_sha256": _sha256(transcript.encode("utf-8")),
        "transcript_normalization": _NORMALIZATION,
        "requested_fields": [name for name in _FIELDS if requested[name]],
        "fields": fields,
    }


def _replay_observation(observation_key, observation, query, binary_sha):
    expected_requested = (
        list(_FIELDS) if observation_key == "full_capture"
        else list(_FIELDS[:3])
        if observation_key in {"metadata_capture", "metadata_probe"}
        else None)
    if expected_requested is None:
        raise KacNativeClaimIndependentRejected(
            "independent Kac observation role is unknown")
    transcript = observation.get("normalized_transcript")
    if transcript is None:
        expected = {
            "capture_status": _CALL_FAILED,
            "normalized_transcript": None,
            "normalized_transcript_sha256": None,
            "requested_fields": expected_requested,
            "fields": {name: {"state": _CALL_FAILED} for name in _FIELDS},
        }
    else:
        expected = _parse_transcript(
            transcript, observation_key == "full_capture")
    expected["query"] = query
    expected["source_binary_sha256"] = binary_sha
    if expected != observation:
        raise KacNativeClaimIndependentRejected(
            "independent transcript parse differs from captured fields")


def _query_key(query):
    return query["algebra_type"], query["lie_rank"], query["level"]


def _record_id(manifest_id, point):
    return "KAC:%s:%s:%d:%d" % (
        manifest_id, point["algebra_type"], point["lie_rank"],
        point["level"])


def _capture_item_id():
    return "kac:item-sha256:" + _sha256(
        b"autoTQFT\0kac-source-item@v1\0" +
        _LOGICAL_CAPTURE_PATH.encode("ascii"))


def _capture_assertions(record, item_id, binary_sha):
    query = record["query"]
    values = {
        "query.algebra_type": query["algebra_type"],
        "query.lie_rank": str(query["lie_rank"]),
        "query.level": str(query["level"]),
        "source_binary_sha256": binary_sha,
    }
    return [
        {"raw_item_id": item_id, "field": field, "value": value}
        for field, value in sorted(values.items())]


def _metadata_tokens(observation):
    fields = observation["fields"]
    return {
        "n_primaries": fields["header"].get("n_primaries"),
        "display_tokens": [
            (
                row.get("label"), row.get("dynkin_label_token"),
                row.get("weight_decimal_token"),
                row.get("conformal_weight_token"))
            for row in fields["display"].get("rows", [])],
        "central_charge_token": fields["central_charge"].get("token"),
    }


def _local_id(record_id):
    if not record_id.startswith("KAC:"):
        raise KacNativeClaimIndependentRejected("Kac record prefix changed")
    return "kac:" + record_id.split(":", 1)[1]


def _validate_context(
        universe, capture, capture_raw, query, query_raw, semantic,
        construction_bytes, source_registry):
    source = source_registry["sources"]["kac"]
    snapshot = source["source_capture_snapshot"]
    if (
            source_registry.get("schema") != "sources-manifest@v3" or
            snapshot.get("schema") != capture.get("schema") or
            snapshot.get("sha256") != _sha256(capture_raw) or
            snapshot.get("document_sha256") !=
                _sha256(CI.canonical_bytes(capture)) or
            source.get("query_manifest") != {
                "id": query.get("id"), "schema": query.get("schema"),
                "sha256": _sha256(query_raw)} or
            source.get("pristine_binary_sha256") !=
                source.get("archive_member_sha256")):
        raise KacNativeClaimIndependentRejected(
            "independent Kac registry/capture binding changed")
    scope = semantic["source_scope"]
    if (
            capture.get("schema") != scope["source_capture_schema"] or
            capture.get("source_database") != "Kac" or
            query.get("schema") != scope["query_manifest_schema"] or
            query.get("id") != scope["query_manifest_id"] or
            query.get("query_family") != scope["query_family_source_value"] or
            query.get("capability_boundary") is not False or
            query.get("retain_every_query_point") is not True or
            query.get("admission_window", {}).get(
                "source_membership_boundary") is not False or
            query.get("admission_window", {}).get(
                "kac_capability_boundary") is not False):
        raise KacNativeClaimIndependentRejected(
            "independent Kac finite-query scope changed")
    contract = capture.get("query_contract", {})
    if (
            contract.get("schema") != query["schema"] or
            contract.get("id") != query["id"] or
            contract.get("manifest_sha256") != _sha256(query_raw) or
            contract.get("capability_boundary") is not False or
            contract.get("source_membership_boundary") is not False):
        raise KacNativeClaimIndependentRejected(
            "independent Kac query/capture link changed")
    implementation = source["capture_implementation"]
    for role, registry_role in (
            ("capture_backend", "backend"),
            ("capture_generator", "generator")):
        pin = semantic["pinned_artifacts"][role]
        if implementation.get(registry_role) != {
                "path": pin["path"], "sha256": pin["sha256"]}:
            raise KacNativeClaimIndependentRejected(
                "independent Kac construction registry link changed")

    points = query.get("query_points")
    keys = [_query_key(point) for point in points]
    if keys != sorted(set(keys)):
        raise KacNativeClaimIndependentRejected(
            "independent Kac query point order/uniqueness failed")
    expected_ids = [_record_id(query["id"], point) for point in points]
    records = capture.get("records")
    if (
            not isinstance(records, list) or
            [row.get("source_record_id") for row in records] != expected_ids or
            capture.get("capture_summary", {}).get("n_records") != len(points) or
            capture.get("capture_summary", {}).get("n_query_points") !=
                len(points) or
            capture.get("capture_summary", {}).get(
                "query_projection_complete") is not True):
        raise KacNativeClaimIndependentRejected(
            "independent Kac capture does not exhaust the query points")

    binary_sha = source["pristine_binary_sha256"]
    max_primaries = query["admission_window"]["max_primaries"]
    records_by_id = {}
    point_by_key = {}
    for index, (point, record) in enumerate(zip(points, records)):
        key = _query_key(point)
        point_by_key[key] = (index, point)
        query_projection = {
            "family": query["query_family"],
            "algebra_type": point["algebra_type"],
            "lie_rank": point["lie_rank"],
            "level": point["level"],
        }
        if (
                record.get("query") != query_projection or
                record.get("source_database") != "Kac" or
                record.get("source_membership") != "RETAINED_QUERY_POINT" or
                record.get("data_depth_window") != {
                    "max_primaries": max_primaries,
                    "source_membership_boundary": False}):
            raise KacNativeClaimIndependentRejected(
                "independent Kac record/query membership link changed")
        for observation_key, observation in record.get(
                "observations", {}).items():
            _replay_observation(
                observation_key, observation, query_projection, binary_sha)
        canonical = record.get("canonical_observation")
        if canonical not in record.get("observations", {}):
            raise KacNativeClaimIndependentRejected(
                "independent Kac canonical observation is absent")
        rank_observation = record["observations"].get(
            "metadata_probe", record["observations"][canonical])
        rank = rank_observation["fields"]["header"].get("n_primaries")
        if record.get("n_primaries") != rank:
            raise KacNativeClaimIndependentRejected(
                "independent Kac record/header rank differs")
        if rank is not None and rank <= max_primaries:
            full = record["observations"].get("full_capture")
            if (
                    set(record["observations"]) != {
                        "full_capture", "metadata_probe"} or
                    canonical != "full_capture" or
                    record.get("capture_depth") !=
                        "FULL_S_AND_FUSION_REQUESTED"):
                raise KacNativeClaimIndependentRejected(
                    "independent Kac full-data selection changed")
            expected_repeat = (
                "EXACT_TOKEN_MATCH"
                if _metadata_tokens(full) == _metadata_tokens(
                    record["observations"]["metadata_probe"])
                else "REPEATED_QUERY_MISMATCH_UNRESOLVED")
            if record.get("repeat_query_consistency") != expected_repeat:
                raise KacNativeClaimIndependentRejected(
                    "independent Kac repeated-query disposition changed")
        else:
            if (
                    set(record["observations"]) != {"metadata_capture"} or
                    canonical != "metadata_capture" or
                    not record.get("capture_depth", "").startswith(
                        "METADATA_ONLY_") or
                    record.get("repeat_query_consistency") !=
                        "NOT_APPLICABLE"):
                raise KacNativeClaimIndependentRejected(
                    "independent Kac metadata-only selection changed")
        if record["source_record_id"] in records_by_id:
            raise KacNativeClaimIndependentRejected(
                "independent Kac record identity is duplicated")
        records_by_id[record["source_record_id"]] = record

    universe_records = {
        row["record_id"]: row for row in universe["body"]["records"]}
    if (
            len(universe_records) != len(universe["body"]["records"]) or
            set(universe_records) != set(records_by_id)):
        raise KacNativeClaimIndependentRejected(
            "independent Kac universe/capture partition differs")
    source_items = {row["item_id"]: row
                    for row in universe["body"]["source_items"]}
    if len(source_items) != len(universe["body"]["source_items"]):
        raise KacNativeClaimIndependentRejected(
            "independent Kac source-item identity is duplicated")
    item_id = _capture_item_id()
    expected_item = {
        "item_id": item_id,
        "relative_path": _LOGICAL_CAPTURE_PATH,
        "byte_length": len(capture_raw),
        "sha256": _sha256(capture_raw),
        "classification": "shared_record_support",
        "record_ids": sorted(records_by_id),
    }
    if universe["body"]["source_items"] != [expected_item]:
        raise KacNativeClaimIndependentRejected(
            "independent Kac shared source item differs from capture bytes")
    for record_id, row in universe_records.items():
        source_record = records_by_id[record_id]
        query_projection = source_record["query"]
        locator = "%s%d_%d" % (
            query_projection["algebra_type"],
            query_projection["lie_rank"], query_projection["level"])
        if (
                row["record_kind"] != "wzw_query_record" or
                row["source_locator"] != locator or
                row["raw_item_ids"] != [item_id] or
                row["source_identity_assertions"] != _capture_assertions(
                    source_record, item_id, binary_sha) or
                row["parent_record_ids"] != [] or
                any(diagnostic.get("raw_item_ids") != [item_id]
                    for diagnostic in row["source_diagnostics"])):
            raise KacNativeClaimIndependentRejected(
                "independent Kac universe/capture record projection changed")
        item = source_items.get(row["raw_item_ids"][0])
        if item is None or record_id not in item["record_ids"]:
            raise KacNativeClaimIndependentRejected(
                "independent Kac universe item/record link differs")
    return source, records_by_id, universe_records, source_items, point_by_key


def _construction(
        *, universe, record, point_index, query_point, source, semantic,
        construction_bytes):
    refs = {}
    for role, raw in construction_bytes.items():
        pin = semantic["pinned_artifacts"][role]
        refs[role] = _reference(
            "kac-pinned-" + role.replace("_", "-") + "@v1", raw,
            "application/json" if pin["path"].endswith(".json") else
            "text/plain")
    body = {
        "schema": CONSTRUCTION_SCHEMA,
        "source_record_id": record["source_record_id"],
        "source_capture": {
            "schema": universe["body"]["snapshot"]["identity"],
            "sha256": universe["body"]["snapshot"]["sha256"],
        },
        "source_binary": {
            "pristine_binary_sha256": source["pristine_binary_sha256"],
            "archive_member": source["archive_member"],
            "archive_member_sha256": source["archive_member_sha256"],
            "archive_sha256": source["archive_sha256"],
        },
        "query_manifest": {
            "schema": semantic["source_scope"]["query_manifest_schema"],
            "id": semantic["source_scope"]["query_manifest_id"],
            "query_point_index": point_index,
            "query_point": query_point,
            "artifact": refs["query_manifest"],
            "finite_projection_is_capability_boundary": False,
            "data_depth_is_source_membership_boundary": False,
        },
        "capture_construction": {
            role: refs[role] for role in (
                "capture_backend", "capture_generator", "capture_schema")},
        "authority": {
            "source_correctness": False,
            "category_classification": False,
            "category_mapping_or_equivalence": False,
            "external_error": False,
            "release_writer_product_or_union": False,
        },
    }
    return body, CI.canonical_bytes(body), refs


def _expected_assertion(rule, payload_ref, field, record_id, observation_key):
    ordering = (
        NATIVE.explicit_profiles("NOT_APPLICABLE")
        if rule["coordinate_ordering_profile"] is None else
        NATIVE.explicit_profiles(
            "DECLARED", [rule["coordinate_ordering_profile"]]))
    return {
        "assertion_profile": rule["assertion_profile"],
        "assertion_payload": payload_ref,
        "subject": {
            "subject_level": rule["subject_level"],
            "source_subject_key": record_id + ":" + observation_key,
        },
        "epistemic_qualifier": "source-explicit-assertion@v1-candidate",
        "conventions": NATIVE.explicit_profiles(
            "DECLARED", [rule["convention_profile"]]),
        "units": NATIVE.explicit_profiles(
            "DECLARED", ["dimensionless-source-output@v1-candidate"]),
        "coordinate_ordering": ordering,
        "comparison_mode": rule["comparison_mode"],
    }


def _replay_validated(
        profile_or_raw, artifacts, *, universe, records, universe_records,
        source_items, points, semantic, semantic_raw, semantic_schema_raw,
        construction_bytes, source, snapshot_raw, primary_adapter_raw):
    profile = _profile(profile_or_raw)
    NATIVE.validate_artifact_closure(profile, artifacts)
    body = profile["body"]
    if any(body["claim_boundaries"].values()):
        raise KacNativeClaimIndependentRejected(
            "Kac generic profile escaped its no-authority boundary")
    occurrence = body["source_occurrence"]
    if occurrence["source_id"] != "kac":
        raise KacNativeClaimIndependentRejected("Kac profile names another source")
    local_id = occurrence["source_local_occurrence_id"]
    if not local_id.startswith("kac:"):
        raise KacNativeClaimIndependentRejected("Kac occurrence ID is unscoped")
    record_id = "KAC:" + local_id.split(":", 1)[1]
    try:
        record = records[record_id]
        universe_record = universe_records[record_id]
        point_index, query_point = points[_query_key(record["query"])]
        source_item = source_items[universe_record["raw_item_ids"][0]]
    except KeyError as exc:
        raise KacNativeClaimIndependentRejected(
            "Kac profile names an unknown source occurrence") from exc
    expected_locator = NATIVE.build_source_locator(
        "SOURCE_LOCAL_LOGICAL_KEY",
        "records/" + "/".join(local_id.split(":")[1:]))
    if (
            occurrence["source_local_occurrence_id"] != _local_id(record_id) or
            occurrence["locator"] != expected_locator or
            _artifact_bytes(
                artifacts, occurrence["source_snapshot"],
                "Kac source snapshot") != snapshot_raw or
            _artifact_bytes(
                artifacts, occurrence["source_record"],
                "Kac source record") != CI.canonical_bytes(record)):
        raise KacNativeClaimIndependentRejected(
            "Kac source occurrence differs from the independent source record")

    bindings = body["bindings"]
    expected_bindings = {
        "source_schema": _reference(
            SEMANTIC_SCHEMA, semantic_schema_raw),
        "source_adapter": _reference(
            "kac-native-claim-adapter-source@v1-candidate",
            primary_adapter_raw, "text/plain"),
        "semantic_profile": _reference(SEMANTIC_SCHEMA, semantic_raw),
    }
    for role, expected in expected_bindings.items():
        if bindings[role] != expected or _artifact_bytes(
                artifacts, bindings[role], "Kac " + role) != {
                    "source_schema": semantic_schema_raw,
                    "source_adapter": primary_adapter_raw,
                    "semantic_profile": semantic_raw,
                }[role]:
            raise KacNativeClaimIndependentRejected(
                "Kac interpretation binding changed for " + role)

    construction_body, construction_raw, construction_refs = _construction(
        universe=universe, record=record, point_index=point_index,
        query_point=query_point, source=source, semantic=semantic,
        construction_bytes=construction_bytes)
    construction_ref = _reference(CONSTRUCTION_SCHEMA, construction_raw)
    field_keys = ["construction/pinned-source-query-links"]
    for observation_key in sorted(record["observations"]):
        field_keys.extend(
            "observations/%s/fields/%s" % (observation_key, field_name)
            for field_name in _FIELDS)
    parse_envelope = {
        "schema": PARSE_ENVELOPE_SCHEMA,
        "source_record_id": record_id,
        "source_local_occurrence_id": local_id,
        "universe_record_id": universe_record["record_id"],
        "query": record["query"],
        "query_point_index": point_index,
        "query_point": query_point,
        "capture_depth": record["capture_depth"],
        "canonical_observation": record["canonical_observation"],
        "observation_keys": sorted(record["observations"]),
        "source_field_occurrence_keys": sorted(field_keys),
        "construction_link_artifact": construction_ref,
        "transcript_is_independent_replay_evidence_not_second_occurrence": True,
        "finite_projection_is_capability_boundary": False,
    }
    parse_raw = CI.canonical_bytes(parse_envelope)
    expected_parse = _reference(PARSE_ENVELOPE_SCHEMA, parse_raw)
    if (
            bindings["parse_envelope"] != expected_parse or
            _artifact_bytes(
                artifacts, bindings["parse_envelope"],
                "Kac parse envelope") != parse_raw):
        raise KacNativeClaimIndependentRejected(
            "Kac per-record parse/query/construction envelope changed")

    raw_by_key = {
        row["source_field_occurrence_key"]: row
        for row in body["raw_fields"]}
    item_by_key = {row["native_item_key"]: row for row in body["items"]}
    if (
            len(raw_by_key) != len(body["raw_fields"]) or
            len(item_by_key) != len(body["items"])):
        raise KacNativeClaimIndependentRejected(
            "Kac profile contains aliased field/item keys")

    expected_raw_keys = {"construction/pinned-source-query-links"}
    expected_item_keys = {"construction:pinned-source-query-links"}
    construction_field = raw_by_key.get(
        "construction/pinned-source-query-links")
    if construction_field is None or (
            construction_field["raw_item_id"] != source_item["item_id"] or
            construction_field["field_locator"] !=
                NATIVE.build_field_locator(
                    "source-specific-logical-key@v1",
                    "construction/pinned-source-query-links") or
            construction_field["raw_field_artifact"] != construction_ref or
            _artifact_bytes(
                artifacts, construction_ref,
                "Kac construction closure") != construction_raw):
        raise KacNativeClaimIndependentRejected(
            "Kac construction metadata raw occurrence changed")
    construction_item = item_by_key.get(
        "construction:pinned-source-query-links")
    if (
            construction_item is None or
            construction_item["item_kind"] !=
                "SOURCE_METADATA_NONASSERTION" or
            construction_item["source_field_occurrence_keys"] != [
                "construction/pinned-source-query-links"] or
            construction_item["raw_field_ids"] != [
                construction_field["raw_field_id"]] or
            construction_item["non_assertion"] != {
                "state": "SOURCE_METADATA_NONASSERTION",
                "detail_profile": (
                    "kac-pinned-source-query-construction-links@v1-candidate"),
                "evidence_artifacts": sorted(
                    construction_refs.values(),
                    key=lambda reference: reference["artifact_id"]),
            }):
        raise KacNativeClaimIndependentRejected(
            "Kac construction metadata item changed")
    for role, reference in construction_refs.items():
        if (_artifact_bytes(
                artifacts, reference, "Kac construction " + role) !=
                construction_bytes[role]):
            raise KacNativeClaimIndependentRejected(
                "Kac construction evidence bytes changed")

    rules = semantic["observation_contract"]["field_profiles"]
    state_rules = semantic["observation_contract"]["state_profiles"]
    assertion_count = 0
    non_assertion_count = 1
    for observation_key in sorted(record["observations"]):
        observation = record["observations"][observation_key]
        for field_name in _FIELDS:
            source_field = observation["fields"][field_name]
            state = source_field["state"]
            field_key = "observations/%s/fields/%s" % (
                observation_key, field_name)
            item_key = "observation:%s:field:%s" % (
                observation_key, field_name)
            expected_item_keys.add(item_key)
            item = item_by_key.get(item_key)
            if item is None or item["source_field_occurrence_keys"] != [field_key]:
                raise KacNativeClaimIndependentRejected(
                    "Kac source field has no unique native item")
            if state == _PRESENT:
                assertion_count += 1
                expected_raw_keys.add(field_key)
                field = raw_by_key.get(field_key)
                raw = CI.canonical_bytes(source_field)
                raw_ref = _reference(RAW_FIELD_SCHEMA, raw)
                if (
                        field is None or
                        field["raw_item_id"] != source_item["item_id"] or
                        field["field_locator"] != NATIVE.build_field_locator(
                            "source-specific-logical-key@v1", field_key) or
                        field["raw_field_artifact"] != raw_ref or
                        _artifact_bytes(
                            artifacts, raw_ref,
                            "Kac source field") != raw or
                        item["item_kind"] != "SCIENTIFIC_ASSERTION" or
                        item["raw_field_ids"] != [field["raw_field_id"]]):
                    raise KacNativeClaimIndependentRejected(
                        "Kac present source field binding changed")
                payload_raw = CI.canonical_bytes({
                    "schema": ASSERTION_PAYLOAD_SCHEMA,
                    "claim_kind": "kac_program_%s_source_output" % field_name,
                    "source_record_id": record_id,
                    "observation_key": observation_key,
                    "query": record["query"],
                    "source_field": source_field,
                    "source_correctness_authority_asserted": False,
                    "exact_reconstruction_authority_asserted": False,
                    "category_identity_or_equivalence_asserted": False,
                    "external_error_asserted": False,
                })
                payload_ref = _reference(
                    ASSERTION_PAYLOAD_SCHEMA, payload_raw)
                if (
                        item["assertion"] != _expected_assertion(
                            rules[field_name], payload_ref, field, record_id,
                            observation_key) or
                        _artifact_bytes(
                            artifacts, payload_ref,
                            "Kac assertion payload") != payload_raw):
                    raise KacNativeClaimIndependentRejected(
                        "Kac source assertion semantics changed")
                continue
            non_assertion_count += 1
            try:
                native_kind = _NON_ASSERTION_KIND[state]
                detail = state_rules[state]
            except KeyError as exc:
                raise KacNativeClaimIndependentRejected(
                    "Kac source field state lacks a typed residual") from exc
            evidence = (
                [occurrence["source_record"]]
                if native_kind == _UNRESOLVED else [])
            if (
                    item["item_kind"] != native_kind or
                    item["raw_field_ids"] or
                    item["non_assertion"] != {
                        "state": native_kind,
                        "detail_profile": detail,
                        "evidence_artifacts": evidence,
                    }):
                raise KacNativeClaimIndependentRejected(
                    "Kac absent/unrequested/unresolved field state changed")

    if set(raw_by_key) != expected_raw_keys or set(item_by_key) != expected_item_keys:
        raise KacNativeClaimIndependentRejected(
            "Kac raw occurrence/item partition has omissions or additions")
    references = [
        raw_id for item in body["items"] for raw_id in item["raw_field_ids"]]
    raw_ids = [field["raw_field_id"] for field in body["raw_fields"]]
    if sorted(references) != sorted(raw_ids) or len(references) != len(set(references)):
        raise KacNativeClaimIndependentRejected(
            "Kac raw occurrences are not assigned exactly once")
    return {
        "source_id": "kac",
        "source_record_id": record_id,
        "capture_depth": record["capture_depth"],
        "observation_count": len(record["observations"]),
        "observation_field_occurrence_count": (
            len(record["observations"]) * len(_FIELDS)),
        "construction_metadata_occurrence_count": 1,
        "native_item_count": len(item_by_key),
        "raw_field_count": len(raw_ids),
        "assertion_count": assertion_count,
        "non_assertion_count": non_assertion_count,
        "all_source_field_occurrences_accounted_once": True,
        "all_present_raw_occurrences_assigned_once": True,
        "finite_projection_is_capability_boundary": False,
        "source_correctness_authority_granted": False,
        "exact_s_reconstruction_authority_granted": False,
        "category_mapping_or_equivalence_authority_granted": False,
        "external_error_authority_granted": False,
        "native_profile_reproduction_authority_granted": False,
        "release_authority_granted": False,
        "writer_authority_granted": False,
        "product_authority_granted": False,
        "external_union_authority_granted": False,
    }


class KacNativeClaimReplaySession:
    """Validate the exact Kac source context once, then stream replays."""

    __slots__ = (
        "_universe", "_records", "_universe_records", "_source_items",
        "_points", "_semantic", "_semantic_raw", "_semantic_schema_raw",
        "_construction_bytes", "_source", "_snapshot_raw",
        "_primary_adapter_raw")

    def __init__(
            self, universe, *, capture_path, artifact_root, source_registry,
            semantic_profile_path=DEFAULT_SEMANTIC_PROFILE_PATH):
        exact_universe = CI.loads_exact_json(CI.canonical_json(universe))
        SOURCE.validate_source_universe(
            exact_universe, artifact_root=artifact_root,
            source_registry=source_registry)
        if exact_universe["body"]["source_id"] != "kac":
            raise KacNativeClaimIndependentRejected(
                "independent Kac replay received another source universe")
        semantic_schema_raw = _read(SEMANTIC_SCHEMA_PATH)
        semantic_raw = _read(semantic_profile_path)
        semantic = _validate_semantic(
            _exact_json(semantic_raw, "independent Kac semantic profile"),
            semantic_schema_raw)
        construction_bytes = {}
        for role, binding in semantic["pinned_artifacts"].items():
            raw = _read(os.path.join(_REPO, *binding["path"].split("/")))
            if _sha256(raw) != binding["sha256"]:
                raise KacNativeClaimIndependentRejected(
                    "independent Kac construction pin changed for " + role)
            construction_bytes[role] = raw
        capture_raw = _read(capture_path)
        capture = _exact_json(capture_raw, "independent Kac source capture")
        query_raw = construction_bytes["query_manifest"]
        query = _exact_json(query_raw, "independent Kac query manifest")
        (source, records, universe_records, source_items,
         points) = _validate_context(
            exact_universe, capture, capture_raw, query, query_raw, semantic,
            construction_bytes, source_registry)
        self._universe = exact_universe
        self._records = records
        self._universe_records = universe_records
        self._source_items = source_items
        self._points = points
        self._semantic = semantic
        self._semantic_raw = semantic_raw
        self._semantic_schema_raw = semantic_schema_raw
        self._construction_bytes = construction_bytes
        self._source = source
        self._snapshot_raw = CI.canonical_bytes(
            exact_universe["body"]["snapshot"])
        self._primary_adapter_raw = _read(PRIMARY_ADAPTER_PATH)

    def replay(self, profile_or_raw, artifacts):
        return _replay_validated(
            profile_or_raw, artifacts, universe=self._universe,
            records=self._records, universe_records=self._universe_records,
            source_items=self._source_items, points=self._points,
            semantic=self._semantic, semantic_raw=self._semantic_raw,
            semantic_schema_raw=self._semantic_schema_raw,
            construction_bytes=self._construction_bytes,
            source=self._source, snapshot_raw=self._snapshot_raw,
            primary_adapter_raw=self._primary_adapter_raw)


def replay(
        profile_or_raw, artifacts, *, universe, capture_path, artifact_root,
        source_registry,
        semantic_profile_path=DEFAULT_SEMANTIC_PROFILE_PATH):
    session = KacNativeClaimReplaySession(
        universe, capture_path=capture_path, artifact_root=artifact_root,
        source_registry=source_registry,
        semantic_profile_path=semantic_profile_path)
    return session.replay(profile_or_raw, artifacts)
