"""Independent replay oracle for the GHY successor native-claim adapter.

This module deliberately does not import the primary GHY adapter.  It rebuilds
the 677-row successor projection from the pinned universe and two configured
captures with separate anchor and std parsers, then checks every declared raw
field and native item against an independently enumerated source occurrence.
It also binds the exact primary adapter file as data.  Passing replay grants no
category, mapping, equivalence, source-correctness, external-error, writer, or
product authority.
"""

from collections import Counter
from fractions import Fraction
import hashlib
import os
import re

import jsonschema

import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import ghy_current_semantic_support_capture as SUPPORT_CAPTURE
import ghy_online_capture as LEGACY_CAPTURE
import source_universe as SOURCE


SEMANTIC_SCHEMA = "ghy-native-claim-semantics@v1-candidate"
PROJECTION_SCHEMA = "ghy-native-successor-projection@v1-candidate"
PARSE_ENVELOPE_SCHEMA = "ghy-native-claim-parse-envelope@v1-candidate"
PAYLOAD_SCHEMA = "ghy-source-assertion-payload@v1-candidate"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
SEMANTIC_PROFILE_PATH = os.path.join(
    _REPO, "sources", "ghy_native_claim_semantics_v1_candidate.json")
SEMANTIC_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_native_claim_semantics_v1_candidate.schema.json")
PROJECTION_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_native_successor_projection_v1_candidate.schema.json")
PRIMARY_ADAPTER_PATH = os.path.join(
    _HERE, "external_record_native_claim_profile_ghy.py")
LEGACY_SEMANTIC_SCHEMA = "ghy-legacy-native-claim-semantics@v1-candidate"
LEGACY_PROJECTION_SCHEMA = "ghy-native-legacy-successor-projection@v1-candidate"
LEGACY_ADAPTER_CONTRACT_SCHEMA = (
    "ghy-legacy-native-adapter-contract@v1-candidate")
CURRENT_ADAPTER_CONTRACT_SCHEMA = (
    "ghy-current-support-adapter-contract@v1-candidate")
LEGACY_SEMANTIC_PROFILE_PATH = os.path.join(
    _REPO, "sources", "ghy_legacy_native_claim_semantics_v1_candidate.json")
LEGACY_SEMANTIC_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_legacy_native_claim_semantics_v1_candidate.schema.json")
LEGACY_ADAPTER_CONTRACT_PATH = os.path.join(
    _REPO, "sources", "ghy_legacy_native_adapter_contract_v1_candidate.json")
CURRENT_ADAPTER_CONTRACT_PATH = os.path.join(
    _REPO, "sources", "ghy_current_support_adapter_contract_v1_candidate.json")

_PROJECTION_AUTHORITY = (
    "candidate_lossless_ghy_successor_projection_no_historical_enrichment_"
    "no_source_correctness_no_mapping_no_equivalence_no_external_error_no_"
    "writer_no_product")
_SEMANTIC_AUTHORITY = (
    "candidate_ghy_source_semantics_no_historical_enrichment_no_category_"
    "reference_no_novelty_no_mapping_no_equivalence_no_external_error_no_"
    "writer_no_product")
_LEGACY_PROJECTION_AUTHORITY = (
    "candidate_lossless_ghy_legacy_successor_projection_no_current_support_"
    "no_source_correctness_no_mapping_no_equivalence_no_external_error_no_"
    "writer_no_product")
_LEGACY_SEMANTIC_AUTHORITY = (
    "candidate_ghy_legacy_source_semantics_no_historical_enrichment_no_"
    "category_reference_no_novelty_no_mapping_no_equivalence_no_external_"
    "error_no_writer_no_product")
_WZW = re.compile(r"^km[A-G][0-9]+_[0-9]+$")
_EXPECTED_TOP = (
    "id", "name", "conjugate", "central_charge", "discriminant",
    "group", "simple", "simpleorbits", "properties", "modular",
    "fusion", "genera", "references", "source", "note")
_METADATA_TOP = {"name", "references", "source"}
_DEFINED_VOA_PROPERTIES = {
    "unitary": (
        "source_reports_a_real_form_with_positive_definite_invariant_"
        "bilinear_form"),
    "self-conjugate": "source_reports_equals_to_conjugate_mtc",
}
_INTEGER = re.compile(r"^[+-]?[0-9]+$")
_RATIONAL = re.compile(r"^[+-]?[0-9]+/[0-9]+$")
_DECIMAL = re.compile(
    r"^[+-]?(?:[0-9]+\.[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?$")
_EXPRESSION_CHARS = re.compile(r"^[A-Za-z0-9_#&+*/^(),\[\] \t-]+$")
_ROOT_FORM = re.compile(
    r"Root\[[+\-0-9*#^ \t]+&\s*,\s*[1-9][0-9]*\s*,\s*0\s*\]")


class GHYIndependentReplayRejected(ValueError):
    """Independent source replay disagreed with the candidate profile."""


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _json(raw, label):
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise GHYIndependentReplayRejected(label + " is not exact JSON") from exc


def _body_bytes(root, binding):
    relative = binding["file"]
    root = os.path.realpath(root)
    target = os.path.realpath(os.path.join(root, *relative.split("/")))
    if os.path.commonpath([root, target]) != root or not os.path.isfile(target):
        raise GHYIndependentReplayRejected("bound source body is unavailable")
    raw = _read(target)
    if binding != {
            "file": relative, "byte_length": len(raw), "sha256": _sha(raw)}:
        raise GHYIndependentReplayRejected("bound source body changed")
    return raw


def _anchor_stream(raw):
    """Scan exact anchor slices without HTMLParser or the primary regex."""
    lower = raw.lower()
    cursor = 0
    while True:
        start = lower.find(b"<a", cursor)
        if start < 0:
            return
        boundary = lower[start + 2:start + 3]
        if boundary and boundary not in b" \t\r\n>":
            cursor = start + 2
            continue
        opening_end = lower.find(b">", start + 2)
        if opening_end < 0:
            return
        closing_start = lower.find(b"</a", opening_end + 1)
        if closing_start < 0:
            return
        closing_end = lower.find(b">", closing_start + 3)
        if closing_end < 0:
            return
        opening = raw[start:opening_end + 1]
        href = re.search(
            rb"\bhref\s*=\s*(?:\"([^\"]+)\"|'([^']+)'|([^\s>]+))",
            opening, flags=re.IGNORECASE)
        if href:
            value = next(group for group in href.groups() if group is not None)
            yield value, raw[start:closing_end + 1]
        cursor = closing_end + 1


def _anchors_for(raw, locator):
    target = locator.encode("utf-8") + b".html"
    return [snippet for href, snippet in _anchor_stream(raw) if href == target]


def _anchor_occurrences_for(raw, locator):
    result = []
    cursor = 0
    for snippet in _anchors_for(raw, locator):
        start = raw.find(snippet, cursor)
        if start < 0:
            raise GHYIndependentReplayRejected("anchor offset is unresolved")
        end = start + len(snippet)
        line_start = raw.rfind(b"\n", 0, start) + 1
        newline = raw.find(b"\n", end)
        line_end = len(raw) if newline < 0 else newline + 1
        result.append((snippet, raw[line_start:line_end]))
        cursor = end
    return result


def _total_locators(raw):
    result = []
    for href, _snippet in _anchor_stream(raw):
        match = re.fullmatch(rb"([A-Za-z0-9_.+^-]+)\.html", href)
        if match:
            result.append(match.group(1).decode("ascii"))
    if not result or len(result) != len(set(result)):
        raise GHYIndependentReplayRejected("current total-catalog page is not a set")
    return set(result)


def _logical_id(universe_id, record_id, locator):
    digest = _sha(CI.canonical_bytes([
        "autotqft-ghy-legacy-record-logical-occurrence@v1",
        universe_id, record_id, locator]))
    return "gannon_hoehn:legacy-record-sha256-" + digest


def _projection_id(body):
    return "ghy-native-successor-projection-sha256:" + _sha(
        b"autoTQFT\0ghy-native-successor-projection@v1-candidate\0" +
        CI.canonical_bytes(body))


def _legacy_successor_record(row):
    keys = (
        "legacy_record_id", "legacy_record_kind", "legacy_parse_state",
        "legacy_record", "source_locator", "source_local_occurrence_id",
        "legacy_raw_item_ids", "listing_anchors", "endpoint_receipts",
        "successor_record_kind", "endpoint_availability_state")
    if any(key not in row for key in keys):
        raise GHYIndependentReplayRejected("legacy successor view is incomplete")
    return {
        "schema": "ghy-native-legacy-successor-record@v1-candidate",
        **{key: row[key] for key in keys},
    }


def _legacy_projection_id(body):
    return "ghy-native-legacy-successor-projection-sha256:" + _sha(
        b"autoTQFT\0ghy-native-legacy-successor-projection@v1-candidate\0" +
        CI.canonical_bytes(body))


_LEGACY_GLOSSARY_CLAUSES = (
    b"File has to be encoded in UTF-8.",
    b"A MTC is a MTC C over the complex numbers.",
    b"first entry gives filenames: 'id'.std, etc.; rest are ids of ismorphic MTCs.",
    b"%name: one or more names of the MTC. First one is main name.",
    b"%conjugate: if of the conjugate MTC",
    b"%central_charge: the central charge of the MTC (a rational number modulo 8).",
    b"%discriminant: the discrminant of the MTC (a totally positive cyclotomic integer)",
    b"%simple: information about simple objects.",
    b"%%number: number of simple objects.",
    b"%%weights: list of conformal weights simple objects (rational numbers modulo 1).",
    b"%%qdims:  list of quantum dimensions of simple objects",
    b"%simpleorbits: information about orbits of modules under automorphism group.",
    b"%%weights: list of conformal weights of orbits of simple objects.",
    b"%%qdims:  list of quantum dimensions of orbits of simple objects",
    b"%properties: some properties of the VOA.",
    b"- self-conjugate: equals to conjugate MTC",
    b"- unitary: has real form with positive definite invariant bilinear form.",
    b"%genera: the corresponding genera.",
    b"%%genus: one genus",
    b"%%%central_charge: the central charge of a genus.",
    b"%%%members: the ids of the VOAs of the genus.",
    b"%(%...)references: list of references.",
    b"%%ref: reference entry.",
    b"%%%author: list of authors of reference entry.",
    b"%%%title: title of reference entry.",
    b"%%%classic: classical (pre-google) description of reference entry.",
    b"%(%...)source: source of database entry.",
    b"%(%...)note: notes.",
)


def reconstruct_legacy_projection(
        universe, *, legacy_capture_root, artifact_root, source_registry,
        semantic_profile_path=LEGACY_SEMANTIC_PROFILE_PATH):
    """Independent legacy-only reconstruction; no current capture is read."""
    exact = CI.loads_exact_json(CI.canonical_json(universe))
    SOURCE.validate_source_universe(
        exact, artifact_root=artifact_root, source_registry=source_registry)
    if (
            exact["body"]["source_id"] != "gannon_hoehn" or
            exact["body"]["universe_definition_id"] !=
            "gannon-hoehn-online-listing-universe-v1"):
        raise GHYIndependentReplayRejected("legacy replay got another source")
    legacy = LEGACY_CAPTURE.validate_capture(legacy_capture_root)
    semantic_raw = _read(semantic_profile_path)
    semantic = _json(semantic_raw, "legacy semantic profile")
    schema = _json(_read(LEGACY_SEMANTIC_SCHEMA_PATH), "legacy semantic schema")
    jsonschema.Draft202012Validator(schema).validate(semantic)
    if (
            semantic["authority"] != _LEGACY_SEMANTIC_AUTHORITY or
            semantic["temporal_scope"] != "legacy_capture_only" or
            any(semantic["claim_boundaries"].values())):
        raise GHYIndependentReplayRejected("legacy semantic boundary changed")
    glossary_rows = [
        value for value in legacy["body"]["responses"]
        if value["request_role"] == "source_auxiliary" and
        value["auxiliary_relative_path"] == "glossary.txt"]
    if len(glossary_rows) != 1:
        raise GHYIndependentReplayRejected("legacy glossary is not unique")
    glossary = _body_bytes(legacy_capture_root, glossary_rows[0]["body"])
    if any(glossary.count(value) != 1 for value in _LEGACY_GLOSSARY_CLAUSES):
        raise GHYIndependentReplayRejected("legacy glossary coverage changed")

    response_by_id = {value["request_id"]: value
                      for value in legacy["body"]["responses"]}
    capture_by_locator = {value["source_locator"]: value
                          for value in legacy["body"]["records"]}
    item_by_path = {value["relative_path"]: value
                    for value in exact["body"]["source_items"]}
    listing_by_path = {value["relative_path"]: value
                       for value in legacy["body"]["listings"]}
    records = []
    kinds = Counter()
    for source_record in exact["body"]["records"]:
        locator = source_record["source_locator"]
        capture_record = capture_by_locator[locator]
        statuses = []
        retained = []
        receipts = []
        for suffix in (".html", ".m", ".std"):
            response = response_by_id[
                capture_record["endpoint_request_ids"][suffix]]
            raw = _body_bytes(legacy_capture_root, response["body"])
            item = item_by_path[response["body"]["file"]]
            if (
                    item["sha256"] != _sha(raw) or
                    item["byte_length"] != len(raw) or
                    source_record["record_id"] not in item["record_ids"]):
                raise GHYIndependentReplayRejected("endpoint item changed")
            statuses.append(response["http_status"])
            retained.append(item["item_id"])
            receipts.append({
                "endpoint_suffix": suffix,
                "request_id": response["request_id"],
                "http_status": response["http_status"],
                "raw_item_id": item["item_id"],
                "body": response["body"],
            })
        anchors = []
        for path in capture_record["listing_relative_paths"]:
            response = response_by_id[listing_by_path[path]["request_id"]]
            item = item_by_path[response["body"]["file"]]
            raw = _body_bytes(legacy_capture_root, response["body"])
            occurrences = _anchor_occurrences_for(raw, locator)
            if not occurrences:
                raise GHYIndependentReplayRejected("listing anchor disappeared")
            retained.append(item["item_id"])
            for index, (snippet, context) in enumerate(occurrences):
                anchors.append({
                    "listing_relative_path": path,
                    "listing_request_id": response["request_id"],
                    "listing_raw_item_id": item["item_id"],
                    "anchor_occurrence_index": index,
                    "anchor_body": {
                        "byte_length": len(snippet), "sha256": _sha(snippet)},
                    "context_role": "containing_source_line_unparsed",
                    "context_body": {
                        "byte_length": len(context), "sha256": _sha(context)},
                })
        anchors.sort(key=lambda value: (
            value["listing_relative_path"], value["anchor_occurrence_index"]))
        if sorted(set(retained)) != source_record["raw_item_ids"]:
            raise GHYIndependentReplayRejected("legacy raw item set changed")
        if statuses == [200, 200, 200]:
            kind, state = "GHY_LISTED_MTC_ENDPOINT_RECORD", "SOURCE_PRESENT"
        elif statuses == [404, 404, 404] and _WZW.fullmatch(locator):
            kind, state = (
                "GHY_SYSTEMATIC_WZW_SOURCE_LOCATOR",
                "SOURCE_LOCATOR_UNAVAILABLE")
        elif statuses == [404, 404, 404] and locator == "finiteGr-":
            kind, state = (
                "GHY_SYSTEMATIC_FINITE_GROUP_SOURCE_LOCATOR",
                "SOURCE_LOCATOR_UNAVAILABLE")
        else:
            raise GHYIndependentReplayRejected("endpoint state is unsupported")
        kinds[kind] += 1
        records.append({
            "legacy_record_id": source_record["record_id"],
            "legacy_record_kind": source_record["record_kind"],
            "legacy_parse_state": source_record["parse_state"],
            "legacy_record": source_record,
            "source_locator": locator,
            "source_local_occurrence_id": _logical_id(
                exact["universe_id"], source_record["record_id"], locator),
            "legacy_raw_item_ids": source_record["raw_item_ids"],
            "listing_anchors": anchors,
            "endpoint_receipts": receipts,
            "successor_record_kind": kind,
            "endpoint_availability_state": state,
        })
    records.sort(key=lambda value: value["legacy_record_id"])
    body = {
        "authority": _LEGACY_PROJECTION_AUTHORITY,
        "source_id": "gannon_hoehn",
        "legacy_source_universe_id": exact["universe_id"],
        "legacy_source_definition_id": exact["body"]["universe_definition_id"],
        "legacy_capture_id": legacy["capture_id"],
        "semantic_profile": {
            "schema": LEGACY_SEMANTIC_SCHEMA,
            "byte_count": len(semantic_raw), "sha256": _sha(semantic_raw)},
        "temporal_scope": "legacy_capture_only",
        "enumeration": {
            "legacy_record_count": len(records),
            "successor_record_count": len(records),
            "listed_mtc_endpoint_record_count": kinds[
                "GHY_LISTED_MTC_ENDPOINT_RECORD"],
            "systematic_wzw_unavailable_count": kinds[
                "GHY_SYSTEMATIC_WZW_SOURCE_LOCATOR"],
            "systematic_finite_group_unavailable_count": kinds[
                "GHY_SYSTEMATIC_FINITE_GROUP_SOURCE_LOCATOR"],
            "source_locator_unavailable_count": sum(
                value["endpoint_availability_state"] ==
                "SOURCE_LOCATOR_UNAVAILABLE" for value in records),
            "legacy_listing_page_local_membership_count": sum(
                len(value["listed_record_locators"])
                for value in legacy["body"]["listings"]),
            "legacy_listing_anchor_occurrence_count": sum(
                len(value["listing_anchors"]) for value in records),
            "legacy_record_ids_preserved_exactly_once": True,
            "legacy_raw_item_sets_preserved": True,
            "legacy_endpoint_receipts_preserved": True,
            "legacy_listing_anchors_preserved": True,
            "deduplicated_before_accounting": False,
        },
        "records": records,
        "claim_boundaries": {
            "current_support_dependency": False,
            "source_correctness_authority": False,
            "category_reference_authority": False,
            "novelty_authority": False,
            "mapping_authority": False,
            "equivalence_authority": False,
            "external_error_authority": False,
            "writer_authority": False,
            "product_authority": False,
        },
    }
    projection = {
        "schema": LEGACY_PROJECTION_SCHEMA,
        "projection_id": _legacy_projection_id(body),
        "body": body,
    }
    CI.canonical_bytes(projection)
    if len(records) != 677 or any(body["claim_boundaries"].values()):
        raise GHYIndependentReplayRejected("legacy projection boundary changed")
    return projection, semantic, semantic_raw, glossary


def _support_summary(capture):
    return {
        "support_definition_id": capture["body"]["support_definition_id"],
        "query_manifest": capture["body"]["query_manifest"],
        "responses": sorted([{
            "resource_role": value["resource_role"],
            "relative_url": value["relative_url"],
            "request_id": value["request_id"],
            "http_status": value["http_status"],
            "body": value["body"],
        } for value in capture["body"]["responses"]],
            key=lambda value: value["relative_url"]),
    }


def reconstruct_current_support_annex_projection(
        universe, *, legacy_capture_root, artifact_root, source_registry,
        current_semantic_support_root,
        semantic_profile_path=SEMANTIC_PROFILE_PATH):
    """Independently rebuild the portable 677-row successor projection."""
    exact = CI.loads_exact_json(CI.canonical_json(universe))
    SOURCE.validate_source_universe(
        exact, artifact_root=artifact_root, source_registry=source_registry)
    if (
            exact["body"]["source_id"] != "gannon_hoehn" or
            exact["body"]["universe_definition_id"] !=
            "gannon-hoehn-online-listing-universe-v1"):
        raise GHYIndependentReplayRejected("independent replay got another source")
    legacy = LEGACY_CAPTURE.validate_capture(legacy_capture_root)
    support, support_bytes = SUPPORT_CAPTURE.response_bytes_by_role(
        current_semantic_support_root)
    query, query_raw = SUPPORT_CAPTURE.load_query_manifest()
    semantic_raw = _read(semantic_profile_path)
    semantic = _json(semantic_raw, "GHY semantic profile")
    schema = _json(_read(SEMANTIC_SCHEMA_PATH), "GHY semantic schema")
    jsonschema.Draft202012Validator(schema).validate(semantic)
    if (
            semantic["authority"] != _SEMANTIC_AUTHORITY or
            any(semantic["claim_boundaries"].values()) or
            set(semantic["field_semantics"]) != {
                "current_database_scope", "current_total_catalog_membership",
                "id_secondary"} or
            semantic["current_support_roles"]["known_bugs"] != "bugs.txt"):
        raise GHYIndependentReplayRejected("semantic boundary changed")
    if support["body"]["query_manifest"] != {
            "schema": query["schema"], "id": query["id"],
            "file": SUPPORT_CAPTURE.QUERY_MANIFEST_REPO_PATH,
            "byte_length": len(query_raw), "sha256": _sha(query_raw)}:
        raise GHYIndependentReplayRejected("current query bytes are unbound")

    old_glossary_response = [
        value for value in legacy["body"]["responses"]
        if value["request_role"] == "source_auxiliary" and
        value["auxiliary_relative_path"] == "glossary.txt"]
    if len(old_glossary_response) != 1:
        raise GHYIndependentReplayRejected("legacy glossary is not unique")
    old_glossary = _body_bytes(
        legacy_capture_root, old_glossary_response[0]["body"])
    if old_glossary != support_bytes["mtc_glossary"]:
        raise GHYIndependentReplayRejected("glossary continuity changed")

    current = _total_locators(support_bytes["complete_mtc_list"])
    total_response = next(value for value in support["body"]["responses"]
                          if value["resource_role"] == "complete_mtc_list")
    response_by_id = {value["request_id"]: value
                      for value in legacy["body"]["responses"]}
    capture_by_locator = {value["source_locator"]: value
                          for value in legacy["body"]["records"]}
    item_by_path = {value["relative_path"]: value
                    for value in exact["body"]["source_items"]}
    listing_by_path = {value["relative_path"]: value
                       for value in legacy["body"]["listings"]}
    records = []
    kind_counts = Counter()
    all_200 = set()
    for legacy_record in exact["body"]["records"]:
        locator = legacy_record["source_locator"]
        capture_record = capture_by_locator[locator]
        receipts = []
        retained = []
        statuses = []
        for suffix in (".html", ".m", ".std"):
            response = response_by_id[
                capture_record["endpoint_request_ids"][suffix]]
            raw = _body_bytes(legacy_capture_root, response["body"])
            item = item_by_path[response["body"]["file"]]
            if item["sha256"] != _sha(raw) or item["byte_length"] != len(raw):
                raise GHYIndependentReplayRejected("endpoint item changed")
            retained.append(item["item_id"])
            statuses.append(response["http_status"])
            receipts.append({
                "endpoint_suffix": suffix,
                "request_id": response["request_id"],
                "http_status": response["http_status"],
                "raw_item_id": item["item_id"],
                "body": response["body"],
            })
        anchors = []
        for path in capture_record["listing_relative_paths"]:
            response = response_by_id[listing_by_path[path]["request_id"]]
            item = item_by_path[response["body"]["file"]]
            raw = _body_bytes(legacy_capture_root, response["body"])
            occurrences = _anchor_occurrences_for(raw, locator)
            if not occurrences:
                raise GHYIndependentReplayRejected("listing anchor disappeared")
            retained.append(item["item_id"])
            for index, (snippet, context) in enumerate(occurrences):
                anchors.append({
                    "listing_relative_path": path,
                    "listing_request_id": response["request_id"],
                    "listing_raw_item_id": item["item_id"],
                    "anchor_occurrence_index": index,
                    "anchor_body": {
                        "byte_length": len(snippet), "sha256": _sha(snippet)},
                    "context_role": "containing_source_line_unparsed",
                    "context_body": {
                        "byte_length": len(context), "sha256": _sha(context)},
                })
        anchors.sort(key=lambda value: (
            value["listing_relative_path"], value["anchor_occurrence_index"]))
        if sorted(set(retained)) != legacy_record["raw_item_ids"]:
            raise GHYIndependentReplayRejected("legacy raw item set changed")
        if statuses == [200, 200, 200]:
            kind = "GHY_LISTED_MTC_ENDPOINT_RECORD"
            state = "SOURCE_PRESENT"
            all_200.add(locator)
        elif statuses == [404, 404, 404] and _WZW.fullmatch(locator):
            kind = "GHY_SYSTEMATIC_WZW_SOURCE_LOCATOR"
            state = "SOURCE_LOCATOR_UNAVAILABLE"
        elif statuses == [404, 404, 404] and locator == "finiteGr-":
            kind = "GHY_SYSTEMATIC_FINITE_GROUP_SOURCE_LOCATOR"
            state = "SOURCE_LOCATOR_UNAVAILABLE"
        else:
            raise GHYIndependentReplayRejected("endpoint state is unsupported")
        kind_counts[kind] += 1
        current_snippets = (
            _anchors_for(support_bytes["complete_mtc_list"], locator)
            if locator in current else [])
        if locator in current and len(current_snippets) != 1:
            raise GHYIndependentReplayRejected("current MTC anchor is not unique")
        records.append({
            "legacy_record_id": legacy_record["record_id"],
            "legacy_record_kind": legacy_record["record_kind"],
            "legacy_parse_state": legacy_record["parse_state"],
            "legacy_record": legacy_record,
            "source_locator": locator,
            "source_local_occurrence_id": _logical_id(
                exact["universe_id"], legacy_record["record_id"], locator),
            "legacy_raw_item_ids": legacy_record["raw_item_ids"],
            "listing_anchors": anchors,
            "endpoint_receipts": receipts,
            "successor_record_kind": kind,
            "endpoint_availability_state": state,
            "current_total_catalog_membership": locator in current,
            "current_total_catalog_anchor": ({
                "request_id": total_response["request_id"],
                "relative_url": total_response["relative_url"],
                "anchor_occurrence_index": 0,
                "anchor_body": {
                    "byte_length": len(current_snippets[0]),
                    "sha256": _sha(current_snippets[0]),
                },
            } if current_snippets else None),
        })
    records.sort(key=lambda value: value["legacy_record_id"])
    body = {
        "authority": _PROJECTION_AUTHORITY,
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "external_union_membership_authority": False,
        "legacy_denominator_record_count": len(records),
        "source_id": "gannon_hoehn",
        "legacy_source_universe_id": exact["universe_id"],
        "legacy_source_definition_id": exact["body"]["universe_definition_id"],
        "legacy_capture_id": legacy["capture_id"],
        "current_semantic_support_capture_id": support["capture_id"],
        "current_semantic_support": _support_summary(support),
        "semantic_profile": {
            "schema": SEMANTIC_SCHEMA, "byte_count": len(semantic_raw),
            "sha256": _sha(semantic_raw)},
        "cross_time_observation": {
            "old_glossary_current_bytes_equal": True,
            "old_glossary_current_equality_role": "cross_time_continuity_only",
            "current_total_catalog_locator_count": len(current),
            "current_total_catalog_only_locators": sorted(current - all_200),
            "legacy_all_200_only_locators": sorted(all_200 - current),
            "current_pages_added_to_legacy_capture": False,
        },
        "enumeration": {
            "legacy_record_count": len(records),
            "successor_record_count": len(records),
            "listed_mtc_endpoint_record_count": kind_counts[
                "GHY_LISTED_MTC_ENDPOINT_RECORD"],
            "systematic_wzw_unavailable_count": kind_counts[
                "GHY_SYSTEMATIC_WZW_SOURCE_LOCATOR"],
            "systematic_finite_group_unavailable_count": kind_counts[
                "GHY_SYSTEMATIC_FINITE_GROUP_SOURCE_LOCATOR"],
            "source_locator_unavailable_count": sum(
                value["endpoint_availability_state"] ==
                "SOURCE_LOCATOR_UNAVAILABLE" for value in records),
            "legacy_listing_page_local_membership_count": sum(
                len(value["listed_record_locators"])
                for value in legacy["body"]["listings"]),
            "legacy_listing_anchor_occurrence_count": sum(
                len(value["listing_anchors"]) for value in records),
            "legacy_record_ids_preserved_exactly_once": True,
            "legacy_raw_item_sets_preserved": True,
            "legacy_endpoint_receipts_preserved": True,
            "legacy_listing_anchors_preserved": True,
            "deduplicated_before_accounting": False,
        },
        "records": records,
        "claim_boundaries": {
            "historical_enrichment_authority": False,
            "source_correctness_authority": False,
            "category_reference_authority": False,
            "novelty_authority": False,
            "mapping_authority": False,
            "equivalence_authority": False,
            "external_error_authority": False,
            "writer_authority": False,
            "product_authority": False,
        },
    }
    document = {
        "schema": PROJECTION_SCHEMA,
        "projection_id": _projection_id(body),
        "body": body,
    }
    jsonschema.Draft202012Validator(
        _json(_read(PROJECTION_SCHEMA_PATH), "projection schema")).validate(
            document)
    return (document, semantic, semantic_raw, query_raw, support_bytes,
            old_glossary)


def _std_top(raw):
    try:
        lines = raw.decode("utf-8").splitlines(keepends=True)
    except UnicodeDecodeError as exc:
        raise GHYIndependentReplayRejected("std endpoint is not UTF-8") from exc
    starts = []
    for index, line in enumerate(lines):
        match = re.fullmatch(r"%([A-Za-z0-9_]+)\s*", line.strip())
        if match:
            starts.append((index, match.group(1)))
    result = []
    for position, (start, tag) in enumerate(starts):
        end = starts[position + 1][0] if position + 1 < len(starts) else len(lines)
        selected = lines[start:end]
        result.append({
            "tag": tag, "lines": selected,
            "raw": "".join(selected).encode("utf-8"),
            "value": "".join(selected[1:]).strip(),
        })
    return result


def _depth_tag(line):
    match = re.fullmatch(r"(%+)([A-Za-z0-9_]+)\s*", line.strip())
    return None if match is None else (len(match.group(1)), match.group(2))


def _children(block):
    parent = _depth_tag(block["lines"][0])
    depth = parent[0] + 1
    starts = [index for index, line in enumerate(block["lines"][1:], 1)
              if _depth_tag(line) and _depth_tag(line)[0] == depth]
    rows = []
    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(block["lines"])
        selected = block["lines"][start:end]
        rows.append({
            "tag": _depth_tag(selected[0])[1], "lines": selected,
            "raw": "".join(selected).encode("utf-8"),
            "value": "".join(selected[1:]).strip(),
        })
    return rows


def _leaves(block, key):
    children = _children(block)
    if not children:
        return [(key, block["raw"])]
    totals = Counter(value["tag"] for value in children)
    seen = Counter()
    result = []
    for child in children:
        tag = child["tag"]
        index = seen[tag]
        seen[tag] += 1
        suffix = "" if totals[tag] == 1 else "/%04d" % index
        result.extend(_leaves(child, "%s/%s%s" % (key, tag, suffix)))
    return result


def _std_nodes(raw):
    try:
        lines = raw.decode("utf-8").splitlines(keepends=True)
    except UnicodeDecodeError as exc:
        raise GHYIndependentReplayRejected("std node census is not UTF-8") from exc
    nodes = []
    offsets = []
    offset = 0
    for line in lines:
        offsets.append(offset)
        offset += len(line.encode("utf-8"))
    open_by_depth = {}
    for line_number, line in enumerate(lines):
        marker = _depth_tag(line)
        if marker is None:
            continue
        depth, tag = marker
        parent = open_by_depth.get(depth - 1)
        if (depth == 1 and parent is not None) or (depth > 1 and parent is None):
            raise GHYIndependentReplayRejected("std node depth is discontinuous")
        nodes.append({
            "tag": tag, "depth": depth, "line": line_number,
            "parent": parent,
        })
        index = len(nodes) - 1
        open_by_depth[depth] = index
        for stale in [value for value in open_by_depth if value > depth]:
            del open_by_depth[stale]
    children = {}
    for index, node in enumerate(nodes):
        children.setdefault(node["parent"], []).append(index)

    def path(index):
        node = nodes[index]
        siblings = children[node["parent"]]
        matches = [value for value in siblings
                   if nodes[value]["tag"] == node["tag"]]
        tail = (node["tag"] if len(matches) == 1 else
                "%s/%04d" % (node["tag"], matches.index(index)))
        return tail if node["parent"] is None else path(node["parent"]) + "/" + tail

    def logical(index):
        node = nodes[index]
        siblings = children[node["parent"]]
        matches = [value for value in siblings
                   if nodes[value]["tag"] == node["tag"]]
        tail = "%s#%04d" % (node["tag"], matches.index(index))
        return tail if node["parent"] is None else logical(node["parent"]) + "/" + tail

    result = []
    for index, node in enumerate(nodes):
        later = [value["line"] for value in nodes[index + 1:]
                 if value["depth"] <= node["depth"]]
        end = min(later) if later else len(lines)
        result.append({
            "tag": node["tag"], "path": path(index),
            "logical_path": logical(index),
            "raw": "".join(lines[node["line"]:end]).encode("utf-8"),
            "start": offsets[node["line"]],
            "end": offsets[end] if end < len(lines) else len(raw),
            "parent_path": (None if node["parent"] is None else
                            path(node["parent"])),
            "is_container": bool(children.get(index)),
        })
    if not result:
        raise GHYIndependentReplayRejected("std node census is empty")
    return result


def _matching_bracket(raw, opening):
    level = 0
    quoted = False
    escaped = False
    for position in range(opening, len(raw)):
        value = raw[position]
        if quoted:
            if escaped:
                escaped = False
            elif value == 92:
                escaped = True
            elif value == 34:
                quoted = False
        elif value == 34:
            quoted = True
        elif value == 91:
            level += 1
        elif value == 93:
            level -= 1
            if level == 0:
                return position
    raise GHYIndependentReplayRejected("m node bracket is unterminated")


def _m_nodes(raw):
    markers = list(re.finditer(rb'"([A-Za-z0-9_ ]+)"\s*\[', raw))
    nodes = []
    for marker in markers:
        opening = raw.find(b"[", marker.start(), marker.end())
        closing = _matching_bracket(raw, opening)
        raw_tag = marker.group(1).decode("unicode_escape")
        tag = raw_tag.strip()
        if not tag:
            raise GHYIndependentReplayRejected("m node key normalizes empty")
        nodes.append({
            "raw_tag": raw_tag, "tag": tag,
            "start": marker.start(), "end": closing + 1,
            "raw": raw[marker.start():closing + 1],
        })
    for index, node in enumerate(nodes):
        parents = [value for value, candidate in enumerate(nodes)
                   if candidate["start"] < node["start"] and
                   node["end"] < candidate["end"]]
        node["parent"] = (min(
            parents, key=lambda value: nodes[value]["end"] - nodes[value]["start"])
            if parents else None)
    roots = [index for index, node in enumerate(nodes) if node["parent"] is None]
    if len(roots) != 1 or nodes[roots[0]]["raw_tag"] != "mtc":
        raise GHYIndependentReplayRejected("m node root changed")
    children = {}
    for index, node in enumerate(nodes):
        children.setdefault(node["parent"], []).append(index)

    def exact_segment(index):
        node = nodes[index]
        siblings = children[node["parent"]]
        matches = [value for value in siblings
                   if nodes[value]["raw_tag"] == node["raw_tag"]]
        base = node["tag"]
        if node["raw_tag"] != node["tag"]:
            base += "~raw-" + _sha(node["raw_tag"].encode("utf-8"))[:12]
        return base if len(matches) == 1 else "%s/%04d" % (
            base, matches.index(index))

    def normalized_segment(index):
        node = nodes[index]
        siblings = children[node["parent"]]
        matches = [value for value in siblings
                   if nodes[value]["tag"] == node["tag"]]
        return node["tag"] if len(matches) == 1 else "%s/%04d" % (
            node["tag"], matches.index(index))

    def path(index, segment):
        node = nodes[index]
        tail = segment(index)
        return (tail if node["parent"] is None else
                path(node["parent"], segment) + "/" + tail)

    def logical(index):
        node = nodes[index]
        siblings = children[node["parent"]]
        matches = [value for value in siblings
                   if nodes[value]["tag"] == node["tag"]]
        tail = "%s#%04d" % (node["tag"], matches.index(index))
        return tail if node["parent"] is None else logical(node["parent"]) + "/" + tail

    result = []
    for index, node in enumerate(nodes):
        if index == roots[0]:
            continue
        parent = node["parent"]
        result.append({
            **node,
            "path": path(index, exact_segment).removeprefix("mtc/"),
            "normalized_path": path(
                index, normalized_segment).removeprefix("mtc/"),
            "logical_path": logical(index).removeprefix("mtc#0000/"),
            "parent_path": (None if parent == roots[0] else
                            path(parent, exact_segment).removeprefix("mtc/")),
            "is_container": bool(children.get(index)),
        })
    return result


def _html_sections(raw):
    labels = list(re.finditer(
        rb"<LI><B>\s*([A-Za-z0-9_]+)\s*</B>", raw,
        flags=re.IGNORECASE))
    totals = Counter(value.group(1).decode("ascii").lower() for value in labels)
    seen = Counter()
    result = []
    for index, label in enumerate(labels):
        tag = label.group(1).decode("ascii").lower()
        ordinal = seen[tag]
        seen[tag] += 1
        end = labels[index + 1].start() if index + 1 < len(labels) else len(raw)
        path = tag if totals[tag] == 1 else "%s/%04d" % (tag, ordinal)
        result.append({
            "tag": tag, "path": path, "raw": raw[label.start():end],
            "start": label.start(), "end": end,
            "parent_path": None if tag == "mtc" else "mtc",
        })
    if not result or result[0]["tag"] != "mtc":
        raise GHYIndependentReplayRejected("HTML section census changed")
    return result


def _m_ids(raw):
    # Balanced-bracket scan, independent from the primary regular expression.
    compact = raw.replace(b"\\\n", b"")
    marker = compact.find(b'"id"')
    opening = compact.find(b"[", marker + 4)
    if marker < 0 or opening < 0:
        raise GHYIndependentReplayRejected("m ID field is absent")
    depth = 0
    quoted = False
    escaped = False
    closing = None
    for index in range(opening, len(compact)):
        byte = compact[index]
        if quoted:
            if escaped:
                escaped = False
            elif byte == 92:
                escaped = True
            elif byte == 34:
                quoted = False
        elif byte == 34:
            quoted = True
        elif byte == 91:
            depth += 1
        elif byte == 93:
            depth -= 1
            if depth == 0:
                closing = index
                break
    if closing is None:
        raise GHYIndependentReplayRejected("m ID field is unterminated")
    content = compact[opening + 1:closing]
    result = []
    for match in re.finditer(rb'"((?:[^"\\]|\\.)*)"', content):
        result.append((match.group(1).decode("unicode_escape"), match.group(0)))
    if not result:
        raise GHYIndependentReplayRejected("m ID field is empty")
    return result


def _html_id(raw):
    marker = re.search(rb"<B>\s*id\s*</B>", raw, flags=re.IGNORECASE)
    if marker is None:
        raise GHYIndependentReplayRejected("HTML ID label is absent")
    tail = raw[marker.end():]
    anchor = next(_anchor_stream(tail), None)
    if anchor is None:
        raise GHYIndependentReplayRejected("HTML primary ID is absent")
    text = re.sub(rb"<[^>]+>", b"", anchor[1]).decode("utf-8").strip()
    anchor_offset = tail.find(anchor[1])
    field_start = raw.rfind(b"<LI", 0, marker.start())
    if anchor_offset < 0 or field_start < 0:
        raise GHYIndependentReplayRejected("HTML ID raw slice is unresolved")
    field_end = marker.end() + anchor_offset + len(anchor[1])
    return text, raw[field_start:field_end]


def _fraction_text(token, modulus):
    value = Fraction(token.strip()) % modulus
    return "%d/%d" % (value.numerator, value.denominator)


def _marker_value(raw):
    try:
        lines = raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise GHYIndependentReplayRejected("std field is not UTF-8") from exc
    return "\n".join(lines[1:]).strip()


def _brackets_bad(raw):
    inverse = {ord(")"): ord("("), ord("]"): ord("["), ord("}"): ord("{")}
    opens = set(inverse.values())
    stack = []
    for value in raw:
        if value in opens:
            stack.append(value)
        elif value in inverse:
            if not stack or stack.pop() != inverse[value]:
                return True
    return bool(stack)


def _balanced_expression(text):
    inverse = {")": "(", "]": "["}
    stack = []
    for value in text:
        if value in "([":
            stack.append(value)
        elif value in inverse:
            if not stack or stack.pop() != inverse[value]:
                return False
    return not stack


def _split_numeric_sequence(text):
    """Independently split a std numeric sequence at top-level commas."""
    inverse = {")": "(", "]": "[", "}": "{"}
    stack = []
    start = 0
    values = []
    for index, char in enumerate(text):
        if char in "([{":
            stack.append(char)
        elif char in inverse:
            if not stack or stack.pop() != inverse[char]:
                raise GHYIndependentReplayRejected(
                    "GHY numeric sequence delimiters changed")
        elif char == "," and not stack:
            values.append(text[start:index].strip())
            start = index + 1
    if stack:
        raise GHYIndependentReplayRejected(
            "GHY numeric sequence is unterminated")
    values.append(text[start:].strip())
    return values


def _numeric_class(token):
    if token == "":
        return "empty_token_integrity_residual"
    if _INTEGER.fullmatch(token):
        return "exact_integer_literal"
    if _RATIONAL.fullmatch(token):
        try:
            Fraction(token)
        except (ValueError, ZeroDivisionError):
            return "unclassified_symbolic_token"
        return "exact_rational_literal"
    if _DECIMAL.fullmatch(token):
        return "decimal_literal_numeric_semantics_unresolved"
    if _EXPRESSION_CHARS.fullmatch(token) and _balanced_expression(token):
        residual = _ROOT_FORM.sub("", token)
        names = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", residual))
        if not names - {"Cos", "Sin", "Csc", "Sqrt", "Pi"}:
            return "mathematica_expression_syntax_candidate_translation_unresolved"
    return "unclassified_symbolic_token"


def _numeric_summary(tokens):
    classes = [_numeric_class(value) for value in tokens]
    counts = Counter(classes)
    if counts["empty_token_integrity_residual"]:
        readiness = "BLOCKED_SOURCE_INTEGRITY_RESIDUAL"
        disposition = "SOURCE_INTEGRITY_RESIDUAL"
    elif counts["unclassified_symbolic_token"]:
        readiness = "BLOCKED_UNCLASSIFIED_SYMBOLIC_TRANSLATION"
        disposition = "SOURCE_SEMANTICS_UNRESOLVED"
    elif counts["decimal_literal_numeric_semantics_unresolved"]:
        readiness = "BLOCKED_DECIMAL_LITERAL_NUMERIC_SEMANTICS_UNRESOLVED"
        disposition = "SOURCE_SEMANTICS_UNRESOLVED"
    elif counts[
            "mathematica_expression_syntax_candidate_translation_unresolved"]:
        readiness = "BLOCKED_EXPRESSION_SYNTAX_AND_TRANSLATION_UNRESOLVED"
        disposition = "SOURCE_SEMANTICS_UNRESOLVED"
    else:
        readiness = "READY_EXACT_NUMERIC_LITERAL"
        disposition = "SCIENTIFIC_ASSERTION"
    exact = disposition == "SCIENTIFIC_ASSERTION"
    translated = exact
    return {
        "token_classes": classes,
        "token_class_counts": {key: counts[key] for key in (
            "decimal_literal_numeric_semantics_unresolved",
            "empty_token_integrity_residual", "exact_integer_literal",
            "exact_rational_literal",
            "mathematica_expression_syntax_candidate_translation_unresolved",
            "unclassified_symbolic_token")},
        "terminal_disposition": disposition,
        "scientific_comparison_mode": (
            "EXACT_EQUALITY_REQUIRED" if exact else "NOT_AUTHENTICATED"),
        "scientific_comparison_readiness": readiness,
        "source_representation_exact": exact,
        "representation_translation_authenticated": translated,
        "scientific_value_exactness_asserted": translated,
        "scientific_value_precision_certified": False,
        "precision_certificate_required": False,
        "precision_certificate_present": False,
        "scientific_value_tolerance_asserted": False,
        "source_correctness_authority_asserted": False,
    }


def _numeric_detail(summary, rule):
    classes = set(summary["token_classes"])
    if "empty_token_integrity_residual" in classes:
        return rule["integrity_detail_profile"]
    if "decimal_literal_numeric_semantics_unresolved" in classes:
        return "ghy-decimal-literal-numeric-semantics-unresolved@v1-candidate"
    if "mathematica_expression_syntax_candidate_translation_unresolved" in classes:
        return "ghy-mathematica-expression-syntax-and-translation-unresolved@v1-candidate"
    if "unclassified_symbolic_token" in classes:
        return "ghy-symbolic-alias-or-token-translation-unresolved@v1-candidate"
    return rule["unresolved_detail_profile"]


def _node_strings(raw):
    matches = list(re.finditer(
        r'"((?:[^"\\]|\\[\s\S])*)"', raw.decode("utf-8")))
    return [bytes(value.group(1), "utf-8").decode("unicode_escape")
            for value in matches[1:]]


def _graph_entry(representation, node, *, m=False):
    result = {
        "representation": representation,
        "path": node["path"],
        "span_start": node["start"], "span_end": node["end"],
        "parent_path": node.get("parent_path"),
        "byte_length": len(node["raw"]), "sha256": _sha(node["raw"]),
        "is_container": bool(node.get("is_container", False)),
    }
    if "logical_path" in node:
        result["logical_path"] = node["logical_path"]
    if m:
        result.update({
            "normalized_path": node["normalized_path"],
            "raw_tag": node["raw_tag"],
            "normalized_tag": node["tag"],
        })
    return result


def _independent_m_correlation(std_by_logical, node):
    std = std_by_logical.get(node["logical_path"])
    if std is None:
        return "ABSENT_IN_STD_REPRESENTATION"
    if std["is_container"] or node["is_container"]:
        return "PATH_ONLY_CONTAINER_CORRELATION_UNRESOLVED"
    if node["tag"] in {"discriminant", "qdims"}:
        values = _node_strings(node["raw"])
        if len(values) == 1:
            return (
                "EXACT_DECODED_VALUE_EQUALITY" if
                _marker_value(std["raw"]) == values[0] else
                "DECODED_VALUE_CONFLICT")
    return "PATH_ONLY_LEAF_CORRELATION_UNRESOLVED"


def _independent_representation_graph(
        raws, std_nodes, m_nodes, html_nodes, source_locator):
    std_by_logical = {value["logical_path"]: value for value in std_nodes}
    states = {value["path"]: _independent_m_correlation(
        std_by_logical, value) for value in m_nodes}
    m_only = [value for value in m_nodes
              if not value["is_container"] and
              states[value["path"]] == "ABSENT_IN_STD_REPRESENTATION"]
    m_only_genera = [value for value in m_only
                     if value["logical_path"].startswith("genera#")]
    std_ids = [value for value in _std_top(raws[".std"])
               if value["tag"] == "id"]
    std_primary = std_ids[0]["value"] if len(std_ids) == 1 else None
    m_ids = [value for value, _raw in _m_ids(raws[".m"])]
    html_primary = _html_id(raws[".html"])[0]
    derived = []
    numeric = []
    for block in _std_top(raws[".std"]):
        if block["tag"] == "simple":
            children = _children(block)
            numbers = [value for value in children if value["tag"] == "number"]
            weights = [value for value in children if value["tag"] == "weights"]
            if len(numbers) == 1 and len(weights) == 1:
                try:
                    rank = int(numbers[0]["value"])
                    weight_count = len([
                        value for value in weights[0]["value"].split(",")
                        if value.strip()])
                    for value in weights[0]["value"].split(","):
                        Fraction(value.strip())
                except (ValueError, ZeroDivisionError):
                    pass
                else:
                    derived.append({
                        "relation": "rank_weight_cardinality_observation",
                        "rank": rank, "weight_count": weight_count,
                        "equal": rank == weight_count,
                        "terminal_item_minted": rank != weight_count,
                        "terminal_item_key": (
                            "integrity-relation:rank-weight-cardinality-"
                            "mismatch" if rank != weight_count else None),
                    })
            for child in children:
                if child["tag"] == "qdims":
                    tokens = _split_numeric_sequence(child["value"])
                    numeric.append({
                        "path": "simple/qdims", **_numeric_summary(tokens)})
        elif block["tag"] == "simpleorbits":
            counts = []
            orbit_index = 0
            for orbit in _children(block):
                if orbit["tag"] != "orbit":
                    continue
                orbit_children = _children(orbit)
                numbers = [value for value in orbit_children
                           if value["tag"] == "number"]
                if len(numbers) != 1:
                    counts = []
                    break
                try:
                    counts.append(int(numbers[0]["value"]))
                except ValueError:
                    counts = []
                    break
                for child in orbit_children:
                    if child["tag"] == "qdims":
                        tokens = _split_numeric_sequence(child["value"])
                        numeric.append({
                            "path": "simpleorbits/orbit/%04d/qdims" %
                            orbit_index,
                            **_numeric_summary(tokens),
                        })
                orbit_index += 1
            derived.append({
                "relation": "simple_orbit_rank_sum_observation",
                "orbit_counts": counts,
                "exact_sum": sum(counts) if counts else None,
                "terminal_item_minted": False,
            })
        elif block["tag"] == "discriminant":
            numeric.append({
                "path": "discriminant",
                **_numeric_summary([block["value"]]),
            })
        elif block["tag"] == "fusion":
            derived.append({
                "relation": "fusion_bracket_integrity_observation",
                "integrity_residual": _brackets_bad(block["raw"]),
                "terminal_item_minted": False,
            })
    std_leaf_count = sum(not value["is_container"] for value in std_nodes)
    std_container_count = len(std_nodes) - std_leaf_count
    m_leaf_count = sum(not value["is_container"] for value in m_nodes)
    m_container_count = len(m_nodes) - m_leaf_count
    m_exact_leaf_count = sum(
        not value["is_container"] and
        states[value["path"]] == "EXACT_DECODED_VALUE_EQUALITY"
        for value in m_nodes)
    graph_node_count = len(std_nodes) + len(m_nodes) + len(html_nodes)
    domain_census = {
        "std_leaf_node_count": std_leaf_count,
        "std_container_evidence_node_count": std_container_count,
        "std_leaf_domain": "terminal_raw_occurrence",
        "std_container_domain": "parse_envelope_hierarchy_evidence",
        "m_leaf_node_count": m_leaf_count,
        "m_exact_correlated_leaf_node_count": m_exact_leaf_count,
        "m_nonexact_leaf_node_count": m_leaf_count - m_exact_leaf_count,
        "m_leaf_domain": "terminal_raw_occurrence",
        "m_container_evidence_node_count": m_container_count,
        "m_container_domain": "parse_envelope_hierarchy_evidence",
        "html_evidence_node_count": len(html_nodes),
        "html_domain": "unauthenticated_rendering_evidence",
        "html_scientific_authority": False,
        "terminal_leaf_node_count": std_leaf_count + m_leaf_count,
        "evidence_only_node_count": (
            std_container_count + m_container_count + len(html_nodes)),
        "graph_node_count": graph_node_count,
        "partition_identity_holds": (
            std_leaf_count + m_leaf_count + std_container_count +
            m_container_count + len(html_nodes) == graph_node_count),
    }
    primary_locator_mismatch = (
        std_primary is not None and std_primary != source_locator)
    return {
        "schema": "ghy-legacy-representation-evidence-graph@v1-candidate",
        "legacy_glossary_authenticated_representation": "std",
        "whole_endpoint_role": "exact_closure_evidence_only",
        "terminal_inventory_policy": "unique_leaf_source_occurrence_partition",
        "nonleaf_terminal_disposition": "NOT_APPLICABLE_EVIDENCE_CONTAINER",
        "exact_correlated_m_leaf_terminal_disposition": (
            "MERGED_INTO_AUTHENTICATED_STD_SEMANTIC_LEAF"),
        "terminal_item_minted_false_meaning": (
            "NONTERMINAL_RELATION_EVIDENCE_NOT_A_SOURCE_LEAF_DISPOSITION"),
        "std_absence_scope": "std_representation_only",
        "std_absence_implies_record_absence": False,
        "endpoint_bindings": {
            suffix: {"byte_length": len(raw), "sha256": _sha(raw)}
            for suffix, raw in sorted(raws.items())},
        "nodes": (
            [_graph_entry("std", value) for value in std_nodes] +
            [_graph_entry("mathematica", value, m=True) for value in m_nodes] +
            [_graph_entry("html", value) for value in html_nodes]),
        "representation_correlations": [{
            "relation": states[value["path"]],
            "std_path": (std_by_logical[value["logical_path"]]["path"]
                         if value["logical_path"] in std_by_logical else None),
            "m_path": value["path"],
            "semantic_merge_permitted": (
                states[value["path"]] == "EXACT_DECODED_VALUE_EQUALITY"),
        } for value in m_nodes],
        "representation_correlation_counts": dict(sorted(Counter(
            states.values()).items())),
        "html_semantic_correlation_state": "UNAUTHENTICATED_RENDERING_EVIDENCE",
        "html_semantic_translation_authority": False,
        "html_semantic_correlation_authority": False,
        "html_semantic_completeness_authority": False,
        "html_external_reproduction_comparison_authority": False,
        "source_universe_html_primary_id_check_role": (
            "mechanical_integrity_observation_not_native_semantic_translation"),
        "graph_to_terminal_evidence_domain_census": domain_census,
        "m_only_leaf_paths": [value["path"] for value in m_only],
        "m_only_genera_leaf_paths": [value["path"] for value in m_only_genera],
        "m_only_genera_top_occurrence_count": max(
            0,
            sum(value["parent_path"] is None and value["tag"] == "genera"
                for value in m_nodes) -
            sum(value["parent_path"] is None and value["tag"] == "genera"
                for value in std_nodes)),
        "std_genera_absent_m_genera_present": (
            not any(value["parent_path"] is None and value["tag"] == "genera"
                    for value in std_nodes) and
            any(value["parent_path"] is None and value["tag"] == "genera"
                for value in m_nodes)),
        "m_raw_tag_residual_paths": [
            value["path"] for value in m_nodes
            if value["raw_tag"] != value["tag"]],
        "primary_id_cross_representation_observation": {
            "source_locator": source_locator,
            "std": std_primary,
            "mathematica": m_ids[0] if m_ids else None,
            "html": html_primary,
            "all_equal": (
                std_primary is not None and bool(m_ids) and
                len({std_primary, m_ids[0], html_primary}) == 1),
            "glossary_primary_filename_id_matches_source_locator": (
                not primary_locator_mismatch),
            "terminal_item_minted": primary_locator_mismatch,
            "terminal_item_key": (
                "integrity-relation:source-locator-primary-filename-id-"
                "mismatch" if primary_locator_mismatch else None),
            "category_identity_authority": False,
        },
        "mathematica_secondary_ids": m_ids[1:],
        "derived_relations": derived,
        "numeric_lexical_observations": numeric,
    }


def _raw_payload(tag, path, representation, value):
    return {
        "claim_kind": "source_reported_representation_scientific_data",
        "source_field_tag": tag,
        "source_field_path": path,
        "source_representation": representation,
        "raw_source_value": value,
        "raw_source_occurrence_exactly_reproduced": True,
        "comparison_applies_to": "future_product_to_source_scientific_quantity",
        "scientific_value_exactness_asserted": False,
        "scientific_value_precision_certified": False,
        "scientific_value_tolerance_asserted": False,
        "representation_translation_authenticated": False,
        "scientific_comparison_terminal": False,
        "source_correctness_authority_asserted": False,
    }


class _Expected:
    def __init__(self):
        self.fields = {}
        self.items = {}

    def field(self, key, raw_item_id, locator, raw):
        if key in self.fields:
            raise GHYIndependentReplayRejected("independent raw key repeats")
        self.fields[key] = (raw_item_id, locator, raw)

    def non(self, key, kind, fields, detail, evidence=()):
        self.items[key] = {
            "kind": kind, "fields": sorted(fields), "detail": detail,
            "evidence_roles": tuple(evidence)}

    def assertion(
            self, key, fields, profile, payload, convention, *, ordering=None,
            comparison_mode="EXACT_EQUALITY_REQUIRED", subject_level=None):
        self.items[key] = {
            "kind": "SCIENTIFIC_ASSERTION", "fields": sorted(fields),
            "profile": profile, "payload": {"schema": PAYLOAD_SCHEMA, **payload},
            "convention": convention, "ordering": ordering,
            "comparison_mode": comparison_mode,
            "subject_level": subject_level}


def _expected_inventory(row, universe, legacy_root, semantic):
    expected = _Expected()
    items_by_id = {value["item_id"]: value
                   for value in universe["body"]["source_items"]}
    legacy_anchor_keys = []
    for index, anchor in enumerate(row["listing_anchors"]):
        item = items_by_id[anchor["listing_raw_item_id"]]
        raw = _read(os.path.join(legacy_root, *item["relative_path"].split("/")))
        snippet, context = _anchor_occurrences_for(
            raw, row["source_locator"])[anchor["anchor_occurrence_index"]]
        key = "listing-anchor/%04d" % index
        expected.field(
            key, item["item_id"],
            "legacy-listing/%s/anchor/%d" % (
                anchor["listing_relative_path"], anchor["anchor_occurrence_index"]),
            snippet)
        legacy_anchor_keys.append(key)
        offset = context.find(snippet)
        if offset < 0 or context.find(snippet, offset + 1) >= 0:
            raise GHYIndependentReplayRejected(
                "listing context does not contain one anchor")
        for side, residual in (
                ("prefix", context[:offset]),
                ("suffix", context[offset + len(snippet):])):
            if not residual.strip():
                continue
            context_key = "listing-context/%04d/%s" % (index, side)
            expected.field(
                context_key, item["item_id"],
                "legacy-listing/%s/context/%d/%s" % (
                    anchor["listing_relative_path"],
                    anchor["anchor_occurrence_index"], side), residual)
            expected.non(
                context_key, "SOURCE_SEMANTICS_UNRESOLVED", [context_key],
                "ghy-listing-row-or-section-context-residual@v1-candidate")
    if row["endpoint_availability_state"] == "SOURCE_LOCATOR_UNAVAILABLE":
        expected.assertion(
            "legacy-source:systematic-catalog-locator-membership",
            legacy_anchor_keys,
            semantic["field_semantics"][
                "legacy_systematic_locator_membership"]["assertion_profile"], {
                "claim_kind": "source_listed_systematic_catalog_locator_occurrence",
                "source_locator": row["source_locator"],
                "systematic_locator_kind": row["successor_record_kind"],
                "legacy_listing_anchor_count": len(legacy_anchor_keys),
                "endpoint_availability_state": "SOURCE_LOCATOR_UNAVAILABLE",
                "mtc_object_existence_asserted": False,
                "category_identity_authority_asserted": False,
                "category_equivalence_authority_asserted": False,
                "source_correctness_authority_asserted": False,
            }, "ghy-legacy-systematic-catalog-listing@v1-candidate",
            subject_level=semantic["systematic_subject_level"])
        expected.non(
            "endpoint-availability", "SOURCE_LOCATOR_UNAVAILABLE",
            ["endpoint-availability"],
            "ghy-systematic-source-locator-endpoints-unavailable@v1-candidate",
            evidence=("source_record",))
        return expected

    receipts = {value["endpoint_suffix"]: value
                for value in row["endpoint_receipts"]}
    raws = {suffix: _body_bytes(legacy_root, receipts[suffix]["body"])
            for suffix in (".html", ".m", ".std")}
    std_nodes = _std_nodes(raws[".std"])
    std_by_logical = {value["logical_path"]: value for value in std_nodes}
    exact_m_keys_by_std_key = {}
    for node in _m_nodes(raws[".m"]):
        correlation = _independent_m_correlation(std_by_logical, node)
        if node["is_container"]:
            continue
        key = "m-leaf/" + node["path"]
        expected.field(
            key, receipts[".m"]["raw_item_id"], key, node["raw"])
        if correlation == "EXACT_DECODED_VALUE_EQUALITY":
            std_node = std_by_logical[node["logical_path"]]
            exact_m_keys_by_std_key.setdefault(
                "std/" + std_node["path"], []).append(key)
        elif node["raw_tag"] != node["tag"]:
            expected.non(
                key, "SOURCE_INTEGRITY_RESIDUAL", [key],
                "ghy-mathematica-raw-key-normalization-residual@v1-candidate",
                evidence=("parse_envelope",))
        elif correlation == "DECODED_VALUE_CONFLICT":
            expected.non(
                key, "SOURCE_INTEGRITY_RESIDUAL", [key],
                "ghy-std-m-decoded-value-conflict@v1-candidate",
                evidence=("parse_envelope",))
        else:
            expected.non(
                key, "SOURCE_SEMANTICS_UNRESOLVED", [key],
                ("ghy-mathematica-path-only-correlation-unresolved@v1-candidate"
                 if correlation == "PATH_ONLY_LEAF_CORRELATION_UNRESOLVED"
                 else
                 "ghy-mathematica-leaf-absent-in-std-representation@v1-candidate"))

    top = _std_top(raws[".std"])
    by_tag = {}
    for block in top:
        by_tag.setdefault(block["tag"], []).append(block)
    std_id = by_tag.get("id", [])
    std_id_keys = []
    std_id_values = []
    for index, block in enumerate(std_id):
        suffix = "" if len(std_id) == 1 else "/%04d" % index
        key = "std/id" + suffix
        expected.field(
            key, receipts[".std"]["raw_item_id"], key, block["raw"])
        std_id_keys.append(key)
        std_id_values.append(block["value"])
    expected.assertion(
        "legacy-source:listed-mtc-record", legacy_anchor_keys + std_id_keys,
        semantic["field_semantics"]["legacy_listed_mtc_record"][
            "assertion_profile"], {
            "claim_kind": "source_listed_mtc_record_occurrence",
            "source_locator": row["source_locator"],
            "std_source_ids": std_id_values,
            "legacy_listing_anchor_count": len(legacy_anchor_keys),
            "representation_correlation_evidence_bound": True,
            "complete_over_all_mathematical_mtcs_asserted": False,
            "proof_availability_asserted": False,
            "exact_category_mapping_authority_asserted": False,
        }, "ghy-legacy-listed-mtc-record@v1-candidate")

    for tag, blocks in sorted(by_tag.items()):
        if tag == "id":
            continue
        for block_index, block in enumerate(blocks):
            suffix = "" if len(blocks) == 1 else "/%04d" % block_index
            base = "std/%s%s" % (tag, suffix)
            if tag == "central_charge":
                expected.field(base, receipts[".std"]["raw_item_id"], base, block["raw"])
                try:
                    exact_value = _fraction_text(block["value"], 8)
                except (ValueError, ZeroDivisionError):
                    expected.non(
                        base, "SOURCE_PARSE_UNRESOLVED", [base],
                        "ghy-central-charge-parse-unresolved@v1-candidate")
                else:
                    expected.assertion(
                        base, [base], semantic["field_semantics"][
                            "central_charge"]["assertion_profile"], {
                            "claim_kind": "central_charge_mod_8",
                            "source_token": block["value"],
                            "exact_value_mod_8": exact_value,
                        }, "ghy-central-charge-rational-mod-8@v1-candidate")
            elif tag == "simple":
                _simple_expected(
                    expected, block, base, receipts[".std"]["raw_item_id"],
                    semantic, exact_m_keys_by_std_key)
            elif tag == "simpleorbits":
                _orbits_expected(
                    expected, block, base, receipts[".std"]["raw_item_id"],
                    semantic, exact_m_keys_by_std_key)
            else:
                if tag == "properties":
                    leaves = [
                        (base + "/token/%04d" % index, line.encode("utf-8"))
                        for index, line in enumerate(block["lines"][1:])
                        if line.strip()]
                    if not leaves:
                        leaves = [(base, block["raw"])]
                else:
                    leaves = _leaves(block, base)
                for key, raw in leaves:
                    expected.field(
                        key, receipts[".std"]["raw_item_id"], key, raw)
                    if tag in _METADATA_TOP:
                        expected.non(
                            key, "SOURCE_METADATA_NONASSERTION", [key],
                            "ghy-source-metadata-field@v1-candidate")
                    elif tag == "conjugate":
                        expected.assertion(
                            key, [key], semantic["field_semantics"][
                                "conjugate"]["assertion_profile"], {
                                "claim_kind": "source_reported_conjugate_mtc_relation",
                                "source_conjugate_target": _marker_value(raw),
                                "category_identity_authority_asserted": False,
                                "category_equivalence_authority_asserted": False,
                                "source_correctness_authority_asserted": False,
                            }, "ghy-conjugate-source-id@v1-candidate")
                    elif tag == "discriminant":
                        rule = semantic["field_semantics"]["discriminant"]
                        token = _marker_value(raw)
                        numeric = _numeric_summary([token])
                        terminal_keys = [key] + list(
                            exact_m_keys_by_std_key.get(key, ()))
                        if numeric["terminal_disposition"] == (
                                "SCIENTIFIC_ASSERTION"):
                            expected.assertion(
                                key, terminal_keys, rule[
                                    "exact_literal_assertion_profile"], {
                                    "claim_kind": (
                                        "source_reported_totally_positive_"
                                        "cyclotomic_discriminant"),
                                    "raw_source_token": token,
                                    "raw_source_occurrence_exactly_reproduced": True,
                                    "comparison_applies_to": rule[
                                        "comparison_scope"],
                                    "classification_profile": rule[
                                        "classification_profile"],
                                    **numeric,
                                }, "ghy-discriminant-exact-literal@v1-candidate")
                        else:
                            expected.non(
                                key, numeric["terminal_disposition"],
                                terminal_keys,
                                _numeric_detail(numeric, rule),
                                evidence=("parse_envelope",))
                    elif tag == "properties":
                        token = raw.decode("utf-8").strip()
                        if token in _DEFINED_VOA_PROPERTIES:
                            expected.assertion(
                                key, [key], semantic["field_semantics"][
                                    "property_defined"]["assertion_profile"], {
                                    "claim_kind": (
                                        "source_reported_defined_voa_property"),
                                    "source_property_token": token,
                                    "source_glossary_definition": (
                                        _DEFINED_VOA_PROPERTIES[token]),
                                    "source_glossary_meaning_authenticated": True,
                                    "repo_mtc_or_umtc_profile_translation_authenticated": False,
                                    "category_equivalence_authority_asserted": False,
                                    "source_correctness_authority_asserted": False,
                                }, "ghy-defined-property-token@v1-candidate",
                                subject_level=semantic[
                                    "voa_property_subject_level"])
                        else:
                            expected.non(
                                key, "SOURCE_SEMANTICS_UNRESOLVED", [key],
                                semantic["field_semantics"][
                                    "property_undefined"]["detail_profile"])
                    elif tag == "note":
                        expected.non(
                            key, "SOURCE_SEMANTICS_UNRESOLVED", [key],
                            semantic["field_semantics"]["note"][
                                "detail_profile"])
                    elif tag == "genera":
                        expected.assertion(
                            key, [key], semantic["field_semantics"][
                                "genera"]["assertion_profile"],
                            _raw_payload(
                                tag, key, "std_marker_tree", _marker_value(raw)),
                            "ghy-std-native-field@v1-candidate")
                    elif tag in {"fusion", "modular", "group"}:
                        bad = tag == "fusion" and _brackets_bad(block["raw"])
                        expected.non(
                            key, ("SOURCE_INTEGRITY_RESIDUAL" if bad else
                                  "SOURCE_SEMANTICS_UNRESOLVED"), [key],
                            ("ghy-fusion-bracket-integrity-mismatch@v1-candidate"
                             if bad else semantic["field_semantics"][
                                 "representation_only_field"][
                                     "detail_profile"]),
                            evidence=(("parse_envelope",) if bad else ()))
                    else:
                        expected.non(
                            key, "SOURCE_SEMANTICS_UNRESOLVED", [key],
                            "ghy-present-native-field-semantics-unresolved@v1-candidate")
    for tag in _EXPECTED_TOP:
        if tag not in by_tag:
            key = "std/%s" % tag
            expected.non(
                key, "SOURCE_FIELD_ABSENT", [key],
                "ghy-std-top-field-absent@v1-candidate")
    graph = row["_representation_graph"]
    cardinality_mismatches = [
        relation for relation in graph["derived_relations"]
        if relation["relation"] == "rank_weight_cardinality_observation" and
        relation["equal"] is False]
    if len(cardinality_mismatches) > 1:
        raise GHYIndependentReplayRejected(
            "multiple rank/weight integrity relations")
    if cardinality_mismatches:
        relation_key = "integrity-relation:rank-weight-cardinality-mismatch"
        expected.non(
            relation_key, "SOURCE_INTEGRITY_RESIDUAL", [relation_key],
            "ghy-rank-weight-cardinality-mismatch@v1-candidate",
            evidence=("parse_envelope",))
    primary_id = graph["primary_id_cross_representation_observation"]
    if primary_id[
            "glossary_primary_filename_id_matches_source_locator"] is False:
        relation_key = (
            "integrity-relation:source-locator-primary-filename-id-mismatch")
        expected.non(
            relation_key, "SOURCE_INTEGRITY_RESIDUAL", [relation_key],
            "ghy-source-locator-primary-filename-id-mismatch@v1-candidate",
            evidence=("parse_envelope",))
    return expected


def _simple_expected(
        expected, block, base, raw_item_id, semantic,
        exact_m_keys_by_std_key):
    children = _children(block)
    by_tag = {}
    for child in children:
        by_tag.setdefault(child["tag"], []).append(child)
    first_rank = None
    first_weights = None
    for tag, rows in sorted(by_tag.items()):
        for index, child in enumerate(rows):
            suffix = "" if len(rows) == 1 else "/%04d" % index
            key = "%s/%s%s" % (base, tag, suffix)
            expected.field(key, raw_item_id, key, child["raw"])
            if tag == "number":
                try:
                    value = int(child["value"])
                    if value < 0:
                        raise ValueError
                except ValueError:
                    expected.non(
                        key, "SOURCE_PARSE_UNRESOLVED", [key],
                        "ghy-rank-parse-unresolved@v1-candidate")
                else:
                    first_rank = first_rank or (value, key)
                    expected.assertion(
                        key, [key], semantic["field_semantics"]["rank"][
                            "assertion_profile"], {
                            "claim_kind": "simple_object_rank", "exact_rank": value,
                            "derivation": "source_explicit_number",
                        }, "ghy-simple-object-count@v1-candidate")
            elif tag == "weights":
                tokens = [value.strip() for value in child["value"].split(",")]
                try:
                    values = [_fraction_text(value, 1) for value in tokens]
                    if not tokens or any(not value for value in tokens):
                        raise ValueError
                except (ValueError, ZeroDivisionError):
                    expected.non(
                        key, "SOURCE_PARSE_UNRESOLVED", [key],
                        "ghy-conformal-weights-parse-unresolved@v1-candidate")
                else:
                    first_weights = first_weights or (len(tokens), key)
                    expected.assertion(
                        key, [key], semantic["field_semantics"]["weights"][
                            "assertion_profile"], {
                            "claim_kind": "conformal_weights_mod_1",
                            "source_tokens": tokens,
                            "exact_values_mod_1": values,
                            "entry_count": len(tokens),
                            "twist_or_t_matrix_interpretation_asserted": False,
                        }, "ghy-conformal-weights-rational-mod-1@v1-candidate",
                        ordering="ghy-source-simple-object-order@v1-candidate")
            elif tag == "qdims":
                rule = semantic["field_semantics"]["qdims"]
                tokens = _split_numeric_sequence(child["value"])
                numeric = _numeric_summary(tokens)
                terminal_keys = [key] + list(
                    exact_m_keys_by_std_key.get(key, ()))
                if numeric["terminal_disposition"] == "SCIENTIFIC_ASSERTION":
                    expected.assertion(
                        key, terminal_keys,
                        rule["exact_literal_assertion_profile"], {
                            "claim_kind": "source_reported_quantum_dimensions",
                            "raw_source_tokens": tokens,
                            "raw_source_occurrence_exactly_reproduced": True,
                            "comparison_applies_to": rule["comparison_scope"],
                            "classification_profile": rule[
                                "classification_profile"],
                            **numeric,
                        }, "ghy-quantum-dimension-exact-literal@v1-candidate",
                        ordering="ghy-source-simple-object-order@v1-candidate")
                else:
                    expected.non(
                        key, numeric["terminal_disposition"], terminal_keys,
                        _numeric_detail(numeric, rule),
                        evidence=("parse_envelope",))
            elif tag == "note":
                expected.non(
                    key, "SOURCE_SEMANTICS_UNRESOLVED", [key],
                    semantic["field_semantics"]["note"]["detail_profile"])
            else:
                expected.non(
                    key, "SOURCE_SEMANTICS_UNRESOLVED", [key],
                    "ghy-present-field-semantics-unresolved@v1-candidate")
    for tag in ("number", "weights", "qdims"):
        if tag not in by_tag:
            key = "%s/%s" % (base, tag)
            expected.non(
                key, "SOURCE_FIELD_ABSENT", [key],
                "ghy-simple-field-absent@v1-candidate")


def _orbits_expected(
        expected, block, base, raw_item_id, semantic,
        exact_m_keys_by_std_key):
    children = [value for value in _children(block) if value["tag"] == "orbit"]
    if not children:
        expected.field(base, raw_item_id, base, block["raw"])
        expected.non(
            base, "SOURCE_PARSE_UNRESOLVED", [base],
            "ghy-simpleorbits-parse-unresolved@v1-candidate")
        return
    counts = []
    count_keys = []
    complete = True
    for orbit_index, orbit in enumerate(children):
        by_tag = {}
        for child in _children(orbit):
            by_tag.setdefault(child["tag"], []).append(child)
        for tag, rows in sorted(by_tag.items()):
            for index, child in enumerate(rows):
                suffix = "" if len(rows) == 1 else "/%04d" % index
                key = "%s/orbit/%04d/%s%s" % (base, orbit_index, tag, suffix)
                expected.field(key, raw_item_id, key, child["raw"])
                if tag == "number":
                    try:
                        value = int(child["value"])
                        if value < 0:
                            raise ValueError
                    except ValueError:
                        complete = False
                        expected.non(
                            key, "SOURCE_PARSE_UNRESOLVED", [key],
                            "ghy-orbit-count-parse-unresolved@v1-candidate")
                    else:
                        counts.append(value)
                        count_keys.append(key)
                        expected.assertion(
                            key, [key], semantic["field_semantics"][
                                "orbit_simple_object_count"]["assertion_profile"], {
                                "claim_kind": (
                                    "source_reported_simple_orbit_object_count"),
                                "orbit_index": orbit_index,
                                "exact_count": value,
                                "derivation": "source_explicit_orbit_number",
                            }, "ghy-simple-object-orbit-count@v1-candidate",
                            ordering="ghy-source-simple-orbit-order@v1-candidate")
                elif tag == "weights":
                    tokens = [value.strip() for value in child["value"].split(",")]
                    try:
                        values = [_fraction_text(value, 1) for value in tokens]
                        if not tokens or any(not value for value in tokens):
                            raise ValueError
                    except (ValueError, ZeroDivisionError):
                        expected.non(
                            key, "SOURCE_PARSE_UNRESOLVED", [key],
                            "ghy-conformal-weights-parse-unresolved@v1-candidate")
                    else:
                        expected.assertion(
                            key, [key], semantic["field_semantics"]["weights"][
                                "assertion_profile"], {
                                "claim_kind": "conformal_weights_mod_1",
                                "orbit_index": orbit_index,
                                "source_tokens": tokens,
                                "exact_values_mod_1": values,
                                "entry_count": len(tokens),
                                "twist_or_t_matrix_interpretation_asserted": False,
                            }, "ghy-conformal-weights-rational-mod-1@v1-candidate",
                            ordering="ghy-source-simple-orbit-order@v1-candidate")
                elif tag == "qdims":
                    rule = semantic["field_semantics"]["qdims"]
                    tokens = _split_numeric_sequence(child["value"])
                    numeric = _numeric_summary(tokens)
                    terminal_keys = [key] + list(
                        exact_m_keys_by_std_key.get(key, ()))
                    if numeric["terminal_disposition"] == (
                            "SCIENTIFIC_ASSERTION"):
                        expected.assertion(
                            key, terminal_keys, rule[
                                "exact_literal_assertion_profile"], {
                                "claim_kind": "source_reported_quantum_dimensions",
                                "orbit_index": orbit_index,
                                "raw_source_tokens": tokens,
                                "raw_source_occurrence_exactly_reproduced": True,
                                "comparison_applies_to": rule[
                                    "comparison_scope"],
                                "classification_profile": rule[
                                    "classification_profile"],
                                **numeric,
                            }, "ghy-quantum-dimension-exact-literal@v1-candidate",
                            ordering="ghy-source-simple-orbit-order@v1-candidate")
                    else:
                        expected.non(
                            key, numeric["terminal_disposition"], terminal_keys,
                            _numeric_detail(numeric, rule),
                            evidence=("parse_envelope",))
                else:
                    expected.non(
                        key, "SOURCE_SEMANTICS_UNRESOLVED", [key],
                        "ghy-present-field-semantics-unresolved@v1-candidate")
        for tag in ("number", "weights", "qdims"):
            if tag not in by_tag:
                if tag == "number":
                    complete = False
                key = "%s/orbit/%04d/%s" % (base, orbit_index, tag)
                expected.non(
                    key, "SOURCE_FIELD_ABSENT", [key],
                    "ghy-simple-orbit-field-absent@v1-candidate")


def _reference_bytes(candidate, reference):
    raw = candidate.artifact_bytes(reference["artifact_id"])
    if NATIVE.artifact_reference(
            reference["artifact_schema"], raw,
            media_type=reference["media_type"]) != reference:
        raise GHYIndependentReplayRejected("candidate artifact bytes changed")
    return raw


def _compare_candidate(
        candidate, universe, projection, row, parse_projection,
        representation_graph, expected, semantic_raw,
        old_glossary, adapter_contract_raw):
    profile = candidate.profile
    NATIVE.validate_profile(profile)
    NATIVE.validate_artifact_closure(profile, candidate.artifact_closure())
    body = profile["body"]
    occurrence = body["source_occurrence"]
    if (
            occurrence["source_id"] != "gannon_hoehn" or
            occurrence["source_local_occurrence_id"] !=
            row["source_local_occurrence_id"] or
            occurrence["locator"] != NATIVE.build_source_locator(
                "SOURCE_LOCAL_LOGICAL_KEY",
                "legacy-listing-locator/" + row["source_locator"])
            or _reference_bytes(candidate, occurrence["source_snapshot"]) !=
            CI.canonical_bytes(universe["body"]["snapshot"])
            or _reference_bytes(candidate, occurrence["source_record"]) !=
            CI.canonical_bytes(_legacy_successor_record(row))):
        raise GHYIndependentReplayRejected("source occurrence is not independent")
    bindings = body["bindings"]
    if _reference_bytes(candidate, bindings["source_schema"]) != old_glossary:
        raise GHYIndependentReplayRejected(
            "legacy glossary source-schema bytes changed")
    if _reference_bytes(candidate, bindings["semantic_profile"]) != semantic_raw:
        raise GHYIndependentReplayRejected("semantic policy bytes changed")
    if _reference_bytes(
            candidate, bindings["source_adapter"]) != adapter_contract_raw:
        raise GHYIndependentReplayRejected(
            "legacy declarative adapter contract bytes changed")

    receipts = {value["endpoint_suffix"]: value
                for value in row["endpoint_receipts"]}
    projection_fields = {"listing_anchor_count": len(row["listing_anchors"])}
    if row["endpoint_availability_state"] == "SOURCE_PRESENT":
        projection_fields = parse_projection
    parse_expected = {
        "schema": PARSE_ENVELOPE_SCHEMA,
        "legacy_source_universe_id": projection["body"][
            "legacy_source_universe_id"],
        "legacy_capture_id": projection["body"]["legacy_capture_id"],
        "legacy_record_id": row["legacy_record_id"],
        "source_locator": row["source_locator"],
        "successor_record_kind": row["successor_record_kind"],
        "endpoint_availability_state": row["endpoint_availability_state"],
        "temporal_scope": "legacy_capture_only",
        "field_projection": projection_fields,
        "representation_evidence_graph": representation_graph,
    }
    if _reference_bytes(candidate, bindings["parse_envelope"]) != CI.canonical_bytes(
            parse_expected):
        raise GHYIndependentReplayRejected("parse envelope changed")

    actual_fields = {
        value["source_field_occurrence_key"]: value
        for value in body["raw_fields"]}
    if set(actual_fields) != set(expected.fields):
        raise GHYIndependentReplayRejected("raw-field inventory is incomplete")
    for key, (raw_item_id, locator, raw) in expected.fields.items():
        field = actual_fields[key]
        if (
                field["raw_item_id"] != raw_item_id or
                field["field_locator"] != NATIVE.build_field_locator(
                    "source-specific-logical-key@v1", locator) or
                _reference_bytes(candidate, field["raw_field_artifact"]) != raw):
            raise GHYIndependentReplayRejected("raw field changed at " + key)
    actual_items = {value["native_item_key"]: value for value in body["items"]}
    if set(actual_items) != set(expected.items):
        raise GHYIndependentReplayRejected("native-item inventory is incomplete")
    terminal_counts = Counter(
        raw_id for value in actual_items.values()
        for raw_id in value["raw_field_ids"])
    if (
            set(terminal_counts) != {
                value["raw_field_id"] for value in actual_fields.values()} or
            any(value != 1 for value in terminal_counts.values())):
        raise GHYIndependentReplayRejected(
            "raw leaf occurrence lacks one independent terminal disposition")
    field_ids = {key: value["raw_field_id"] for key, value in actual_fields.items()}
    for key, rule in expected.items.items():
        item = actual_items[key]
        if (
                item["item_kind"] != rule["kind"] or
                item["source_field_occurrence_keys"] != rule["fields"] or
                item["raw_field_ids"] != sorted(
                    field_ids[value] for value in rule["fields"]
                    if value in field_ids)):
            raise GHYIndependentReplayRejected("native item changed at " + key)
        if rule["kind"] == "SCIENTIFIC_ASSERTION":
            assertion = item["assertion"]
            payload = _json(
                _reference_bytes(candidate, assertion["assertion_payload"]),
                "GHY assertion payload")
            na = NATIVE.explicit_profiles("NOT_APPLICABLE")
            expected_ordering = (
                na if rule["ordering"] is None else
                NATIVE.explicit_profiles("DECLARED", [rule["ordering"]]))
            expected_subject_level = (rule["subject_level"] or
                                      "ghy-listed-mtc-source-occurrence@v1-candidate")
            if (
                    assertion["assertion_profile"] != rule["profile"] or
                    payload != rule["payload"] or
                    assertion["subject"] != {
                        "subject_level": expected_subject_level,
                        "source_subject_key": row["legacy_record_id"]} or
                    assertion["epistemic_qualifier"] !=
                    "source-explicit-assertion@v1-candidate" or
                    assertion["conventions"] != NATIVE.explicit_profiles(
                        "DECLARED", [rule["convention"]]) or
                    assertion["units"] != na or
                    assertion["coordinate_ordering"] != expected_ordering or
                    assertion["comparison_mode"] != rule["comparison_mode"]):
                raise GHYIndependentReplayRejected(
                    "scientific assertion semantics changed at " + key)
        else:
            non = item["non_assertion"]
            expected_evidence = []
            for role in rule["evidence_roles"]:
                reference = (
                    occurrence["source_record"] if role == "source_record" else
                    bindings["parse_envelope"])
                expected_evidence.append(reference)
            expected_evidence.sort(key=lambda value: value["artifact_id"])
            if (
                    non["state"] != rule["kind"] or
                    non["detail_profile"] != rule["detail"] or
                    non["evidence_artifacts"] != expected_evidence):
                raise GHYIndependentReplayRejected(
                    "non-assertion semantics changed at " + key)
    return profile


def _current_occurrence_id(capture_id, key):
    return "gannon_hoehn:current-support-sha256-" + _sha(CI.canonical_bytes([
        "autotqft-ghy-current-support-occurrence@v1", capture_id, key]))


def _oracle_artifact(artifacts, schema, raw, media_type="application/json"):
    reference = NATIVE.artifact_reference(schema, raw, media_type=media_type)
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise GHYIndependentReplayRejected("oracle artifact aliases bytes")
    artifacts[reference["artifact_id"]] = raw
    return reference


def _oracle_payload(artifacts, body):
    return _oracle_artifact(
        artifacts, PAYLOAD_SCHEMA,
        CI.canonical_bytes({"schema": PAYLOAD_SCHEMA, **body}))


def _oracle_field(
        artifacts, occurrence, bindings, key, raw_item_id, locator, raw):
    reference = _oracle_artifact(
        artifacts, "ghy-source-raw-field@v1-candidate", raw, "text/plain")
    return NATIVE.build_raw_field(
        occurrence, bindings, key, raw_item_id,
        NATIVE.build_field_locator("source-specific-logical-key@v1", locator),
        reference)


def _oracle_assertion(
        occurrence, bindings, fields, *, key, profile, payload,
        subject_level, source_subject_key, convention, ordering=None):
    fields = fields if isinstance(fields, list) else [fields]
    na = NATIVE.explicit_profiles("NOT_APPLICABLE")
    return NATIVE.build_assertion_item(
        occurrence, bindings, key,
        [value["source_field_occurrence_key"] for value in fields],
        [value["raw_field_id"] for value in fields],
        assertion_profile=profile, assertion_payload=payload,
        subject_level=subject_level, source_subject_key=source_subject_key,
        epistemic_qualifier="source-explicit-assertion@v1-candidate",
        conventions=NATIVE.explicit_profiles("DECLARED", [convention]),
        units=na,
        coordinate_ordering=(na if ordering is None else
                             NATIVE.explicit_profiles("DECLARED", [ordering])),
        comparison_mode="EXACT_EQUALITY_REQUIRED")


def _oracle_non(occurrence, bindings, field, key, detail):
    return NATIVE.build_non_assertion_item(
        occurrence, bindings, key, "SOURCE_METADATA_NONASSERTION",
        [field["source_field_occurrence_key"]], [field["raw_field_id"]],
        detail_profile=detail)


def _oracle_base(
        projection, source_record, occurrence_key, locator, parse_body,
        semantic_raw, query_raw, primary_raw):
    support = projection["body"]["current_semantic_support"]
    capture_id = projection["body"]["current_semantic_support_capture_id"]
    artifacts = {}
    snapshot_raw = CI.canonical_bytes({
        "schema": "ghy-current-semantic-support-snapshot@v1-candidate",
        "capture_id": capture_id, "support": support,
        "historical_enrichment_permitted": False,
    })
    snapshot = _oracle_artifact(
        artifacts, "ghy-current-semantic-support-snapshot@v1-candidate",
        snapshot_raw)
    record = _oracle_artifact(
        artifacts, source_record["schema"], CI.canonical_bytes(source_record))
    occurrence = NATIVE.build_source_occurrence(
        "gannon_hoehn", _current_occurrence_id(capture_id, occurrence_key),
        NATIVE.build_source_locator("SOURCE_LOCAL_LOGICAL_KEY", locator),
        snapshot, record)
    bindings = {
        "parse_envelope": _oracle_artifact(
            artifacts, parse_body["schema"], CI.canonical_bytes(parse_body)),
        "source_schema": _oracle_artifact(
            artifacts, SUPPORT_CAPTURE.QUERY_SCHEMA, query_raw),
        "source_adapter": _oracle_artifact(
            artifacts, CURRENT_ADAPTER_CONTRACT_SCHEMA, primary_raw),
        "semantic_profile": _oracle_artifact(
            artifacts, SEMANTIC_SCHEMA, semantic_raw),
    }
    return artifacts, occurrence, bindings


def _oracle_finish(artifacts, occurrence, bindings, fields, items):
    raw_ids = [value["raw_field_id"] for value in fields]
    references = Counter(
        raw_id for item in items for raw_id in item["raw_field_ids"])
    if (
            len(raw_ids) != len(set(raw_ids)) or
            set(references) != set(raw_ids) or
            any(count != 1 for count in references.values())):
        raise GHYIndependentReplayRejected(
            "current oracle raw fields lack a unique terminal partition")
    profile = NATIVE.build_profile(
        source_occurrence=occurrence, bindings=bindings,
        raw_fields=fields, items=items,
        adapter_declared_native_item_keys=sorted(
            value["native_item_key"] for value in items),
        adapter_declared_raw_field_occurrence_keys=sorted(
            value["source_field_occurrence_key"] for value in fields),
        adapter_declared_source_field_occurrence_keys=sorted({
            key for value in items
            for key in value["source_field_occurrence_keys"]}))
    return CI.canonical_bytes(profile), artifacts


def _oracle_current_membership(
        projection, row, support_bytes, semantic, semantic_raw,
        query_raw, primary_raw):
    if not row["current_total_catalog_membership"]:
        raise GHYIndependentReplayRejected("locator is not a current MTC member")
    capture_id = projection["body"]["current_semantic_support_capture_id"]
    anchor = row["current_total_catalog_anchor"]
    snippets = _anchors_for(
        support_bytes["complete_mtc_list"], row["source_locator"])
    if len(snippets) != 1:
        raise GHYIndependentReplayRejected("current membership is not unique")
    source_record = {
        "schema": "ghy-current-mtc-membership-record@v1-candidate",
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "external_union_membership_authority": False,
        "legacy_denominator_record_count": projection["body"][
            "legacy_denominator_record_count"],
        "capture_id": capture_id,
        "source_locator": row["source_locator"],
        "current_total_catalog_anchor": anchor,
        "cross_time_legacy_record_id": row["legacy_record_id"],
        "cross_time_relation_role": "exact_locator_equality_only",
        "category_identity_authority": False,
        "historical_enrichment_authority": False,
    }
    parse_body = {
        "schema": "ghy-current-mtc-membership-parse-envelope@v1-candidate",
        "capture_id": capture_id, "source_locator": row["source_locator"],
        "anchor_occurrence_count": 1,
        "current_pages_added_to_legacy_capture": False,
    }
    artifacts, occurrence, bindings = _oracle_base(
        projection, source_record,
        "total-catalog-membership/" + row["source_locator"],
        "current-support/total-catalog-membership/" + row["source_locator"],
        parse_body, semantic_raw, query_raw, primary_raw)
    field = _oracle_field(
        artifacts, occurrence, bindings, "total-catalog/membership-anchor",
        anchor["request_id"], "current-total-mtc/%s" % row["source_locator"],
        snippets[0])
    payload = _oracle_payload(artifacts, {
        "claim_kind": "source_listed_mtc_occurrence",
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "external_union_membership_authority_asserted": False,
        "source_locator": row["source_locator"],
        "current_total_catalog_membership": True,
        "complete_over_all_mathematical_mtcs_asserted": False,
        "proof_availability_asserted": False,
        "exact_category_mapping_authority_asserted": False,
    })
    item = _oracle_assertion(
        occurrence, bindings, field, key="total-catalog:mtc-membership",
        profile=semantic["field_semantics"][
            "current_total_catalog_membership"]["assertion_profile"],
        payload=payload,
        subject_level=semantic["current_support_subject_level"],
        source_subject_key=row["source_locator"],
        convention="ghy-current-total-catalog-membership@v1-candidate")
    return _oracle_finish(
        artifacts, occurrence, bindings, [field], [item])


def _oracle_current_global(
        projection, support_bytes, semantic, semantic_raw, query_raw,
        primary_raw):
    support = projection["body"]["current_semantic_support"]
    capture_id = projection["body"]["current_semantic_support_capture_id"]
    locators = sorted(
        value["source_locator"] for value in projection["body"]["records"]
        if value["current_total_catalog_membership"])
    set_digest = _sha(CI.canonical_bytes(locators))
    source_record = {
        "schema": "ghy-current-semantic-support-global-record@v1-candidate",
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "external_union_membership_authority": False,
        "legacy_denominator_record_count": projection["body"][
            "legacy_denominator_record_count"],
        "capture_id": capture_id, "support": support,
        "current_total_catalog_locators": locators,
        "current_total_catalog_locator_count": len(locators),
        "current_total_catalog_locator_set_sha256": set_digest,
        "current_pages_added_to_legacy_capture": False,
        "category_identity_authority": False,
    }
    parse_body = {
        "schema": "ghy-current-semantic-support-global-parse-envelope@v1-candidate",
        "capture_id": capture_id,
        "support_roles": sorted(support_bytes),
        "current_total_catalog_locator_count": len(locators),
        "current_pages_added_to_legacy_capture": False,
    }
    artifacts, occurrence, bindings = _oracle_base(
        projection, source_record, "semantic-support-global",
        "current-support/semantic-support-global", parse_body,
        semantic_raw, query_raw, primary_raw)
    response_by_role = {value["resource_role"]: value
                        for value in support["responses"]}
    fields = []
    items = []
    whole = {}
    for role in sorted(support_bytes):
        if role == "known_mtc_isomorphisms":
            continue
        key = "support-page/%s" % role
        response = response_by_role[role]
        field = _oracle_field(
            artifacts, occurrence, bindings, key, response["request_id"],
            "current-support-page/" + response["relative_url"],
            support_bytes[role])
        fields.append(field)
        whole[role] = field
    for role, detail in (
            ("database_homepage", "ghy-current-homepage-role-metadata@v1-candidate"),
            ("mtc_glossary", "ghy-current-glossary-semantics-metadata@v1-candidate"),
            ("correctness_notice", "ghy-source-correctness-and-proof-availability-qualification@v1-candidate"),
            ("known_bugs", "ghy-known-numeric-approximation-limitations@v1-candidate")):
        items.append(_oracle_non(
            occurrence, bindings, whole[role], "support-page:%s" % role,
            detail))
    status_payload = _oracle_payload(artifacts, {
        "claim_kind": "source_reported_current_catalog_scope",
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "external_union_membership_authority_asserted": False,
        "source_scope_text": "currently_only_unitary_rational_voas_and_mtcs",
        "quantified_membership_set": "current_total_catalog_membership_set",
        "membership_locator_count": len(locators),
        "membership_locator_set_sha256": set_digest,
        "repo_compatible_unitary_ribbon_profile_asserted": False,
        "translation_hypotheses_authenticated": False,
        "source_correctness_authority_asserted": False,
    })
    items.append(_oracle_assertion(
        occurrence, bindings,
        [whole["database_status"], whole["complete_mtc_list"]],
        key="support-page:current-catalog-scope",
        profile=semantic["field_semantics"]["current_database_scope"][
            "assertion_profile"], payload=status_payload,
        subject_level=semantic["current_support_subject_level"],
        source_subject_key="current-total-catalog-membership-set",
        convention="ghy-current-database-status-scope@v1-candidate"))
    isomorphism_raw = support_bytes["known_mtc_isomorphisms"]
    isomorphism_lines = isomorphism_raw.splitlines(keepends=True)
    if not isomorphism_lines:
        isomorphism_lines = [b""]
    if b"".join(isomorphism_lines) != isomorphism_raw:
        raise GHYIndependentReplayRejected(
            "current isomorphism line partition does not restore the page")
    for index, line in enumerate(isomorphism_lines):
        key = "known-mtc-isomorphism/line/%04d" % index
        field = _oracle_field(
            artifacts, occurrence, bindings, key,
            response_by_role["known_mtc_isomorphisms"]["request_id"], key,
            line)
        fields.append(field)
        if not line.strip():
            items.append(_oracle_non(
                occurrence, bindings, field,
                "known-mtc-isomorphism:blank-line:%04d" % index,
                ("ghy-known-mtc-isomorphism-blank-line-metadata@"
                 "v1-candidate")))
            continue
        try:
            ids = [
                value.strip()
                for value in line.decode("utf-8").strip().split(",")
            ]
        except UnicodeDecodeError as exc:
            raise GHYIndependentReplayRejected(
                "current isomorphism line is not UTF-8") from exc
        if len(ids) < 2 or any(not value for value in ids):
            raise GHYIndependentReplayRejected(
                "current isomorphism line is not a relation group")
        payload = _oracle_payload(artifacts, {
            "claim_kind": "source_reported_mtc_isomorphism_group",
            "source_ids": ids,
            "exact_category_mapping_authority_asserted": False,
            "category_equivalence_authority_asserted": False,
            "source_correctness_authority_asserted": False,
        })
        items.append(_oracle_assertion(
            occurrence, bindings, field,
            key="known-mtc-isomorphism:group:%04d" % index,
            profile=semantic["field_semantics"]["id_secondary"][
                "assertion_profile"], payload=payload,
            subject_level=semantic["current_support_subject_level"],
            source_subject_key="known-mtc-isomorphisms/group/%04d" % index,
            convention="ghy-known-mtc-isomorphism-list@v1-candidate"))
    return _oracle_finish(artifacts, occurrence, bindings, fields, items)


def _compare_oracle(candidate, expected_raw, expected_artifacts):
    NATIVE.validate_artifact_closure(candidate.profile, candidate.artifact_closure())
    if (
            candidate.profile_raw != expected_raw or
            candidate.artifact_closure() != expected_artifacts):
        raise GHYIndependentReplayRejected(
            "current-support candidate differs from independent replay")
    return candidate.profile


class GHYCurrentSupportIndependentReplaySession:
    """Independent replay for the separately timed current annex only."""

    def __init__(
            self, universe, *, legacy_capture_root, artifact_root,
            source_registry, current_semantic_support_root,
            semantic_profile_path=SEMANTIC_PROFILE_PATH,
            adapter_contract_path=CURRENT_ADAPTER_CONTRACT_PATH):
        exact = CI.loads_exact_json(CI.canonical_json(universe))
        (projection, semantic, semantic_raw, query_raw, support_bytes,
         old_glossary) = (
            reconstruct_current_support_annex_projection(
                exact, legacy_capture_root=legacy_capture_root,
                artifact_root=artifact_root, source_registry=source_registry,
                current_semantic_support_root=current_semantic_support_root,
                semantic_profile_path=semantic_profile_path))
        self._universe = exact
        self._projection = projection
        self._semantic = semantic
        self._semantic_raw = semantic_raw
        self._query_raw = query_raw
        self._support_bytes = support_bytes
        self._old_glossary = old_glossary
        self._legacy_root = os.path.realpath(legacy_capture_root)
        contract = _json(_read(adapter_contract_path), "current adapter contract")
        if (
                contract.get("schema") != CURRENT_ADAPTER_CONTRACT_SCHEMA or
                contract.get("annex_role") != "VALIDATION_SUPPORT_ANNEX" or
                contract.get("claim_boundaries", {}).get(
                    "external_union_membership_authority") is not False or
                any(contract.get("claim_boundaries", {}).values())):
            raise GHYIndependentReplayRejected(
                "current adapter contract boundary changed")
        self._primary_path = adapter_contract_path
        self._records = {}
        for value in projection["body"]["records"]:
            row = CI.loads_exact_json(CI.canonical_json(value))
            row["_support"] = projection["body"]["current_semantic_support"]
            if row["endpoint_availability_state"] == "SOURCE_PRESENT":
                receipts = {item["endpoint_suffix"]: item
                            for item in row["endpoint_receipts"]}
                std_raw = _body_bytes(self._legacy_root, receipts[".std"]["body"])
                m_raw = _body_bytes(self._legacy_root, receipts[".m"]["body"])
                html_raw = _body_bytes(self._legacy_root, receipts[".html"]["body"])
                std_nodes = _std_nodes(std_raw)
                m_nodes = _m_nodes(m_raw)
                html_sections = _html_sections(html_raw)
                row["_parse_projection"] = {
                    "listing_anchor_count": len(row["listing_anchors"]),
                    "std_top_fields": [item["tag"] for item in _std_top(std_raw)],
                    "std_marker_node_count": len(std_nodes),
                    "std_container_node_count": sum(
                        value["is_container"] for value in std_nodes),
                    "m_id_count": len(_m_ids(m_raw)),
                    "m_nonroot_named_node_count": len(m_nodes),
                    "html_primary_id": _html_id(html_raw)[0],
                    "html_field_section_count": len(html_sections),
                }
            else:
                row["_parse_projection"] = {
                    "listing_anchor_count": len(row["listing_anchors"])}
            self._records[row["legacy_record_id"]] = row

    @property
    def projection(self):
        return CI.loads_exact_json(CI.canonical_json(self._projection))

    def supported_record_ids(self):
        return tuple(sorted(self._records))

    def current_membership_locators(self):
        return tuple(sorted(
            value["source_locator"] for value in self._records.values()
            if value["current_total_catalog_membership"]))

    def replay_current_global(self, candidate):
        expected_raw, expected_artifacts = _oracle_current_global(
            self._projection, self._support_bytes, self._semantic,
            self._semantic_raw, self._query_raw, _read(self._primary_path))
        return _compare_oracle(candidate, expected_raw, expected_artifacts)

    def replay_current_membership(self, source_locator, candidate):
        rows = [value for value in self._records.values()
                if value["source_locator"] == source_locator]
        if len(rows) != 1:
            raise GHYIndependentReplayRejected(
                "current membership locator is absent or aliased")
        row = {key: value for key, value in rows[0].items()
               if key not in {"_support", "_parse_projection"}}
        expected_raw, expected_artifacts = _oracle_current_membership(
            self._projection, row, self._support_bytes, self._semantic,
            self._semantic_raw, self._query_raw, _read(self._primary_path))
        return _compare_oracle(candidate, expected_raw, expected_artifacts)

    def replay_current_memberships(self, candidates):
        if not isinstance(candidates, dict):
            raise GHYIndependentReplayRejected(
                "current membership batch is not a locator map")
        return {key: self.replay_current_membership(key, candidates[key])
                for key in sorted(candidates)}

    def replay(self, record_id, candidate):
        raise GHYIndependentReplayRejected(
            "current validation-support replay cannot replay legacy profiles")

    def replay_many(self, candidates):
        raise GHYIndependentReplayRejected(
            "current validation-support replay cannot replay legacy profiles")


class GHYIndependentReplaySession:
    """Independent legacy-only reconstruction and terminal-partition replay."""

    def __init__(
            self, universe, *, legacy_capture_root, artifact_root,
            source_registry,
            semantic_profile_path=LEGACY_SEMANTIC_PROFILE_PATH,
            adapter_contract_path=LEGACY_ADAPTER_CONTRACT_PATH):
        exact = CI.loads_exact_json(CI.canonical_json(universe))
        projection, semantic, semantic_raw, glossary = (
            reconstruct_legacy_projection(
                exact, legacy_capture_root=legacy_capture_root,
                artifact_root=artifact_root, source_registry=source_registry,
                semantic_profile_path=semantic_profile_path))
        adapter_raw = _read(adapter_contract_path)
        adapter = _json(adapter_raw, "legacy adapter contract")
        if (
                adapter.get("schema") != LEGACY_ADAPTER_CONTRACT_SCHEMA or
                adapter.get("source_id") != "gannon_hoehn" or
                adapter.get("temporal_scope") != "legacy_capture_only" or
                any(adapter.get("claim_boundaries", {}).values()) or
                adapter.get("claim_boundaries", {}).get(
                    "current_support_dependency") is not False):
            raise GHYIndependentReplayRejected(
                "legacy adapter contract boundary changed")
        self._universe = exact
        self._projection = projection
        self._semantic = semantic
        self._semantic_raw = semantic_raw
        self._glossary = glossary
        self._adapter_raw = adapter_raw
        self._legacy_root = os.path.realpath(legacy_capture_root)
        self._records = {}
        for value in projection["body"]["records"]:
            row = CI.loads_exact_json(CI.canonical_json(value))
            if row["endpoint_availability_state"] == "SOURCE_PRESENT":
                receipts = {item["endpoint_suffix"]: item
                            for item in row["endpoint_receipts"]}
                raws = {suffix: _body_bytes(
                    self._legacy_root, receipts[suffix]["body"])
                    for suffix in (".html", ".m", ".std")}
                std_nodes = _std_nodes(raws[".std"])
                m_nodes = _m_nodes(raws[".m"])
                html_nodes = _html_sections(raws[".html"])
                row["_parse_projection"] = {
                    "listing_anchor_count": len(row["listing_anchors"]),
                    "std_top_fields": [item["tag"]
                                       for item in _std_top(raws[".std"])],
                    "std_marker_node_count": len(std_nodes),
                    "std_container_node_count": sum(
                        item["is_container"] for item in std_nodes),
                    "m_id_count": len(_m_ids(raws[".m"])),
                    "m_nonroot_named_node_count": len(m_nodes),
                    "html_primary_id": _html_id(raws[".html"])[0],
                    "html_field_section_count": len(html_nodes),
                }
                row["_representation_graph"] = (
                    _independent_representation_graph(
                        raws, std_nodes, m_nodes, html_nodes,
                        row["source_locator"]))
            else:
                row["_parse_projection"] = {
                    "listing_anchor_count": len(row["listing_anchors"])}
                row["_representation_graph"] = None
            self._records[row["legacy_record_id"]] = row

    @property
    def projection(self):
        return CI.loads_exact_json(CI.canonical_json(self._projection))

    def supported_record_ids(self):
        return tuple(sorted(self._records))

    def replay(self, record_id, candidate):
        try:
            row = self._records[record_id]
        except KeyError as exc:
            raise GHYIndependentReplayRejected(
                "record is outside legacy replay") from exc
        clean = {key: value for key, value in row.items()
                 if not key.startswith("_")}
        expected = _expected_inventory(
            row, self._universe, self._legacy_root, self._semantic)
        return _compare_candidate(
            candidate, self._universe, self._projection, clean,
            row["_parse_projection"], row["_representation_graph"], expected,
            self._semantic_raw, self._glossary, self._adapter_raw)

    def replay_many(self, candidates):
        if not isinstance(candidates, dict):
            raise GHYIndependentReplayRejected("replay batch is not an ID map")
        if any(not isinstance(key, str) for key in candidates):
            raise GHYIndependentReplayRejected("replay batch has an invalid ID")
        return {key: self.replay(key, candidates[key])
                for key in sorted(candidates)}


def replay_record_profile(
        universe, record_id, candidate, *, legacy_capture_root, artifact_root,
        source_registry,
        semantic_profile_path=LEGACY_SEMANTIC_PROFILE_PATH,
        adapter_contract_path=LEGACY_ADAPTER_CONTRACT_PATH):
    """Standalone legacy-only independent replay oracle."""
    return GHYIndependentReplaySession(
        universe, legacy_capture_root=legacy_capture_root,
        artifact_root=artifact_root, source_registry=source_registry,
        semantic_profile_path=semantic_profile_path,
        adapter_contract_path=adapter_contract_path).replay(record_id, candidate)
