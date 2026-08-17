"""Lossless successor native-claim profiles for the pinned GHY universe.

The legacy GHY capture and its 677-record source universe are immutable input
artifacts.  This module gives every legacy occurrence a digest logical ID,
preserves its original record, raw-item set, endpoint receipts, and exact
listing anchors, and overlays a separately captured seven-page *current*
semantic-support observation.  The current pages never become legacy bytes.

The adapter inventories fields independently.  In particular, a malformed
rank/weight cardinality does not erase either source assertion.  GHY weights
are conformal weights modulo one, not twists or a T matrix.  Glossary-defined
fields remain source scientific assertions, but their exact raw bytes never
stand in for unresolved representation translation or numeric precision
certification.  No profile grants category identity, equivalence, source
correctness, external-error, admission, writer, or product authority.
"""

from collections import Counter
from fractions import Fraction
from html.parser import HTMLParser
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
SEMANTIC_AUTHORITY = (
    "candidate_ghy_source_semantics_no_historical_enrichment_no_category_"
    "reference_no_novelty_no_mapping_no_equivalence_no_external_error_no_"
    "writer_no_product")
PROJECTION_SCHEMA = "ghy-native-successor-projection@v1-candidate"
PROJECTION_AUTHORITY = (
    "candidate_lossless_ghy_successor_projection_no_historical_enrichment_"
    "no_source_correctness_no_mapping_no_equivalence_no_external_error_no_"
    "writer_no_product")
PARSE_ENVELOPE_SCHEMA = "ghy-native-claim-parse-envelope@v1-candidate"
ASSERTION_PAYLOAD_SCHEMA = "ghy-source-assertion-payload@v1-candidate"

LEGACY_SEMANTIC_SCHEMA = "ghy-legacy-native-claim-semantics@v1-candidate"
LEGACY_SEMANTIC_AUTHORITY = (
    "candidate_ghy_legacy_source_semantics_no_historical_enrichment_no_"
    "category_reference_no_novelty_no_mapping_no_equivalence_no_external_"
    "error_no_writer_no_product")
LEGACY_PROJECTION_SCHEMA = (
    "ghy-native-legacy-successor-projection@v1-candidate")
LEGACY_PROJECTION_AUTHORITY = (
    "candidate_lossless_ghy_legacy_successor_projection_no_current_support_"
    "no_source_correctness_no_mapping_no_equivalence_no_external_error_no_"
    "writer_no_product")
LEGACY_ADAPTER_CONTRACT_SCHEMA = (
    "ghy-legacy-native-adapter-contract@v1-candidate")
CURRENT_ADAPTER_CONTRACT_SCHEMA = (
    "ghy-current-support-adapter-contract@v1-candidate")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
SEMANTIC_PROFILE_PATH = os.path.join(
    _REPO, "sources", "ghy_native_claim_semantics_v1_candidate.json")
SEMANTIC_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_native_claim_semantics_v1_candidate.schema.json")
PROJECTION_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_native_successor_projection_v1_candidate.schema.json")
LEGACY_SEMANTIC_PROFILE_PATH = os.path.join(
    _REPO, "sources", "ghy_legacy_native_claim_semantics_v1_candidate.json")
LEGACY_SEMANTIC_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "ghy_legacy_native_claim_semantics_v1_candidate.schema.json")
LEGACY_ADAPTER_CONTRACT_PATH = os.path.join(
    _REPO, "sources", "ghy_legacy_native_adapter_contract_v1_candidate.json")
CURRENT_ADAPTER_CONTRACT_PATH = os.path.join(
    _REPO, "sources", "ghy_current_support_adapter_contract_v1_candidate.json")

_WZW_LOCATOR = re.compile(r"^km[A-G][0-9]+_[0-9]+$")
_TOP_MARKER = re.compile(r"^%([A-Za-z0-9_]+)\s*$")
_CHILD_MARKER = re.compile(r"^%%([A-Za-z0-9_]+)\s*$")
_ORBIT_CHILD_MARKER = re.compile(r"^%%%([A-Za-z0-9_]+)\s*$")
_QUOTED = re.compile(r'"((?:[^"\\]|\\.)*)"')
_INTEGER_LITERAL = re.compile(r"^[+-]?[0-9]+$")
_RATIONAL_LITERAL = re.compile(r"^[+-]?[0-9]+/[0-9]+$")
_DECIMAL_LITERAL = re.compile(
    r"^[+-]?(?:[0-9]+\.[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?$")
_EXACT_EXPRESSION_CHARS = re.compile(r"^[A-Za-z0-9_#&+*/^(),\[\] \t-]+$")
_MATHEMATICA_ROOT = re.compile(
    r"Root\[[+\-0-9*#^ \t]+&\s*,\s*[1-9][0-9]*\s*,\s*0\s*\]")
_HTML_PRIMARY_ID = re.compile(
    rb"<LI><B>\s*id\s*</B>\s*<UL><LI><A[^>]*>([^<]+)</A>",
    flags=re.IGNORECASE | re.DOTALL)
_EXPECTED_TOP_FIELDS = (
    "id", "name", "conjugate", "central_charge", "discriminant",
    "group", "simple", "simpleorbits", "properties", "modular",
    "fusion", "genera", "references", "source", "note")
_METADATA_TOP_FIELDS = {"name", "references", "source"}
_DEFINED_VOA_PROPERTIES = {
    "unitary": (
        "source_reports_a_real_form_with_positive_definite_invariant_"
        "bilinear_form"),
    "self-conjugate": "source_reports_equals_to_conjugate_mtc",
}


class GHYNativeClaimRejected(ValueError):
    """The exact GHY successor projection or native inventory failed closed."""


class GHYNativeClaimOperationalUnavailable(GHYNativeClaimRejected):
    """A configured local capture is unavailable; this is not a source verdict."""


def _read(path):
    with open(path, "rb") as handle:
        return handle.read()


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _exact_json(raw, label):
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise GHYNativeClaimRejected(label + " is not exact JSON") from exc


def _artifact_binding(schema, raw):
    return {"schema": schema, "byte_count": len(raw), "sha256": _sha256(raw)}


def _body_binding(raw, relative):
    return {"file": relative, "byte_length": len(raw), "sha256": _sha256(raw)}


def _bound_body(root, binding, label):
    relative = binding["file"]
    if (
            not isinstance(relative, str) or not relative or
            relative.startswith("/") or "\\" in relative or
            os.path.normpath(relative).replace(os.sep, "/") != relative or
            relative.startswith("../")):
        raise GHYNativeClaimRejected(label + " has a nonportable body path")
    root = os.path.realpath(root)
    direct = os.path.abspath(os.path.join(root, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            direct != resolved or os.path.commonpath([root, resolved]) != root or
            not os.path.isfile(resolved)):
        raise GHYNativeClaimOperationalUnavailable(
            label + " body is absent or escapes its configured root")
    raw = _read(resolved)
    if binding != _body_binding(raw, relative):
        raise GHYNativeClaimRejected(label + " body binding changed")
    return raw


def validate_semantic_profile(document):
    """Validate the static source-semantics policy; every authority stays false."""
    try:
        schema = _exact_json(_read(SEMANTIC_SCHEMA_PATH), "GHY semantic schema")
        jsonschema.Draft202012Validator(schema).validate(document)
        CI.canonical_bytes(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise GHYNativeClaimRejected(
            "GHY native semantics failed their exact schema") from exc
    if (
            document["schema"] != SEMANTIC_SCHEMA or
            document["authority"] != SEMANTIC_AUTHORITY or
            any(document["claim_boundaries"].values())):
        raise GHYNativeClaimRejected("GHY semantic authority boundary changed")
    if (
            set(document["field_semantics"]) != {
                "current_database_scope", "current_total_catalog_membership",
                "id_secondary"} or
            document["current_support_roles"]["known_bugs"] != "bugs.txt"):
        raise GHYNativeClaimRejected(
            "GHY current-support semantic scope changed")
    return document


def load_semantic_profile(path=SEMANTIC_PROFILE_PATH):
    raw = _read(path)
    return validate_semantic_profile(_exact_json(raw, "GHY semantics")), raw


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


def _validate_legacy_glossary(raw):
    """Bind every typed legacy semantic clause, not a selected substring set."""
    if any(raw.count(clause) != 1 for clause in _LEGACY_GLOSSARY_CLAUSES):
        raise GHYNativeClaimRejected(
            "GHY legacy glossary typed-clause coverage changed")
    return raw


def validate_legacy_semantic_profile(document):
    try:
        schema = _exact_json(
            _read(LEGACY_SEMANTIC_SCHEMA_PATH), "GHY legacy semantic schema")
        jsonschema.Draft202012Validator(schema).validate(document)
        CI.canonical_bytes(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise GHYNativeClaimRejected(
            "GHY legacy semantics failed their exact schema") from exc
    if (
            document["schema"] != LEGACY_SEMANTIC_SCHEMA or
            document["authority"] != LEGACY_SEMANTIC_AUTHORITY or
            document["temporal_scope"] != "legacy_capture_only" or
            any(document["claim_boundaries"].values())):
        raise GHYNativeClaimRejected("GHY legacy semantic boundary changed")
    return document


def load_legacy_semantic_profile(path=LEGACY_SEMANTIC_PROFILE_PATH):
    raw = _read(path)
    return validate_legacy_semantic_profile(
        _exact_json(raw, "GHY legacy semantics")), raw


def _load_adapter_contract(path, schema, *, legacy):
    raw = _read(path)
    document = _exact_json(raw, "GHY adapter contract")
    if document.get("schema") != schema or document.get("source_id") != (
            "gannon_hoehn"):
        raise GHYNativeClaimRejected("GHY adapter contract identity changed")
    boundaries = document.get("claim_boundaries")
    if not isinstance(boundaries, dict) or any(boundaries.values()):
        raise GHYNativeClaimRejected("GHY adapter contract authority changed")
    if legacy and (
            document.get("temporal_scope") != "legacy_capture_only" or
            boundaries.get("current_support_dependency") is not False):
        raise GHYNativeClaimRejected(
            "GHY legacy adapter contract gained current support")
    if not legacy and (
            document.get("annex_role") != "VALIDATION_SUPPORT_ANNEX" or
            boundaries.get("external_union_membership_authority") is not False):
        raise GHYNativeClaimRejected("GHY current annex authority changed")
    CI.canonical_bytes(document)
    return document, raw


class _Hrefs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            for key, value in attrs:
                if key.lower() == "href" and value is not None:
                    self.hrefs.append(value)


def _current_total_locators(raw):
    # The source page contains an unclosed ``<title>`` tag, so standards-based
    # HTMLParser recovery treats its remaining anchors as title text.  Parse
    # only exact single-segment href attributes; no DOM repair is inferred.
    locators = [
        match.group(2).decode("ascii")
        for match in re.finditer(
            rb"\bhref\s*=\s*([\"']?)([A-Za-z0-9_.+^-]+)\.html\1",
            raw, flags=re.IGNORECASE)]
    if not locators or len(locators) != len(set(locators)):
        raise GHYNativeClaimRejected(
            "GHY current total-catalog page is empty or repeats a locator")
    return tuple(sorted(locators))


def _listing_anchor_bytes(raw, locator):
    escaped = re.escape(locator.encode("utf-8") + b".html")
    pattern = re.compile(
        rb"<a\b[^>]*\bhref\s*=\s*(?:\"" + escaped + rb"\"|'" +
        escaped + rb"'|" + escaped + rb")\s*[^>]*>.*?</a\s*>",
        flags=re.IGNORECASE | re.DOTALL)
    rows = [match.group(0) for match in pattern.finditer(raw)]
    if not rows:
        raise GHYNativeClaimRejected(
            "GHY legacy listing lacks its declared record anchor")
    return rows


def _listing_anchor_occurrences(raw, locator):
    snippets = _listing_anchor_bytes(raw, locator)
    result = []
    cursor = 0
    for snippet in snippets:
        start = raw.find(snippet, cursor)
        if start < 0:
            raise GHYNativeClaimRejected("GHY anchor offset cannot be replayed")
        end = start + len(snippet)
        line_start = raw.rfind(b"\n", 0, start) + 1
        next_newline = raw.find(b"\n", end)
        line_end = len(raw) if next_newline < 0 else next_newline + 1
        result.append((snippet, raw[line_start:line_end]))
        cursor = end
    return result


def _support_projection(support_capture):
    responses = []
    for row in support_capture["body"]["responses"]:
        responses.append({
            "resource_role": row["resource_role"],
            "relative_url": row["relative_url"],
            "request_id": row["request_id"],
            "http_status": row["http_status"],
            "body": row["body"],
        })
    return {
        "support_definition_id": support_capture["body"][
            "support_definition_id"],
        "query_manifest": support_capture["body"]["query_manifest"],
        "responses": sorted(responses, key=lambda row: row["relative_url"]),
    }


def _occurrence_id(universe_id, record_id, locator):
    digest = _sha256(CI.canonical_bytes([
        "autotqft-ghy-legacy-record-logical-occurrence@v1",
        universe_id, record_id, locator]))
    return "gannon_hoehn:legacy-record-sha256-" + digest


def _projection_id(body):
    digest = _sha256(
        b"autoTQFT\0ghy-native-successor-projection@v1-candidate\0" +
        CI.canonical_bytes(body))
    return "ghy-native-successor-projection-sha256:" + digest


def _legacy_successor_record(row):
    """Return the time-local successor view used by a legacy occurrence.

    Cross-time current-catalog observations belong to the projection annex and
    separate current-support profiles.  They must not enter the byte closure
    of a 2026-07-28 legacy source occurrence.
    """
    keys = (
        "legacy_record_id", "legacy_record_kind", "legacy_parse_state",
        "legacy_record", "source_locator", "source_local_occurrence_id",
        "legacy_raw_item_ids", "listing_anchors", "endpoint_receipts",
        "successor_record_kind", "endpoint_availability_state")
    if any(key not in row for key in keys):
        raise GHYNativeClaimRejected("legacy successor view is incomplete")
    return {
        "schema": "ghy-native-legacy-successor-record@v1-candidate",
        **{key: row[key] for key in keys},
    }


def _legacy_projection_id(body):
    return "ghy-native-legacy-successor-projection-sha256:" + _sha256(
        b"autoTQFT\0ghy-native-legacy-successor-projection@v1-candidate\0" +
        CI.canonical_bytes(body))


def build_legacy_successor_projection(
        universe, *, legacy_capture_root, artifact_root, source_registry,
        semantic_profile_path=LEGACY_SEMANTIC_PROFILE_PATH):
    """Build the frozen 677-row successor using legacy inputs only."""
    exact_universe = CI.loads_exact_json(CI.canonical_json(universe))
    SOURCE.validate_source_universe(
        exact_universe, artifact_root=artifact_root,
        source_registry=source_registry)
    ub = exact_universe["body"]
    if (
            ub["source_id"] != "gannon_hoehn" or
            ub["universe_definition_id"] !=
            "gannon-hoehn-online-listing-universe-v1"):
        raise GHYNativeClaimRejected("GHY adapter received another universe")
    try:
        legacy = LEGACY_CAPTURE.validate_capture(legacy_capture_root)
    except (OSError, ValueError) as exc:
        raise GHYNativeClaimOperationalUnavailable(
            "the configured legacy GHY capture cannot be replayed") from exc
    _semantic, semantic_raw = load_legacy_semantic_profile(
        semantic_profile_path)
    glossaries = [
        row for row in legacy["body"]["responses"]
        if row["request_role"] == "source_auxiliary" and
        row["auxiliary_relative_path"] == "glossary.txt"]
    if len(glossaries) != 1:
        raise GHYNativeClaimRejected("legacy GHY glossary is not unique")
    _validate_legacy_glossary(_bound_body(
        legacy_capture_root, glossaries[0]["body"], "legacy glossary"))

    response_by_id = {
        row["request_id"]: row for row in legacy["body"]["responses"]}
    item_by_path = {
        row["relative_path"]: row for row in ub["source_items"]}
    listing_by_path = {
        row["relative_path"]: row for row in legacy["body"]["listings"]}
    capture_by_locator = {
        row["source_locator"]: row for row in legacy["body"]["records"]}
    if any((
            len(response_by_id) != len(legacy["body"]["responses"]),
            len(item_by_path) != len(ub["source_items"]),
            len(listing_by_path) != len(legacy["body"]["listings"]),
            len(capture_by_locator) != len(legacy["body"]["records"]))):
        raise GHYNativeClaimRejected("GHY legacy indices contain aliases")

    rows = []
    kinds = Counter()
    for record in ub["records"]:
        locator = record["source_locator"]
        try:
            capture_record = capture_by_locator[locator]
        except KeyError as exc:
            raise GHYNativeClaimRejected(
                "legacy universe record escaped its capture") from exc
        receipts = []
        retained = []
        statuses = []
        for suffix in (".html", ".m", ".std"):
            response = response_by_id[
                capture_record["endpoint_request_ids"][suffix]]
            raw = _bound_body(
                legacy_capture_root, response["body"], "legacy endpoint")
            item = item_by_path[response["body"]["file"]]
            if (
                    item["byte_length"] != len(raw) or
                    item["sha256"] != _sha256(raw) or
                    record["record_id"] not in item["record_ids"]):
                raise GHYNativeClaimRejected(
                    "legacy endpoint lost its universe binding")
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
        for listing_path in capture_record["listing_relative_paths"]:
            listing = listing_by_path[listing_path]
            response = response_by_id[listing["request_id"]]
            item = item_by_path[response["body"]["file"]]
            listing_raw = _bound_body(
                legacy_capture_root, response["body"], "legacy listing")
            occurrences = _listing_anchor_occurrences(listing_raw, locator)
            retained.append(item["item_id"])
            for index, (snippet, context) in enumerate(occurrences):
                anchors.append({
                    "listing_relative_path": listing_path,
                    "listing_request_id": response["request_id"],
                    "listing_raw_item_id": item["item_id"],
                    "anchor_occurrence_index": index,
                    "anchor_body": {
                        "byte_length": len(snippet),
                        "sha256": _sha256(snippet),
                    },
                    "context_role": "containing_source_line_unparsed",
                    "context_body": {
                        "byte_length": len(context),
                        "sha256": _sha256(context),
                    },
                })
        anchors.sort(key=lambda value: (
            value["listing_relative_path"],
            value["anchor_occurrence_index"]))
        if sorted(set(retained)) != record["raw_item_ids"]:
            raise GHYNativeClaimRejected(
                "legacy projection lost a raw-item binding")
        if statuses == [200, 200, 200]:
            kind = "GHY_LISTED_MTC_ENDPOINT_RECORD"
            state = "SOURCE_PRESENT"
        elif statuses == [404, 404, 404] and _WZW_LOCATOR.fullmatch(locator):
            kind = "GHY_SYSTEMATIC_WZW_SOURCE_LOCATOR"
            state = "SOURCE_LOCATOR_UNAVAILABLE"
        elif statuses == [404, 404, 404] and locator == "finiteGr-":
            kind = "GHY_SYSTEMATIC_FINITE_GROUP_SOURCE_LOCATOR"
            state = "SOURCE_LOCATOR_UNAVAILABLE"
        else:
            raise GHYNativeClaimRejected(
                "GHY endpoint status pattern lacks successor semantics")
        kinds[kind] += 1
        rows.append({
            "legacy_record_id": record["record_id"],
            "legacy_record_kind": record["record_kind"],
            "legacy_parse_state": record["parse_state"],
            "legacy_record": record,
            "source_locator": locator,
            "source_local_occurrence_id": _occurrence_id(
                exact_universe["universe_id"], record["record_id"], locator),
            "legacy_raw_item_ids": record["raw_item_ids"],
            "listing_anchors": anchors,
            "endpoint_receipts": receipts,
            "successor_record_kind": kind,
            "endpoint_availability_state": state,
        })
    rows.sort(key=lambda value: value["legacy_record_id"])
    boundaries = {
        "current_support_dependency": False,
        "source_correctness_authority": False,
        "category_reference_authority": False,
        "novelty_authority": False,
        "mapping_authority": False,
        "equivalence_authority": False,
        "external_error_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    body = {
        "authority": LEGACY_PROJECTION_AUTHORITY,
        "source_id": "gannon_hoehn",
        "legacy_source_universe_id": exact_universe["universe_id"],
        "legacy_source_definition_id": ub["universe_definition_id"],
        "legacy_capture_id": legacy["capture_id"],
        "semantic_profile": _artifact_binding(
            LEGACY_SEMANTIC_SCHEMA, semantic_raw),
        "temporal_scope": "legacy_capture_only",
        "enumeration": {
            "legacy_record_count": len(rows),
            "successor_record_count": len(rows),
            "listed_mtc_endpoint_record_count": kinds[
                "GHY_LISTED_MTC_ENDPOINT_RECORD"],
            "systematic_wzw_unavailable_count": kinds[
                "GHY_SYSTEMATIC_WZW_SOURCE_LOCATOR"],
            "systematic_finite_group_unavailable_count": kinds[
                "GHY_SYSTEMATIC_FINITE_GROUP_SOURCE_LOCATOR"],
            "source_locator_unavailable_count": sum(
                value["endpoint_availability_state"] ==
                "SOURCE_LOCATOR_UNAVAILABLE" for value in rows),
            "legacy_listing_page_local_membership_count": sum(
                len(value["listed_record_locators"])
                for value in legacy["body"]["listings"]),
            "legacy_listing_anchor_occurrence_count": sum(
                len(value["listing_anchors"]) for value in rows),
            "legacy_record_ids_preserved_exactly_once": True,
            "legacy_raw_item_sets_preserved": True,
            "legacy_endpoint_receipts_preserved": True,
            "legacy_listing_anchors_preserved": True,
            "deduplicated_before_accounting": False,
        },
        "records": rows,
        "claim_boundaries": boundaries,
    }
    return validate_legacy_successor_projection({
        "schema": LEGACY_PROJECTION_SCHEMA,
        "projection_id": _legacy_projection_id(body),
        "body": body,
    })


def validate_legacy_successor_projection(document):
    """Validate time-local identity/accounting without consulting current data."""
    try:
        CI.canonical_bytes(document)
    except (TypeError, ValueError) as exc:
        raise GHYNativeClaimRejected(
            "GHY legacy projection is not exact JSON") from exc
    if set(document) != {"schema", "projection_id", "body"}:
        raise GHYNativeClaimRejected("GHY legacy projection shape changed")
    body = document["body"]
    required = {
        "authority", "source_id", "legacy_source_universe_id",
        "legacy_source_definition_id", "legacy_capture_id",
        "semantic_profile", "temporal_scope", "enumeration", "records",
        "claim_boundaries"}
    if (
            document["schema"] != LEGACY_PROJECTION_SCHEMA or
            set(body) != required or
            body["authority"] != LEGACY_PROJECTION_AUTHORITY or
            body["source_id"] != "gannon_hoehn" or
            body["temporal_scope"] != "legacy_capture_only" or
            any(body["claim_boundaries"].values()) or
            document["projection_id"] != _legacy_projection_id(body)):
        raise GHYNativeClaimRejected("GHY legacy projection boundary changed")
    rows = body["records"]
    ids = [value["legacy_record_id"] for value in rows]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        raise GHYNativeClaimRejected("GHY legacy rows alias or are unordered")
    counts = Counter(value["successor_record_kind"] for value in rows)
    enum = body["enumeration"]
    if (
            enum["legacy_record_count"] != len(rows) or
            enum["successor_record_count"] != len(rows) or
            enum["listed_mtc_endpoint_record_count"] != counts[
                "GHY_LISTED_MTC_ENDPOINT_RECORD"] or
            enum["systematic_wzw_unavailable_count"] != counts[
                "GHY_SYSTEMATIC_WZW_SOURCE_LOCATOR"] or
            enum["systematic_finite_group_unavailable_count"] != counts[
                "GHY_SYSTEMATIC_FINITE_GROUP_SOURCE_LOCATOR"] or
            enum["legacy_listing_anchor_occurrence_count"] != sum(
                len(value["listing_anchors"]) for value in rows)):
        raise GHYNativeClaimRejected("GHY legacy enumeration is stale")
    for row in rows:
        legacy = row["legacy_record"]
        if (
                row["legacy_record_id"] != legacy.get("record_id") or
                row["source_locator"] != legacy.get("source_locator") or
                row["legacy_raw_item_ids"] != legacy.get("raw_item_ids") or
                row["source_local_occurrence_id"] != _occurrence_id(
                    body["legacy_source_universe_id"],
                    row["legacy_record_id"], row["source_locator"])):
            raise GHYNativeClaimRejected("GHY legacy record changed")
        if [value["endpoint_suffix"] for value in row["endpoint_receipts"]] != [
                ".html", ".m", ".std"]:
            raise GHYNativeClaimRejected("GHY legacy receipt order changed")
    return document


def build_current_support_annex_projection(
        universe, *, legacy_capture_root, artifact_root, source_registry,
        current_semantic_support_root,
        semantic_profile_path=SEMANTIC_PROFILE_PATH):
    """Build a cross-time validation-support annex, never a legacy profile."""
    exact_universe = CI.loads_exact_json(CI.canonical_json(universe))
    SOURCE.validate_source_universe(
        exact_universe, artifact_root=artifact_root,
        source_registry=source_registry)
    ub = exact_universe["body"]
    if (
            ub["source_id"] != "gannon_hoehn" or
            ub["universe_definition_id"] !=
            "gannon-hoehn-online-listing-universe-v1"):
        raise GHYNativeClaimRejected("GHY adapter received another universe")
    try:
        legacy = LEGACY_CAPTURE.validate_capture(legacy_capture_root)
        support, support_bytes = SUPPORT_CAPTURE.response_bytes_by_role(
            current_semantic_support_root)
    except (OSError, ValueError) as exc:
        raise GHYNativeClaimOperationalUnavailable(
            "a configured GHY capture cannot be replayed") from exc
    semantic, semantic_raw = load_semantic_profile(semantic_profile_path)
    query, query_raw = SUPPORT_CAPTURE.load_query_manifest()
    if support["body"]["query_manifest"] != {
            "schema": query["schema"], "id": query["id"],
            "file": SUPPORT_CAPTURE.QUERY_MANIFEST_REPO_PATH,
            "byte_length": len(query_raw), "sha256": _sha256(query_raw)}:
        raise GHYNativeClaimRejected("GHY current query bytes are not bound")

    old_glossaries = [
        row for row in legacy["body"]["responses"]
        if row["request_role"] == "source_auxiliary" and
        row["auxiliary_relative_path"] == "glossary.txt"]
    if len(old_glossaries) != 1:
        raise GHYNativeClaimRejected("legacy GHY glossary is not unique")
    old_glossary = _bound_body(
        legacy_capture_root, old_glossaries[0]["body"], "legacy glossary")
    current_glossary = support_bytes["mtc_glossary"]
    glossary_equal = old_glossary == current_glossary

    # Fail closed if the separately captured documents no longer support the
    # narrow semantics encoded by this candidate version.
    required_glossary = (
        b"rest are ids of ismorphic MTCs",
        b"central charge of the MTC (a rational number modulo 8)",
        b"number of simple objects",
        b"list of conformal weights simple objects (rational numbers modulo 1)",
        b"list of quantum dimensions of simple objects",
    )
    if not glossary_equal or any(token not in current_glossary
                                 for token in required_glossary):
        raise GHYNativeClaimRejected(
            "GHY current glossary does not authenticate candidate semantics")
    if any(token not in support_bytes["correctness_notice"] for token in (
            b"Certain errors are unavoidable", b"No implication is made")):
        raise GHYNativeClaimRejected("GHY correctness qualification changed")
    if any(token not in support_bytes["known_bugs"] for token in (
            b"decimal approximation", b"Not all listed digits may be correct",
            b"RootApproximant")):
        raise GHYNativeClaimRejected("GHY numeric qualification changed")

    current_locators = set(_current_total_locators(
        support_bytes["complete_mtc_list"]))
    total_response = next(
        row for row in support["body"]["responses"]
        if row["resource_role"] == "complete_mtc_list")
    response_by_id = {
        row["request_id"]: row for row in legacy["body"]["responses"]}
    source_items = {
        row["item_id"]: row for row in ub["source_items"]}
    item_by_path = {row["relative_path"]: row for row in ub["source_items"]}
    listing_by_path = {
        row["relative_path"]: row for row in legacy["body"]["listings"]}
    capture_record_by_locator = {
        row["source_locator"]: row for row in legacy["body"]["records"]}
    if (
            len(response_by_id) != len(legacy["body"]["responses"]) or
            len(source_items) != len(ub["source_items"]) or
            len(item_by_path) != len(ub["source_items"]) or
            len(capture_record_by_locator) != len(legacy["body"]["records"])):
        raise GHYNativeClaimRejected("GHY exact indices contain aliases")

    projected = []
    kinds = Counter()
    old_all_200 = set()
    for record in ub["records"]:
        locator = record["source_locator"]
        try:
            capture_record = capture_record_by_locator[locator]
        except KeyError as exc:
            raise GHYNativeClaimRejected(
                "legacy universe record escaped its capture") from exc
        receipts = []
        endpoint_item_ids = []
        statuses = []
        for suffix in (".html", ".m", ".std"):
            response = response_by_id[
                capture_record["endpoint_request_ids"][suffix]]
            item = item_by_path[response["body"]["file"]]
            raw = _bound_body(
                legacy_capture_root, response["body"], "legacy endpoint")
            if (
                    item["byte_length"] != len(raw) or
                    item["sha256"] != _sha256(raw) or
                    record["record_id"] not in item["record_ids"]):
                raise GHYNativeClaimRejected(
                    "legacy endpoint lost its universe binding")
            endpoint_item_ids.append(item["item_id"])
            statuses.append(response["http_status"])
            receipts.append({
                "endpoint_suffix": suffix,
                "request_id": response["request_id"],
                "http_status": response["http_status"],
                "raw_item_id": item["item_id"],
                "body": response["body"],
            })

        anchors = []
        listing_item_ids = []
        for listing_path in capture_record["listing_relative_paths"]:
            listing = listing_by_path[listing_path]
            response = response_by_id[listing["request_id"]]
            item = item_by_path[response["body"]["file"]]
            listing_raw = _bound_body(
                legacy_capture_root, response["body"], "legacy listing")
            occurrences = _listing_anchor_occurrences(listing_raw, locator)
            for index, (snippet, context) in enumerate(occurrences):
                anchors.append({
                    "listing_relative_path": listing_path,
                    "listing_request_id": response["request_id"],
                    "listing_raw_item_id": item["item_id"],
                    "anchor_occurrence_index": index,
                    "anchor_body": {
                        "byte_length": len(snippet),
                        "sha256": _sha256(snippet),
                    },
                    "context_role": "containing_source_line_unparsed",
                    "context_body": {
                        "byte_length": len(context),
                        "sha256": _sha256(context),
                    },
                })
            listing_item_ids.append(item["item_id"])
        anchors.sort(key=lambda row: (
            row["listing_relative_path"], row["anchor_occurrence_index"]))
        preserved_ids = sorted(set(endpoint_item_ids + listing_item_ids))
        if preserved_ids != record["raw_item_ids"]:
            raise GHYNativeClaimRejected(
                "successor projection lost a legacy raw-item binding")

        if statuses == [200, 200, 200]:
            successor_kind = "GHY_LISTED_MTC_ENDPOINT_RECORD"
            availability = "SOURCE_PRESENT"
            old_all_200.add(locator)
        elif statuses == [404, 404, 404] and _WZW_LOCATOR.fullmatch(locator):
            successor_kind = "GHY_SYSTEMATIC_WZW_SOURCE_LOCATOR"
            availability = "SOURCE_LOCATOR_UNAVAILABLE"
        elif statuses == [404, 404, 404] and locator == "finiteGr-":
            successor_kind = "GHY_SYSTEMATIC_FINITE_GROUP_SOURCE_LOCATOR"
            availability = "SOURCE_LOCATOR_UNAVAILABLE"
        else:
            raise GHYNativeClaimRejected(
                "GHY endpoint status pattern lacks successor semantics")
        kinds[successor_kind] += 1
        projected.append({
            "legacy_record_id": record["record_id"],
            "legacy_record_kind": record["record_kind"],
            "legacy_parse_state": record["parse_state"],
            "legacy_record": record,
            "source_locator": locator,
            "source_local_occurrence_id": _occurrence_id(
                exact_universe["universe_id"], record["record_id"], locator),
            "legacy_raw_item_ids": record["raw_item_ids"],
            "listing_anchors": anchors,
            "endpoint_receipts": receipts,
            "successor_record_kind": successor_kind,
            "endpoint_availability_state": availability,
            "current_total_catalog_membership": locator in current_locators,
            "current_total_catalog_anchor": (
                {
                    "request_id": total_response["request_id"],
                    "relative_url": total_response["relative_url"],
                    "anchor_occurrence_index": 0,
                    "anchor_body": {
                        "byte_length": len(_listing_anchor_bytes(
                            support_bytes["complete_mtc_list"], locator)[0]),
                        "sha256": _sha256(_listing_anchor_bytes(
                            support_bytes["complete_mtc_list"], locator)[0]),
                    },
                } if locator in current_locators else None),
        })
    projected.sort(key=lambda row: row["legacy_record_id"])
    boundaries = {
        "historical_enrichment_authority": False,
        "source_correctness_authority": False,
        "category_reference_authority": False,
        "novelty_authority": False,
        "mapping_authority": False,
        "equivalence_authority": False,
        "external_error_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    body = {
        "authority": PROJECTION_AUTHORITY,
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "external_union_membership_authority": False,
        "legacy_denominator_record_count": len(ub["records"]),
        "source_id": "gannon_hoehn",
        "legacy_source_universe_id": exact_universe["universe_id"],
        "legacy_source_definition_id": ub["universe_definition_id"],
        "legacy_capture_id": legacy["capture_id"],
        "current_semantic_support_capture_id": support["capture_id"],
        "current_semantic_support": _support_projection(support),
        "semantic_profile": _artifact_binding(SEMANTIC_SCHEMA, semantic_raw),
        "cross_time_observation": {
            "old_glossary_current_bytes_equal": glossary_equal,
            "old_glossary_current_equality_role":
                "cross_time_continuity_only",
            "current_total_catalog_locator_count": len(current_locators),
            "current_total_catalog_only_locators": sorted(
                current_locators - old_all_200),
            "legacy_all_200_only_locators": sorted(
                old_all_200 - current_locators),
            "current_pages_added_to_legacy_capture": False,
        },
        "enumeration": {
            "legacy_record_count": len(ub["records"]),
            "successor_record_count": len(projected),
            "listed_mtc_endpoint_record_count": kinds[
                "GHY_LISTED_MTC_ENDPOINT_RECORD"],
            "systematic_wzw_unavailable_count": kinds[
                "GHY_SYSTEMATIC_WZW_SOURCE_LOCATOR"],
            "systematic_finite_group_unavailable_count": kinds[
                "GHY_SYSTEMATIC_FINITE_GROUP_SOURCE_LOCATOR"],
            "source_locator_unavailable_count": sum(
                row["endpoint_availability_state"] ==
                "SOURCE_LOCATOR_UNAVAILABLE" for row in projected),
            "legacy_listing_page_local_membership_count": sum(
                len(row["listed_record_locators"])
                for row in legacy["body"]["listings"]),
            "legacy_listing_anchor_occurrence_count": sum(
                len(row["listing_anchors"]) for row in projected),
            "legacy_record_ids_preserved_exactly_once": True,
            "legacy_raw_item_sets_preserved": True,
            "legacy_endpoint_receipts_preserved": True,
            "legacy_listing_anchors_preserved": True,
            "deduplicated_before_accounting": False,
        },
        "records": projected,
        "claim_boundaries": boundaries,
    }
    document = {
        "schema": PROJECTION_SCHEMA,
        "projection_id": _projection_id(body),
        "body": body,
    }
    return validate_successor_projection(document)


def validate_successor_projection(document):
    """Validate the sealed projection and its lossless internal accounting."""
    try:
        schema = _exact_json(_read(PROJECTION_SCHEMA_PATH), "GHY projection schema")
        jsonschema.Draft202012Validator(schema).validate(document)
        CI.canonical_bytes(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise GHYNativeClaimRejected(
            "GHY successor projection failed its exact schema") from exc
    body = document["body"]
    if (
            body["authority"] != PROJECTION_AUTHORITY or
            body["annex_role"] != "VALIDATION_SUPPORT_ANNEX" or
            body["external_union_membership_authority"] is not False or
            body["legacy_denominator_record_count"] != len(body["records"]) or
            any(body["claim_boundaries"].values()) or
            document["projection_id"] != _projection_id(body)):
        raise GHYNativeClaimRejected("GHY successor projection authority changed")
    records = body["records"]
    ids = [row["legacy_record_id"] for row in records]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        raise GHYNativeClaimRejected("GHY successor records are not a canonical set")
    counts = Counter(row["successor_record_kind"] for row in records)
    unavailable = sum(row["endpoint_availability_state"] ==
                      "SOURCE_LOCATOR_UNAVAILABLE" for row in records)
    enumeration = body["enumeration"]
    if (
            enumeration["legacy_record_count"] != len(records) or
            enumeration["successor_record_count"] != len(records) or
            enumeration["listed_mtc_endpoint_record_count"] != counts[
                "GHY_LISTED_MTC_ENDPOINT_RECORD"] or
            enumeration["systematic_wzw_unavailable_count"] != counts[
                "GHY_SYSTEMATIC_WZW_SOURCE_LOCATOR"] or
            enumeration["systematic_finite_group_unavailable_count"] != counts[
                "GHY_SYSTEMATIC_FINITE_GROUP_SOURCE_LOCATOR"] or
            enumeration["source_locator_unavailable_count"] != unavailable):
        raise GHYNativeClaimRejected("GHY successor enumeration is stale")
    if enumeration["legacy_listing_anchor_occurrence_count"] != sum(
            len(row["listing_anchors"]) for row in records):
        raise GHYNativeClaimRejected("GHY listing-anchor count is stale")
    if enumeration["legacy_listing_page_local_membership_count"] != sum(
            len({anchor["listing_relative_path"]
                 for anchor in row["listing_anchors"]}) for row in records):
        raise GHYNativeClaimRejected("GHY page-local membership count is stale")
    for row in records:
        legacy = row["legacy_record"]
        if (
                row["legacy_record_id"] != legacy.get("record_id") or
                row["legacy_record_kind"] != legacy.get("record_kind") or
                row["legacy_parse_state"] != legacy.get("parse_state") or
                row["source_locator"] != legacy.get("source_locator") or
                row["legacy_raw_item_ids"] != legacy.get("raw_item_ids") or
                row["source_local_occurrence_id"] != _occurrence_id(
                    body["legacy_source_universe_id"],
                    row["legacy_record_id"], row["source_locator"])):
            raise GHYNativeClaimRejected("GHY successor changed a legacy record")
        receipts = row["endpoint_receipts"]
        if [value["endpoint_suffix"] for value in receipts] != [
                ".html", ".m", ".std"]:
            raise GHYNativeClaimRejected("GHY endpoint receipts changed order")
        anchors = row["listing_anchors"]
        if anchors != sorted(anchors, key=lambda value: (
                value["listing_relative_path"],
                value["anchor_occurrence_index"])):
            raise GHYNativeClaimRejected("GHY anchors changed order")
        if row["endpoint_availability_state"] == "SOURCE_PRESENT":
            if (
                    row["successor_record_kind"] !=
                    "GHY_LISTED_MTC_ENDPOINT_RECORD" or
                    [value["http_status"] for value in receipts] != [200] * 3):
                raise GHYNativeClaimRejected("GHY present record status changed")
        else:
            if [value["http_status"] for value in receipts] != [404] * 3:
                raise GHYNativeClaimRejected("GHY unavailable status changed")
        current_anchor = row["current_total_catalog_anchor"]
        if row["current_total_catalog_membership"] != (current_anchor is not None):
            raise GHYNativeClaimRejected(
                "GHY current total-catalog membership lost its anchor")
    return document


def _decode_std_lines(raw):
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise GHYNativeClaimRejected("GHY std endpoint is not UTF-8") from exc
    return text.splitlines(keepends=True)


def _blocks(lines, marker_pattern, marker_prefix_len=0):
    starts = []
    for index, line in enumerate(lines):
        match = marker_pattern.fullmatch(line.strip())
        if match:
            starts.append((index, match.group(1)))
    result = []
    for position, (start, tag) in enumerate(starts):
        end = starts[position + 1][0] if position + 1 < len(starts) else len(lines)
        block_lines = lines[start:end]
        raw = "".join(block_lines).encode("utf-8")
        value = "".join(block_lines[1:]).strip()
        result.append({"tag": tag, "raw": raw, "value": value,
                       "lines": block_lines})
    return result


def _top_blocks(raw):
    lines = _decode_std_lines(raw)
    starts = []
    for index, line in enumerate(lines):
        match = _TOP_MARKER.fullmatch(line.strip())
        if match:
            starts.append((index, match.group(1)))
    result = []
    for position, (start, tag) in enumerate(starts):
        end = starts[position + 1][0] if position + 1 < len(starts) else len(lines)
        block_lines = lines[start:end]
        result.append({
            "tag": tag,
            "raw": "".join(block_lines).encode("utf-8"),
            "value": "".join(block_lines[1:]).strip(),
            "lines": block_lines,
        })
    return result


def _nested_blocks(block, marker_pattern):
    lines = block["lines"][1:]
    starts = []
    for index, line in enumerate(lines):
        match = marker_pattern.fullmatch(line.strip())
        if match:
            starts.append((index, match.group(1)))
    result = []
    for position, (start, tag) in enumerate(starts):
        end = starts[position + 1][0] if position + 1 < len(starts) else len(lines)
        selected = lines[start:end]
        result.append({
            "tag": tag,
            "raw": "".join(selected).encode("utf-8"),
            "value": "".join(selected[1:]).strip(),
            "lines": selected,
        })
    return result


def _marker(line):
    match = re.fullmatch(r"(%+)([A-Za-z0-9_]+)\s*", line.strip())
    return None if match is None else (len(match.group(1)), match.group(2))


def _generic_leaf_occurrences(block, base_key):
    """Return every deepest native std field occurrence without normalizing.

    The source uses marker depth as its only structural syntax.  We preserve
    repeated children by occurrence index and retain exact raw slices.  An
    undocumented leaf is therefore still inventoried even when no parser or
    scientific interpretation exists for it.
    """
    lines = block["lines"]
    parent = _marker(lines[0])
    if parent is None:
        raise GHYNativeClaimRejected("GHY std block lost its marker")
    child_depth = parent[0] + 1
    starts = [index for index, line in enumerate(lines[1:], 1)
              if (_marker(line) is not None and
                  _marker(line)[0] == child_depth)]
    if not starts:
        return [(base_key, block["raw"])]
    children = []
    tags = []
    for position, start in enumerate(starts):
        end = starts[position + 1] if position + 1 < len(starts) else len(lines)
        tag = _marker(lines[start])[1]
        tags.append(tag)
        children.append({
            "tag": tag,
            "lines": lines[start:end],
            "raw": "".join(lines[start:end]).encode("utf-8"),
            "value": "".join(lines[start + 1:end]).strip(),
        })
    totals = Counter(tags)
    seen = Counter()
    result = []
    for child in children:
        tag = child["tag"]
        index = seen[tag]
        seen[tag] += 1
        suffix = "" if totals[tag] == 1 else "/%04d" % index
        result.extend(_generic_leaf_occurrences(
            child, "%s/%s%s" % (base_key, tag, suffix)))
    return result


def _std_marker_nodes(raw):
    """Enumerate every native ``%`` marker node, including containers.

    A node's raw slice is its complete subtree.  Stable hierarchical paths and
    an explicit container bit make the 7,185-node representation census
    mechanically replayable without pretending that the std tree is the only
    representation of the record.
    """
    lines = _decode_std_lines(raw)
    nodes = []
    line_offsets = []
    offset = 0
    for line in lines:
        line_offsets.append(offset)
        offset += len(line.encode("utf-8"))
    stack = []
    for line_index, line in enumerate(lines):
        marker = _marker(line)
        if marker is None:
            continue
        depth, tag = marker
        while stack and nodes[stack[-1]]["depth"] >= depth:
            stack.pop()
        parent = stack[-1] if stack else None
        if (parent is None and depth != 1) or (
                parent is not None and nodes[parent]["depth"] + 1 != depth):
            raise GHYNativeClaimRejected("GHY std marker depth is discontinuous")
        nodes.append({
            "tag": tag, "depth": depth, "line_start": line_index,
            "parent": parent,
        })
        stack.append(len(nodes) - 1)
    if not nodes:
        raise GHYNativeClaimRejected("GHY std endpoint has no marker nodes")
    children = {}
    for index, node in enumerate(nodes):
        children.setdefault(node["parent"], []).append(index)

    def resolve(index):
        node = nodes[index]
        siblings = children[node["parent"]]
        same = [value for value in siblings
                if nodes[value]["tag"] == node["tag"]]
        segment = (node["tag"] if len(same) == 1 else
                   "%s/%04d" % (node["tag"], same.index(index)))
        return (segment if node["parent"] is None else
                resolve(node["parent"]) + "/" + segment)

    def logical(index):
        node = nodes[index]
        siblings = children[node["parent"]]
        same = [value for value in siblings
                if nodes[value]["tag"] == node["tag"]]
        segment = "%s#%04d" % (node["tag"], same.index(index))
        return (segment if node["parent"] is None else
                logical(node["parent"]) + "/" + segment)

    result = []
    for index, node in enumerate(nodes):
        end = len(lines)
        for later in nodes[index + 1:]:
            if later["depth"] <= node["depth"]:
                end = later["line_start"]
                break
        result.append({
            "tag": node["tag"],
            "path": resolve(index),
            "logical_path": logical(index),
            "raw": "".join(lines[node["line_start"]:end]).encode("utf-8"),
            "start": line_offsets[node["line_start"]],
            "end": (line_offsets[end] if end < len(lines) else len(raw)),
            "parent_path": (None if node["parent"] is None else
                            resolve(node["parent"])),
            "is_container": bool(children.get(index)),
        })
    return result


def _fraction_token(token):
    return Fraction(token.strip())


def _fraction_text(value, modulus=None):
    if modulus is not None:
        value %= modulus
    return "%d/%d" % (value.numerator, value.denominator)


def _weight_values(raw_value):
    tokens = [value.strip() for value in raw_value.split(",")]
    if not tokens or any(not value for value in tokens):
        raise ValueError("empty conformal-weight token")
    return [_fraction_token(value) for value in tokens]


def _raw_marker_value(raw):
    try:
        lines = raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise GHYNativeClaimRejected("GHY field occurrence is not UTF-8") from exc
    return "\n".join(lines[1:]).strip()


def _bracket_integrity_residual(raw):
    pairs = {ord("]"): ord("["), ord("}"): ord("{"), ord(")"): ord("(")}
    opening = set(pairs.values())
    stack = []
    for byte in raw:
        if byte in opening:
            stack.append(byte)
        elif byte in pairs:
            if not stack or stack.pop() != pairs[byte]:
                return True
    return bool(stack)


def _balanced_closing(raw, opening):
    depth = 0
    quoted = False
    escaped = False
    for index in range(opening, len(raw)):
        byte = raw[index]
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
                return index
    raise GHYNativeClaimRejected("GHY m node is unterminated")


def _m_named_nodes(raw):
    """Enumerate every non-root Mathematica named-bracket node exactly."""
    matches = list(re.finditer(rb'"([A-Za-z0-9_ ]+)"\s*\[', raw))
    nodes = []
    for match in matches:
        opening = raw.find(b"[", match.start(), match.end())
        closing = _balanced_closing(raw, opening)
        try:
            raw_tag = match.group(1).decode("unicode_escape")
        except UnicodeDecodeError as exc:
            raise GHYNativeClaimRejected("GHY m node key is not decodable") from exc
        normalized_tag = raw_tag.strip()
        if not normalized_tag:
            raise GHYNativeClaimRejected("GHY m node key normalizes empty")
        nodes.append({
            "raw_tag": raw_tag,
            "tag": normalized_tag,
            "start": match.start(), "end": closing + 1,
            "raw": raw[match.start():closing + 1],
        })
    # Parent is the nearest strict containing interval.  Sibling occurrence
    # counters produce stable paths without relying on the primary std parser.
    for index, node in enumerate(nodes):
        containers = [
            (other["end"] - other["start"], position)
            for position, other in enumerate(nodes)
            if other["start"] < node["start"] and node["end"] < other["end"]]
        node["parent"] = min(containers)[1] if containers else None
    roots = [index for index, node in enumerate(nodes) if node["parent"] is None]
    if len(roots) != 1 or nodes[roots[0]]["raw_tag"] != "mtc":
        raise GHYNativeClaimRejected("GHY m endpoint has no unique mtc root")
    children = {}
    for index, node in enumerate(nodes):
        children.setdefault(node["parent"], []).append(index)
    def exact_segment(index):
        node = nodes[index]
        siblings = children[node["parent"]]
        same_raw = [value for value in siblings
                    if nodes[value]["raw_tag"] == node["raw_tag"]]
        base = node["tag"]
        if node["raw_tag"] != node["tag"]:
            base += "~raw-" + _sha256(node["raw_tag"].encode("utf-8"))[:12]
        return base if len(same_raw) == 1 else "%s/%04d" % (
            base, same_raw.index(index))

    def normalized_segment(index):
        node = nodes[index]
        siblings = children[node["parent"]]
        same = [value for value in siblings
                if nodes[value]["tag"] == node["tag"]]
        return node["tag"] if len(same) == 1 else "%s/%04d" % (
            node["tag"], same.index(index))

    def resolve(index, segment):
        parent = nodes[index]["parent"]
        tail = segment(index)
        return tail if parent is None else resolve(parent, segment) + "/" + tail

    def logical(index):
        node = nodes[index]
        siblings = children[node["parent"]]
        same = [value for value in siblings
                if nodes[value]["tag"] == node["tag"]]
        tail = "%s#%04d" % (node["tag"], same.index(index))
        parent = node["parent"]
        return tail if parent is None else logical(parent) + "/" + tail
    result = []
    for index, node in enumerate(nodes):
        if index == roots[0]:
            continue
        parent = node["parent"]
        result.append({
            **node,
            "path": resolve(index, exact_segment).removeprefix("mtc/"),
            "normalized_path": resolve(
                index, normalized_segment).removeprefix("mtc/"),
            "logical_path": logical(index).removeprefix("mtc#0000/"),
            "parent_path": (None if parent == roots[0] else
                            resolve(parent, exact_segment).removeprefix("mtc/")),
            "is_container": bool(children.get(index)),
        })
    return result


def _quoted_node_tokens(raw):
    """Return exact decoded quoted values after one named-node tag."""
    matches = list(re.finditer(
        r'"((?:[^"\\]|\\[\s\S])*)"', raw.decode("utf-8")))
    if not matches:
        return []
    return [bytes(value.group(1), "utf-8").decode("unicode_escape")
            for value in matches[1:]]


def _raw_scientific_payload(tag, path, representation, raw_value):
    return {
        "claim_kind": "source_reported_representation_scientific_data",
        "source_field_tag": tag,
        "source_field_path": path,
        "source_representation": representation,
        "raw_source_value": raw_value,
        "raw_source_occurrence_exactly_reproduced": True,
        "comparison_applies_to": "future_product_to_source_scientific_quantity",
        "scientific_value_exactness_asserted": False,
        "scientific_value_precision_certified": False,
        "scientific_value_tolerance_asserted": False,
        "representation_translation_authenticated": False,
        "scientific_comparison_terminal": False,
        "source_correctness_authority_asserted": False,
    }


def _balanced_delimiters(text):
    pairs = {")": "(", "]": "["}
    stack = []
    for value in text:
        if value in "([":
            stack.append(value)
        elif value in pairs:
            if not stack or stack.pop() != pairs[value]:
                return False
    return not stack


def _split_top_level_commas(text):
    """Split one std numeric sequence without cutting Mathematica calls."""
    inverse = {")": "(", "]": "[", "}": "{"}
    stack = []
    start = 0
    values = []
    for index, char in enumerate(text):
        if char in "([{":
            stack.append(char)
        elif char in inverse:
            if not stack or stack.pop() != inverse[char]:
                raise GHYNativeClaimRejected(
                    "GHY numeric sequence delimiters changed")
        elif char == "," and not stack:
            values.append(text[start:index].strip())
            start = index + 1
    if stack:
        raise GHYNativeClaimRejected("GHY numeric sequence is unterminated")
    values.append(text[start:].strip())
    return values


def _numeric_source_token_class(token):
    """Classify syntax only; never infer source correctness from the token."""
    if token == "":
        return "empty_token_integrity_residual"
    if _INTEGER_LITERAL.fullmatch(token):
        return "exact_integer_literal"
    if _RATIONAL_LITERAL.fullmatch(token):
        try:
            Fraction(token)
        except (ValueError, ZeroDivisionError):
            return "unclassified_symbolic_token"
        return "exact_rational_literal"
    if _DECIMAL_LITERAL.fullmatch(token):
        return "decimal_literal_numeric_semantics_unresolved"
    if (
            _EXACT_EXPRESSION_CHARS.fullmatch(token) and
            _balanced_delimiters(token)):
        without_roots = _MATHEMATICA_ROOT.sub("", token)
        identifiers = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", without_roots))
        if not identifiers - {"Cos", "Sin", "Csc", "Sqrt", "Pi"}:
            return "mathematica_expression_syntax_candidate_translation_unresolved"
    return "unclassified_symbolic_token"


def _numeric_field_classification(tokens):
    classes = [_numeric_source_token_class(value) for value in tokens]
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
    exact_representation = disposition == "SCIENTIFIC_ASSERTION"
    translation_authenticated = exact_representation
    return {
        "token_classes": classes,
        "token_class_counts": {
            key: counts[key] for key in (
                "decimal_literal_numeric_semantics_unresolved",
                "empty_token_integrity_residual", "exact_integer_literal",
                "exact_rational_literal",
                "mathematica_expression_syntax_candidate_translation_unresolved",
                "unclassified_symbolic_token")
        },
        "terminal_disposition": disposition,
        "scientific_comparison_mode": (
            "EXACT_EQUALITY_REQUIRED" if exact_representation else
            "NOT_AUTHENTICATED"),
        "scientific_comparison_readiness": readiness,
        "source_representation_exact": exact_representation,
        "representation_translation_authenticated": translation_authenticated,
        "scientific_value_exactness_asserted": translation_authenticated,
        "scientific_value_precision_certified": False,
        "precision_certificate_required": False,
        "precision_certificate_present": False,
        "scientific_value_tolerance_asserted": False,
        "source_correctness_authority_asserted": False,
    }


def _numeric_nonassertion_detail(numeric, rule):
    classes = set(numeric["token_classes"])
    if "empty_token_integrity_residual" in classes:
        return rule["integrity_detail_profile"]
    if "decimal_literal_numeric_semantics_unresolved" in classes:
        return "ghy-decimal-literal-numeric-semantics-unresolved@v1-candidate"
    if "mathematica_expression_syntax_candidate_translation_unresolved" in classes:
        return (
            "ghy-mathematica-expression-syntax-and-translation-unresolved@v1-candidate")
    if "unclassified_symbolic_token" in classes:
        return "ghy-symbolic-alias-or-token-translation-unresolved@v1-candidate"
    return rule["unresolved_detail_profile"]


def _append_qdim_terminal(
        items, artifacts, occurrence, bindings, field_or_fields, key,
        tokens, rule,
        *, subject_level, source_subject, ordering, orbit_index=None):
    fields = (field_or_fields if isinstance(field_or_fields, list)
              else [field_or_fields])
    numeric = _numeric_field_classification(tokens)
    if numeric["terminal_disposition"] != "SCIENTIFIC_ASSERTION":
        items.append(_nonassertion(
            occurrence, bindings, key, numeric["terminal_disposition"],
            fields, _numeric_nonassertion_detail(numeric, rule),
            evidence=[bindings["parse_envelope"]]))
        return numeric
    body = {
        "claim_kind": "source_reported_quantum_dimensions",
        "raw_source_tokens": tokens,
        "raw_source_occurrence_exactly_reproduced": True,
        "comparison_applies_to": rule["comparison_scope"],
        "classification_profile": rule["classification_profile"],
        **numeric,
    }
    if orbit_index is not None:
        body["orbit_index"] = orbit_index
    payload = _payload(artifacts, body)
    items.append(_assertion(
        occurrence, bindings, fields, item_key=key, payload=payload,
        assertion_profile=rule["exact_literal_assertion_profile"],
        subject_level=subject_level, source_subject_key=source_subject,
        convention="ghy-quantum-dimension-exact-literal@v1-candidate",
        ordering=ordering))
    return numeric


def _html_field_sections(raw):
    markers = list(re.finditer(
        rb"<LI><B>\s*([A-Za-z0-9_]+)\s*</B>", raw,
        flags=re.IGNORECASE))
    totals = Counter(match.group(1).decode("ascii").lower() for match in markers)
    seen = Counter()
    rows = []
    for index, match in enumerate(markers):
        tag = match.group(1).decode("ascii").lower()
        ordinal = seen[tag]
        seen[tag] += 1
        end = markers[index + 1].start() if index + 1 < len(markers) else len(raw)
        key = tag if totals[tag] == 1 else "%s/%04d" % (tag, ordinal)
        rows.append({
            "tag": tag, "path": key, "raw": raw[match.start():end],
            "start": match.start(), "end": end,
            "parent_path": None if tag == "mtc" else "mtc",
        })
    if not rows or rows[0]["tag"] != "mtc":
        raise GHYNativeClaimRejected("GHY HTML object-field census is empty")
    return rows


def _m_id_tokens(raw):
    try:
        text = raw.decode("utf-8").replace("\\\n", "")
    except UnicodeDecodeError as exc:
        raise GHYNativeClaimRejected("GHY m endpoint is not UTF-8") from exc
    match = re.search(r'"id"\s*\[(.*?)\]', text, flags=re.DOTALL)
    if not match:
        raise GHYNativeClaimRejected("GHY m endpoint has no ID field")
    values = []
    for token in _QUOTED.finditer(match.group(1)):
        value = bytes(token.group(1), "utf-8").decode("unicode_escape")
        values.append((value, token.group(0).encode("utf-8")))
    if not values:
        raise GHYNativeClaimRejected("GHY m ID field is empty")
    return values


def _html_primary(raw):
    match = _HTML_PRIMARY_ID.search(raw)
    if not match:
        raise GHYNativeClaimRejected("GHY HTML endpoint has no primary ID")
    try:
        value = match.group(1).decode("utf-8").strip()
    except UnicodeDecodeError as exc:
        raise GHYNativeClaimRejected("GHY HTML primary ID is not UTF-8") from exc
    return value, match.group(0)


def _artifact(artifacts, schema, raw, *, media_type="application/json"):
    reference = NATIVE.artifact_reference(schema, raw, media_type=media_type)
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise GHYNativeClaimRejected("GHY artifact identity aliases bytes")
    artifacts[reference["artifact_id"]] = raw
    return reference


def _payload(artifacts, body):
    raw = CI.canonical_bytes({"schema": ASSERTION_PAYLOAD_SCHEMA, **body})
    return _artifact(artifacts, ASSERTION_PAYLOAD_SCHEMA, raw)


def _raw_field(artifacts, occurrence, bindings, key, raw_item_id, locator, raw):
    reference = _artifact(
        artifacts, "ghy-source-raw-field@v1-candidate", raw,
        media_type="text/plain")
    return NATIVE.build_raw_field(
        occurrence, bindings, key, raw_item_id,
        NATIVE.build_field_locator("source-specific-logical-key@v1", locator),
        reference)


def _assertion(
        occurrence, bindings, field_or_fields, *, item_key, payload,
        assertion_profile, subject_level, source_subject_key,
        convention, comparison_mode="EXACT_EQUALITY_REQUIRED",
        ordering=None):
    fields = field_or_fields if isinstance(field_or_fields, list) else [field_or_fields]
    na = NATIVE.explicit_profiles("NOT_APPLICABLE")
    return NATIVE.build_assertion_item(
        occurrence, bindings, item_key,
        [row["source_field_occurrence_key"] for row in fields],
        [row["raw_field_id"] for row in fields],
        assertion_profile=assertion_profile,
        assertion_payload=payload,
        subject_level=subject_level,
        source_subject_key=source_subject_key,
        epistemic_qualifier="source-explicit-assertion@v1-candidate",
        conventions=NATIVE.explicit_profiles("DECLARED", [convention]),
        units=na,
        coordinate_ordering=(na if ordering is None else
                             NATIVE.explicit_profiles("DECLARED", [ordering])),
        comparison_mode=comparison_mode)


def _nonassertion(
        occurrence, bindings, item_key, kind, fields, detail, evidence=()):
    return NATIVE.build_non_assertion_item(
        occurrence, bindings, item_key, kind,
        [row["source_field_occurrence_key"] for row in fields],
        [row["raw_field_id"] for row in fields],
        detail_profile=detail, evidence_artifacts=evidence)


class GHYNativeClaimCandidate:
    """In-memory candidate profile and its complete exact-byte closure."""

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
            raise GHYNativeClaimRejected("unknown GHY native artifact") from exc

    def artifact_closure(self):
        return {key: bytes(value) for key, value in self._artifacts.items()}


def _validate_unique_terminal_partition(raw_fields, items):
    expected = {value["raw_field_id"] for value in raw_fields}
    counts = Counter(
        raw_id for item in items for raw_id in item["raw_field_ids"])
    if set(counts) != expected or any(value != 1 for value in counts.values()):
        raise GHYNativeClaimRejected(
            "GHY leaf source occurrences lack a unique terminal partition")


def _endpoint_raw(root, receipt):
    return _bound_body(root, receipt["body"], "GHY endpoint")


def _graph_node(representation, node, *, normalized_path=None, raw_tag=None):
    result = {
        "representation": representation,
        "path": node["path"],
        "span_start": node["start"],
        "span_end": node["end"],
        "parent_path": node.get("parent_path"),
        "byte_length": len(node["raw"]),
        "sha256": _sha256(node["raw"]),
        "is_container": bool(node.get("is_container", False)),
    }
    if "logical_path" in node:
        result["logical_path"] = node["logical_path"]
    if normalized_path is not None:
        result["normalized_path"] = normalized_path
    if raw_tag is not None:
        result["raw_tag"] = raw_tag
        result["normalized_tag"] = node["tag"]
    return result


_STD_M_EXACT_DECODE_TAGS = {"discriminant", "qdims"}


def _std_m_correlation(std_by_logical, m_node):
    std_node = std_by_logical.get(m_node["logical_path"])
    if std_node is None:
        return "ABSENT_IN_STD_REPRESENTATION"
    if std_node["is_container"] or m_node["is_container"]:
        return "PATH_ONLY_CONTAINER_CORRELATION_UNRESOLVED"
    if m_node["tag"] in _STD_M_EXACT_DECODE_TAGS:
        m_tokens = _quoted_node_tokens(m_node["raw"])
        if len(m_tokens) == 1:
            return (
                "EXACT_DECODED_VALUE_EQUALITY" if
                _raw_marker_value(std_node["raw"]) == m_tokens[0] else
                "DECODED_VALUE_CONFLICT")
    return "PATH_ONLY_LEAF_CORRELATION_UNRESOLVED"


def _representation_graph(
        endpoint_raw, std_nodes, m_nodes, html_sections, source_locator):
    """Bind every representation node to a terminal or evidence domain."""
    std_by_logical = {node["logical_path"]: node for node in std_nodes}
    std_paths = set(std_by_logical)
    m_states = {node["path"]: _std_m_correlation(std_by_logical, node)
                for node in m_nodes}
    m_only_leaves = [
        node for node in m_nodes
        if not node["is_container"] and
        m_states[node["path"]] == "ABSENT_IN_STD_REPRESENTATION"]
    m_only_genera = [
        node for node in m_only_leaves
        if node["logical_path"].startswith("genera#")]
    correlations = [{
        "relation": m_states[node["path"]],
        "std_path": (std_by_logical[node["logical_path"]]["path"]
                     if node["logical_path"] in std_by_logical else None),
        "m_path": node["path"],
        "semantic_merge_permitted": (
            m_states[node["path"]] == "EXACT_DECODED_VALUE_EQUALITY"),
    } for node in m_nodes]
    std_id_blocks = [value for value in _top_blocks(endpoint_raw[".std"])
                     if value["tag"] == "id"]
    std_primary = (std_id_blocks[0]["value"]
                   if len(std_id_blocks) == 1 else None)
    m_ids = [value for value, _raw in _m_id_tokens(endpoint_raw[".m"])]
    html_primary = _html_primary(endpoint_raw[".html"])[0]
    derived_relations = []
    numeric_observations = []
    for block in _top_blocks(endpoint_raw[".std"]):
        if block["tag"] == "simple":
            children = _nested_blocks(block, _CHILD_MARKER)
            numbers = [value for value in children if value["tag"] == "number"]
            weights = [value for value in children if value["tag"] == "weights"]
            if len(numbers) == 1 and len(weights) == 1:
                try:
                    rank = int(numbers[0]["value"])
                    weight_count = len(_weight_values(weights[0]["value"]))
                except (ValueError, ZeroDivisionError):
                    pass
                else:
                    derived_relations.append({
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
                    tokens = _split_top_level_commas(child["value"])
                    numeric_observations.append({
                        "path": "simple/qdims",
                        **_numeric_field_classification(tokens),
                    })
        elif block["tag"] == "simpleorbits":
            counts = []
            orbit_index = 0
            for orbit in _nested_blocks(block, _CHILD_MARKER):
                if orbit["tag"] != "orbit":
                    continue
                orbit_children = _nested_blocks(orbit, _ORBIT_CHILD_MARKER)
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
                        tokens = _split_top_level_commas(child["value"])
                        numeric_observations.append({
                            "path": "simpleorbits/orbit/%04d/qdims" %
                            orbit_index,
                            **_numeric_field_classification(tokens),
                        })
                orbit_index += 1
            derived_relations.append({
                "relation": "simple_orbit_rank_sum_observation",
                "orbit_counts": counts,
                "exact_sum": sum(counts) if counts else None,
                "terminal_item_minted": False,
            })
        elif block["tag"] == "discriminant":
            numeric_observations.append({
                "path": "discriminant",
                **_numeric_field_classification([block["value"]]),
            })
        elif block["tag"] == "fusion":
            derived_relations.append({
                "relation": "fusion_bracket_integrity_observation",
                "integrity_residual": _bracket_integrity_residual(block["raw"]),
                "terminal_item_minted": False,
            })
    std_leaf_count = sum(not node["is_container"] for node in std_nodes)
    std_container_count = len(std_nodes) - std_leaf_count
    m_leaf_count = sum(not node["is_container"] for node in m_nodes)
    m_container_count = len(m_nodes) - m_leaf_count
    m_exact_leaf_count = sum(
        not node["is_container"] and
        m_states[node["path"]] == "EXACT_DECODED_VALUE_EQUALITY"
        for node in m_nodes)
    graph_node_count = len(std_nodes) + len(m_nodes) + len(html_sections)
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
        "html_evidence_node_count": len(html_sections),
        "html_domain": "unauthenticated_rendering_evidence",
        "html_scientific_authority": False,
        "terminal_leaf_node_count": std_leaf_count + m_leaf_count,
        "evidence_only_node_count": (
            std_container_count + m_container_count + len(html_sections)),
        "graph_node_count": graph_node_count,
        "partition_identity_holds": (
            std_leaf_count + m_leaf_count + std_container_count +
            m_container_count + len(html_sections) == graph_node_count),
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
            suffix: {
                "byte_length": len(raw), "sha256": _sha256(raw)}
            for suffix, raw in sorted(endpoint_raw.items())
        },
        "nodes": (
            [_graph_node("std", node) for node in std_nodes] +
            [_graph_node(
                "mathematica", node,
                normalized_path=node["normalized_path"],
                raw_tag=node["raw_tag"]) for node in m_nodes] +
            [_graph_node("html", node) for node in html_sections]),
        "representation_correlations": correlations,
        "representation_correlation_counts": dict(sorted(Counter(
            m_states.values()).items())),
        "html_semantic_correlation_state": (
            "UNAUTHENTICATED_RENDERING_EVIDENCE"),
        "html_semantic_translation_authority": False,
        "html_semantic_correlation_authority": False,
        "html_semantic_completeness_authority": False,
        "html_external_reproduction_comparison_authority": False,
        "source_universe_html_primary_id_check_role": (
            "mechanical_integrity_observation_not_native_semantic_translation"),
        "graph_to_terminal_evidence_domain_census": domain_census,
        "m_only_leaf_paths": [node["path"] for node in m_only_leaves],
        "m_only_genera_leaf_paths": [node["path"] for node in m_only_genera],
        "m_only_genera_top_occurrence_count": max(
            0,
            sum(node["parent_path"] is None and node["tag"] == "genera"
                for node in m_nodes) -
            sum(node["parent_path"] is None and node["tag"] == "genera"
                for node in std_nodes)),
        "std_genera_absent_m_genera_present": (
            not any(node["parent_path"] is None and node["tag"] == "genera"
                    for node in std_nodes) and
            any(node["parent_path"] is None and node["tag"] == "genera"
                for node in m_nodes)),
        "m_raw_tag_residual_paths": [
            node["path"] for node in m_nodes
            if node["raw_tag"] != node["tag"]],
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
        "derived_relations": derived_relations,
        "numeric_lexical_observations": numeric_observations,
    }


def _build_record_candidate(
        universe, projection, row, *, legacy_capture_root,
        semantic, semantic_raw, legacy_glossary_raw,
        adapter_contract_raw):
    artifacts = {}
    snapshot_raw = CI.canonical_bytes(universe["body"]["snapshot"])
    legacy_row = _legacy_successor_record(row)
    record_raw = CI.canonical_bytes(legacy_row)
    source_snapshot = _artifact(
        artifacts, "ghy-legacy-source-snapshot-binding@v1-candidate",
        snapshot_raw)
    source_record = _artifact(
        artifacts, legacy_row["schema"], record_raw)
    occurrence = NATIVE.build_source_occurrence(
        "gannon_hoehn", row["source_local_occurrence_id"],
        NATIVE.build_source_locator(
            "SOURCE_LOCAL_LOGICAL_KEY",
            "legacy-listing-locator/" + row["source_locator"]),
        source_snapshot, source_record)

    parse_body = {
        "schema": PARSE_ENVELOPE_SCHEMA,
        "legacy_source_universe_id": projection["body"][
            "legacy_source_universe_id"],
        "legacy_capture_id": projection["body"]["legacy_capture_id"],
        "legacy_record_id": row["legacy_record_id"],
        "source_locator": row["source_locator"],
        "successor_record_kind": row["successor_record_kind"],
        "endpoint_availability_state": row["endpoint_availability_state"],
        "temporal_scope": "legacy_capture_only",
        "field_projection": None,
        "representation_evidence_graph": None,
    }
    # The final parsed field projection is filled before bindings are minted.
    receipts = {value["endpoint_suffix"]: value
                for value in row["endpoint_receipts"]}
    field_projection = {"listing_anchor_count": len(row["listing_anchors"])}
    endpoint_raw = {}
    std_nodes = []
    m_nodes = []
    html_sections = []
    if row["endpoint_availability_state"] == "SOURCE_PRESENT":
        endpoint_raw = {
            suffix: _endpoint_raw(legacy_capture_root, receipts[suffix])
            for suffix in (".html", ".m", ".std")}
        top = _top_blocks(endpoint_raw[".std"])
        std_nodes = _std_marker_nodes(endpoint_raw[".std"])
        m_nodes = _m_named_nodes(endpoint_raw[".m"])
        html_sections = _html_field_sections(endpoint_raw[".html"])
        field_projection["std_top_fields"] = [value["tag"] for value in top]
        field_projection["std_marker_node_count"] = len(std_nodes)
        field_projection["std_container_node_count"] = sum(
            value["is_container"] for value in std_nodes)
        field_projection["m_id_count"] = len(_m_id_tokens(endpoint_raw[".m"]))
        field_projection["m_nonroot_named_node_count"] = len(m_nodes)
        field_projection["html_primary_id"] = _html_primary(
            endpoint_raw[".html"])[0]
        field_projection["html_field_section_count"] = len(html_sections)
        parse_body["representation_evidence_graph"] = _representation_graph(
            endpoint_raw, std_nodes, m_nodes, html_sections,
            row["source_locator"])
    parse_body["field_projection"] = field_projection
    parse_raw = CI.canonical_bytes(parse_body)
    bindings = {
        "parse_envelope": _artifact(
            artifacts, PARSE_ENVELOPE_SCHEMA, parse_raw),
        "source_schema": _artifact(
            artifacts, "ghy-legacy-mtc-glossary@v1", legacy_glossary_raw,
            media_type="text/plain"),
        "source_adapter": _artifact(
            artifacts, LEGACY_ADAPTER_CONTRACT_SCHEMA,
            adapter_contract_raw),
        "semantic_profile": _artifact(
            artifacts, LEGACY_SEMANTIC_SCHEMA, semantic_raw),
    }

    raw_fields = []
    items = []
    subject = semantic["subject_level"]
    source_subject = row["legacy_record_id"]

    # The anchor itself has exactly one terminal disposition: catalog
    # membership.  Only genuine non-whitespace context ranges outside that
    # anchor become separate unresolved leaf occurrences.
    items_by_id = {value["item_id"]: value
                   for value in universe["body"]["source_items"]}
    legacy_anchor_fields = []
    for anchor_index, anchor in enumerate(row["listing_anchors"]):
        source_item = items_by_id[anchor["listing_raw_item_id"]]
        listing_raw = _read(os.path.join(
            legacy_capture_root, *source_item["relative_path"].split("/")))
        occurrences = _listing_anchor_occurrences(
            listing_raw, row["source_locator"])
        occurrence_index = anchor["anchor_occurrence_index"]
        try:
            snippet, context = occurrences[occurrence_index]
        except IndexError as exc:
            raise GHYNativeClaimRejected("GHY listing anchor disappeared") from exc
        if anchor["anchor_body"] != {
                "byte_length": len(snippet), "sha256": _sha256(snippet)}:
            raise GHYNativeClaimRejected("GHY listing anchor binding changed")
        if (
                anchor["context_role"] != "containing_source_line_unparsed" or
                anchor["context_body"] != {
                    "byte_length": len(context), "sha256": _sha256(context)}):
            raise GHYNativeClaimRejected("GHY listing context binding changed")
        key = "listing-anchor/%04d" % anchor_index
        field = _raw_field(
            artifacts, occurrence, bindings, key,
            anchor["listing_raw_item_id"],
            "legacy-listing/%s/anchor/%d" % (
                anchor["listing_relative_path"], occurrence_index), snippet)
        raw_fields.append(field)
        legacy_anchor_fields.append(field)
        offset = context.find(snippet)
        if offset < 0 or context.find(snippet, offset + 1) >= 0:
            raise GHYNativeClaimRejected(
                "GHY listing context does not contain one anchor occurrence")
        for side, residual in (
                ("prefix", context[:offset]),
                ("suffix", context[offset + len(snippet):])):
            if not residual.strip():
                continue
            context_key = "listing-context/%04d/%s" % (anchor_index, side)
            context_field = _raw_field(
                artifacts, occurrence, bindings, context_key,
                anchor["listing_raw_item_id"],
                "legacy-listing/%s/context/%d/%s" % (
                    anchor["listing_relative_path"], occurrence_index, side),
                residual)
            raw_fields.append(context_field)
            items.append(_nonassertion(
                occurrence, bindings, context_key,
                "SOURCE_SEMANTICS_UNRESOLVED", [context_field],
                "ghy-listing-row-or-section-context-residual@v1-candidate"))

    if row["endpoint_availability_state"] == "SOURCE_LOCATOR_UNAVAILABLE":
        systematic_payload = _payload(artifacts, {
            "claim_kind": "source_listed_systematic_catalog_locator_occurrence",
            "source_locator": row["source_locator"],
            "systematic_locator_kind": row["successor_record_kind"],
            "legacy_listing_anchor_count": len(legacy_anchor_fields),
            "endpoint_availability_state": "SOURCE_LOCATOR_UNAVAILABLE",
            "mtc_object_existence_asserted": False,
            "category_identity_authority_asserted": False,
            "category_equivalence_authority_asserted": False,
            "source_correctness_authority_asserted": False,
        })
        items.append(_assertion(
            occurrence, bindings, legacy_anchor_fields,
            item_key="legacy-source:systematic-catalog-locator-membership",
            payload=systematic_payload,
            assertion_profile=semantic["field_semantics"][
                "legacy_systematic_locator_membership"]["assertion_profile"],
            subject_level=semantic["systematic_subject_level"],
            source_subject_key=row["legacy_record_id"],
            convention="ghy-legacy-systematic-catalog-listing@v1-candidate"))
        items.append(NATIVE.build_non_assertion_item(
            occurrence, bindings, "endpoint-availability",
            "SOURCE_LOCATOR_UNAVAILABLE", ["endpoint-availability"], [],
            detail_profile=(
                "ghy-systematic-source-locator-endpoints-unavailable@v1-candidate"),
            evidence_artifacts=[source_record]))
    else:
        std_receipt = receipts[".std"]
        m_receipt = receipts[".m"]

        # Every physical m leaf is a raw occurrence.  Exact discriminant/qdims
        # correlations share the corresponding std terminal item; other m
        # leaves receive their own unresolved or integrity disposition.
        std_by_logical = {value["logical_path"]: value for value in std_nodes}
        exact_m_fields_by_std_key = {}
        for node in m_nodes:
            correlation = _std_m_correlation(std_by_logical, node)
            if node["is_container"]:
                continue
            key = "m-leaf/" + node["path"]
            field = _raw_field(
                artifacts, occurrence, bindings, key,
                m_receipt["raw_item_id"], key, node["raw"])
            raw_fields.append(field)
            if correlation == "EXACT_DECODED_VALUE_EQUALITY":
                std_node = std_by_logical[node["logical_path"]]
                exact_m_fields_by_std_key.setdefault(
                    "std/" + std_node["path"], []).append(field)
            elif node["raw_tag"] != node["tag"]:
                items.append(_nonassertion(
                    occurrence, bindings, key,
                    "SOURCE_INTEGRITY_RESIDUAL", [field],
                    "ghy-mathematica-raw-key-normalization-residual@v1-candidate",
                    evidence=[bindings["parse_envelope"]]))
            elif correlation == "DECODED_VALUE_CONFLICT":
                items.append(_nonassertion(
                    occurrence, bindings, key,
                    "SOURCE_INTEGRITY_RESIDUAL", [field],
                    "ghy-std-m-decoded-value-conflict@v1-candidate",
                    evidence=[bindings["parse_envelope"]]))
            else:
                items.append(_nonassertion(
                    occurrence, bindings, key,
                    "SOURCE_SEMANTICS_UNRESOLVED", [field],
                    ("ghy-mathematica-path-only-correlation-unresolved@v1-candidate"
                     if correlation ==
                     "PATH_ONLY_LEAF_CORRELATION_UNRESOLVED" else
                     "ghy-mathematica-leaf-absent-in-std-representation@v1-candidate")))

        top_blocks = _top_blocks(endpoint_raw[".std"])
        by_tag = {}
        for block in top_blocks:
            by_tag.setdefault(block["tag"], []).append(block)

        # The std ID leaf and its listing anchors form one source-occurrence
        # assertion.  m/html IDs are correlation evidence in the parse graph;
        # an m-only secondary-ID group was inventoried once above.
        std_ids = by_tag.get("id", [])
        std_id_fields = []
        std_id_values = []
        for index, block in enumerate(std_ids):
            suffix = "" if len(std_ids) == 1 else "/%04d" % index
            field = _raw_field(
                artifacts, occurrence, bindings, "std/id" + suffix,
                std_receipt["raw_item_id"], "std/id" + suffix, block["raw"])
            raw_fields.append(field)
            std_id_fields.append(field)
            std_id_values.append(block["value"])
        mtc_record_payload = _payload(artifacts, {
            "claim_kind": "source_listed_mtc_record_occurrence",
            "source_locator": row["source_locator"],
            "std_source_ids": std_id_values,
            "legacy_listing_anchor_count": len(legacy_anchor_fields),
            "representation_correlation_evidence_bound": True,
            "complete_over_all_mathematical_mtcs_asserted": False,
            "proof_availability_asserted": False,
            "exact_category_mapping_authority_asserted": False,
        })
        items.append(_assertion(
            occurrence, bindings, legacy_anchor_fields + std_id_fields,
            item_key="legacy-source:listed-mtc-record",
            payload=mtc_record_payload,
            assertion_profile=semantic["field_semantics"][
                "legacy_listed_mtc_record"]["assertion_profile"],
            subject_level=semantic["subject_level"],
            source_subject_key=source_subject,
            convention="ghy-legacy-listed-mtc-record@v1-candidate"))

        # Every non-ID std leaf receives exactly one terminal disposition.
        for tag, blocks in sorted(by_tag.items()):
            if tag == "id":
                continue
            for duplicate_index, block in enumerate(blocks):
                suffix = "" if len(blocks) == 1 else "/%04d" % duplicate_index
                base_key = "std/%s%s" % (tag, suffix)
                if tag == "central_charge":
                    field = _raw_field(
                        artifacts, occurrence, bindings, base_key,
                        std_receipt["raw_item_id"], base_key, block["raw"])
                    raw_fields.append(field)
                    try:
                        central = _fraction_token(block["value"])
                    except (ValueError, ZeroDivisionError):
                        items.append(_nonassertion(
                            occurrence, bindings, base_key,
                            "SOURCE_PARSE_UNRESOLVED", [field],
                            "ghy-central-charge-parse-unresolved@v1-candidate"))
                    else:
                        payload = _payload(artifacts, {
                            "claim_kind": "central_charge_mod_8",
                            "source_token": block["value"],
                            "exact_value_mod_8": _fraction_text(central, 8),
                        })
                        items.append(_assertion(
                            occurrence, bindings, field, item_key=base_key,
                            payload=payload,
                            assertion_profile=semantic["field_semantics"][
                                "central_charge"]["assertion_profile"],
                            subject_level=subject,
                            source_subject_key=source_subject,
                            convention="ghy-central-charge-rational-mod-8@v1-candidate"))
                elif tag == "simple":
                    fields, new_items = _simple_items(
                        block, base_key, std_receipt["raw_item_id"],
                        occurrence, bindings, artifacts, semantic,
                        source_subject, bindings["parse_envelope"],
                        exact_m_fields_by_std_key)
                    raw_fields.extend(fields)
                    items.extend(new_items)
                elif tag == "simpleorbits":
                    fields, new_items = _simple_orbit_items(
                        block, base_key, std_receipt["raw_item_id"],
                        occurrence, bindings, artifacts, semantic,
                        source_subject, bindings["parse_envelope"],
                        exact_m_fields_by_std_key)
                    raw_fields.extend(fields)
                    items.extend(new_items)
                else:
                    if tag == "properties":
                        property_lines = [
                            value.encode("utf-8") for value in block["lines"][1:]
                            if value.strip()]
                        occurrences = [
                            (base_key + "/token/%04d" % index, raw)
                            for index, raw in enumerate(property_lines)]
                        if not occurrences:
                            occurrences = [(base_key, block["raw"])]
                    else:
                        occurrences = _generic_leaf_occurrences(block, base_key)
                    for leaf_index, (leaf_key, leaf_raw) in enumerate(occurrences):
                        field = _raw_field(
                            artifacts, occurrence, bindings, leaf_key,
                            std_receipt["raw_item_id"], leaf_key, leaf_raw)
                        raw_fields.append(field)
                        if tag in _METADATA_TOP_FIELDS:
                            items.append(_nonassertion(
                                occurrence, bindings, leaf_key,
                                "SOURCE_METADATA_NONASSERTION", [field],
                                "ghy-source-metadata-field@v1-candidate"))
                        elif tag == "conjugate":
                            payload = _payload(artifacts, {
                                "claim_kind": "source_reported_conjugate_mtc_relation",
                                "source_conjugate_target": _raw_marker_value(
                                    leaf_raw),
                                "category_identity_authority_asserted": False,
                                "category_equivalence_authority_asserted": False,
                                "source_correctness_authority_asserted": False,
                            })
                            items.append(_assertion(
                                occurrence, bindings, field, item_key=leaf_key,
                                payload=payload,
                                assertion_profile=semantic["field_semantics"][
                                    "conjugate"]["assertion_profile"],
                                subject_level=subject,
                                source_subject_key=source_subject,
                                convention="ghy-conjugate-source-id@v1-candidate"))
                        elif tag == "discriminant":
                            rule = semantic["field_semantics"]["discriminant"]
                            source_token = _raw_marker_value(leaf_raw)
                            numeric = _numeric_field_classification([source_token])
                            terminal_fields = [field] + list(
                                exact_m_fields_by_std_key.get(leaf_key, ()))
                            if numeric["terminal_disposition"] == (
                                    "SCIENTIFIC_ASSERTION"):
                                payload = _payload(artifacts, {
                                    "claim_kind": (
                                        "source_reported_totally_positive_"
                                        "cyclotomic_discriminant"),
                                    "raw_source_token": source_token,
                                    "raw_source_occurrence_exactly_reproduced": True,
                                    "comparison_applies_to": rule[
                                        "comparison_scope"],
                                    "classification_profile": rule[
                                        "classification_profile"],
                                    **numeric,
                                })
                                items.append(_assertion(
                                    occurrence, bindings, terminal_fields,
                                    item_key=leaf_key, payload=payload,
                                    assertion_profile=rule[
                                        "exact_literal_assertion_profile"],
                                    subject_level=subject,
                                    source_subject_key=source_subject,
                                    convention=(
                                        "ghy-discriminant-exact-literal@v1-candidate")))
                            else:
                                items.append(_nonassertion(
                                    occurrence, bindings, leaf_key,
                                    numeric["terminal_disposition"],
                                    terminal_fields,
                                    _numeric_nonassertion_detail(numeric, rule),
                                    evidence=[bindings["parse_envelope"]]))
                        elif tag == "properties":
                            try:
                                property_token = leaf_raw.decode("utf-8").strip()
                            except UnicodeDecodeError as exc:
                                raise GHYNativeClaimRejected(
                                    "GHY property token is not UTF-8") from exc
                            if property_token in _DEFINED_VOA_PROPERTIES:
                                payload = _payload(artifacts, {
                                    "claim_kind": (
                                        "source_reported_defined_voa_property"),
                                    "source_property_token": property_token,
                                    "source_glossary_definition": (
                                        _DEFINED_VOA_PROPERTIES[property_token]),
                                    "source_glossary_meaning_authenticated": True,
                                    "repo_mtc_or_umtc_profile_translation_authenticated": False,
                                    "category_equivalence_authority_asserted": False,
                                    "source_correctness_authority_asserted": False,
                                })
                                items.append(_assertion(
                                    occurrence, bindings, field,
                                    item_key=leaf_key, payload=payload,
                                    assertion_profile=semantic[
                                        "field_semantics"]["property_defined"][
                                            "assertion_profile"],
                                    subject_level=semantic[
                                        "voa_property_subject_level"],
                                    source_subject_key=source_subject,
                                    convention=(
                                        "ghy-defined-property-token@v1-candidate")))
                            else:
                                items.append(_nonassertion(
                                    occurrence, bindings, leaf_key,
                                    "SOURCE_SEMANTICS_UNRESOLVED", [field],
                                    semantic["field_semantics"][
                                        "property_undefined"]["detail_profile"]))
                        elif tag == "note":
                            items.append(_nonassertion(
                                occurrence, bindings, leaf_key,
                                "SOURCE_SEMANTICS_UNRESOLVED", [field],
                                semantic["field_semantics"]["note"][
                                    "detail_profile"]))
                        elif tag == "genera":
                            payload = _payload(artifacts,
                                _raw_scientific_payload(
                                    tag, leaf_key, "std_marker_tree",
                                    _raw_marker_value(leaf_raw)))
                            items.append(_assertion(
                                occurrence, bindings, field, item_key=leaf_key,
                                payload=payload,
                                assertion_profile=semantic["field_semantics"][
                                    "genera"]["assertion_profile"],
                                subject_level=subject,
                                source_subject_key=source_subject,
                                convention="ghy-std-native-field@v1-candidate"))
                        elif tag in {"fusion", "modular", "group"}:
                            items.append(_nonassertion(
                                occurrence, bindings, leaf_key,
                                ("SOURCE_INTEGRITY_RESIDUAL" if
                                 tag == "fusion" and
                                 _bracket_integrity_residual(block["raw"])
                                 else "SOURCE_SEMANTICS_UNRESOLVED"),
                                [field],
                                ("ghy-fusion-bracket-integrity-mismatch@v1-candidate"
                                 if tag == "fusion" and
                                 _bracket_integrity_residual(block["raw"])
                                 else semantic["field_semantics"][
                                     "representation_only_field"][
                                         "detail_profile"]),
                                evidence=([bindings["parse_envelope"]]
                                          if tag == "fusion" and
                                          _bracket_integrity_residual(
                                              block["raw"]) else ())))
                        else:
                            items.append(_nonassertion(
                                occurrence, bindings, leaf_key,
                                "SOURCE_SEMANTICS_UNRESOLVED", [field],
                                "ghy-present-native-field-semantics-unresolved@v1-candidate"))

        # Fixed slots make genuine source absence explicit, without confusing
        # it with endpoint unavailability.
        for tag in _EXPECTED_TOP_FIELDS:
            if tag not in by_tag:
                key = "std/%s" % tag
                items.append(NATIVE.build_non_assertion_item(
                    occurrence, bindings, key, "SOURCE_FIELD_ABSENT", [key], [],
                    detail_profile="ghy-std-top-field-absent@v1-candidate"))

        graph = parse_body["representation_evidence_graph"]
        cardinality_mismatches = [
            relation for relation in graph["derived_relations"]
            if relation["relation"] ==
            "rank_weight_cardinality_observation" and
            relation["equal"] is False]
        if len(cardinality_mismatches) > 1:
            raise GHYNativeClaimRejected(
                "GHY record has multiple rank/weight integrity relations")
        if cardinality_mismatches:
            relation_key = (
                "integrity-relation:rank-weight-cardinality-mismatch")
            items.append(NATIVE.build_non_assertion_item(
                occurrence, bindings, relation_key,
                "SOURCE_INTEGRITY_RESIDUAL", [relation_key], [],
                detail_profile=(
                    "ghy-rank-weight-cardinality-mismatch@v1-candidate"),
                evidence_artifacts=[bindings["parse_envelope"]]))
        primary_id = graph["primary_id_cross_representation_observation"]
        if primary_id[
                "glossary_primary_filename_id_matches_source_locator"] is False:
            relation_key = (
                "integrity-relation:source-locator-primary-filename-id-"
                "mismatch")
            items.append(NATIVE.build_non_assertion_item(
                occurrence, bindings, relation_key,
                "SOURCE_INTEGRITY_RESIDUAL", [relation_key], [],
                detail_profile=(
                    "ghy-source-locator-primary-filename-id-mismatch@"
                    "v1-candidate"),
                evidence_artifacts=[bindings["parse_envelope"]]))

    _validate_unique_terminal_partition(raw_fields, items)
    native_keys = sorted(value["native_item_key"] for value in items)
    raw_keys = sorted(value["source_field_occurrence_key"] for value in raw_fields)
    source_keys = sorted({key for value in items
                          for key in value["source_field_occurrence_keys"]})
    profile = NATIVE.build_profile(
        source_occurrence=occurrence, bindings=bindings,
        raw_fields=raw_fields, items=items,
        adapter_declared_native_item_keys=native_keys,
        adapter_declared_raw_field_occurrence_keys=raw_keys,
        adapter_declared_source_field_occurrence_keys=source_keys)
    return GHYNativeClaimCandidate(profile, artifacts)


def _simple_items(
        block, base_key, raw_item_id, occurrence, bindings, artifacts,
        semantic, source_subject, parse_evidence,
        exact_m_fields_by_std_key):
    children = _nested_blocks(block, _CHILD_MARKER)
    by_tag = {}
    for child in children:
        by_tag.setdefault(child["tag"], []).append(child)
    raw_fields = []
    items = []
    parsed_rank = None
    weight_count = None
    rank_field = None
    weight_field = None
    for tag, rows in sorted(by_tag.items()):
        for index, child in enumerate(rows):
            suffix = "" if len(rows) == 1 else "/%04d" % index
            key = "%s/%s%s" % (base_key, tag, suffix)
            field = _raw_field(
                artifacts, occurrence, bindings, key, raw_item_id, key,
                child["raw"])
            raw_fields.append(field)
            if tag == "number":
                try:
                    value = int(child["value"])
                    if value < 0:
                        raise ValueError
                except ValueError:
                    items.append(_nonassertion(
                        occurrence, bindings, key, "SOURCE_PARSE_UNRESOLVED",
                        [field], "ghy-rank-parse-unresolved@v1-candidate"))
                else:
                    parsed_rank = value if parsed_rank is None else parsed_rank
                    rank_field = field if rank_field is None else rank_field
                    payload = _payload(artifacts, {
                        "claim_kind": "simple_object_rank",
                        "exact_rank": value,
                        "derivation": "source_explicit_number",
                    })
                    items.append(_assertion(
                        occurrence, bindings, field, item_key=key,
                        payload=payload,
                        assertion_profile=semantic["field_semantics"]["rank"][
                            "assertion_profile"],
                        subject_level=semantic["subject_level"],
                        source_subject_key=source_subject,
                        convention="ghy-simple-object-count@v1-candidate"))
            elif tag == "weights":
                try:
                    values = _weight_values(child["value"])
                except (ValueError, ZeroDivisionError):
                    items.append(_nonassertion(
                        occurrence, bindings, key, "SOURCE_PARSE_UNRESOLVED",
                        [field],
                        "ghy-conformal-weights-parse-unresolved@v1-candidate"))
                else:
                    weight_count = len(values) if weight_count is None else weight_count
                    weight_field = field if weight_field is None else weight_field
                    payload = _payload(artifacts, {
                        "claim_kind": "conformal_weights_mod_1",
                        "source_tokens": [value.strip()
                                          for value in child["value"].split(",")],
                        "exact_values_mod_1": [
                            _fraction_text(value, 1) for value in values],
                        "entry_count": len(values),
                        "twist_or_t_matrix_interpretation_asserted": False,
                    })
                    items.append(_assertion(
                        occurrence, bindings, field, item_key=key,
                        payload=payload,
                        assertion_profile=semantic["field_semantics"]["weights"][
                            "assertion_profile"],
                        subject_level=semantic["subject_level"],
                        source_subject_key=source_subject,
                        convention="ghy-conformal-weights-rational-mod-1@v1-candidate",
                        ordering="ghy-source-simple-object-order@v1-candidate"))
            elif tag == "qdims":
                rule = semantic["field_semantics"]["qdims"]
                tokens = _split_top_level_commas(child["value"])
                terminal_fields = [field] + list(
                    exact_m_fields_by_std_key.get(key, ()))
                _append_qdim_terminal(
                    items, artifacts, occurrence, bindings, terminal_fields, key,
                    tokens, rule, subject_level=semantic["subject_level"],
                    source_subject=source_subject,
                    ordering="ghy-source-simple-object-order@v1-candidate")
            elif tag == "note":
                items.append(_nonassertion(
                    occurrence, bindings, key, "SOURCE_SEMANTICS_UNRESOLVED",
                    [field], semantic["field_semantics"]["note"][
                        "detail_profile"]))
            else:
                items.append(_nonassertion(
                    occurrence, bindings, key, "SOURCE_SEMANTICS_UNRESOLVED",
                    [field], "ghy-present-field-semantics-unresolved@v1-candidate"))
    for tag in ("number", "weights", "qdims"):
        if tag not in by_tag:
            key = "%s/%s" % (base_key, tag)
            items.append(NATIVE.build_non_assertion_item(
                occurrence, bindings, key, "SOURCE_FIELD_ABSENT", [key], [],
                detail_profile="ghy-simple-field-absent@v1-candidate"))
    # Rank/weight cardinality is a relation over already disposed leaves.  It
    # is retained in representation evidence, never minted as a second
    # terminal disposition for either source occurrence.
    return raw_fields, items


def _simple_orbit_items(
        block, base_key, raw_item_id, occurrence, bindings, artifacts,
        semantic, source_subject, parse_evidence,
        exact_m_fields_by_std_key):
    lines = block["lines"][1:]
    starts = [index for index, line in enumerate(lines)
              if line.strip() == "%%orbit"]
    raw_fields = []
    items = []
    counts = []
    count_fields = []
    if not starts:
        field = _raw_field(
            artifacts, occurrence, bindings, base_key, raw_item_id, base_key,
            block["raw"])
        return [field], [_nonassertion(
            occurrence, bindings, base_key, "SOURCE_PARSE_UNRESOLVED", [field],
            "ghy-simpleorbits-parse-unresolved@v1-candidate")]
    for orbit_index, start in enumerate(starts):
        end = starts[orbit_index + 1] if orbit_index + 1 < len(starts) else len(lines)
        orbit = {"lines": lines[start:end]}
        children = _nested_blocks(orbit, _ORBIT_CHILD_MARKER)
        by_tag = {}
        for child in children:
            by_tag.setdefault(child["tag"], []).append(child)
        for tag, rows in sorted(by_tag.items()):
            for duplicate_index, child in enumerate(rows):
                duplicate = "" if len(rows) == 1 else "/%04d" % duplicate_index
                key = "%s/orbit/%04d/%s%s" % (
                    base_key, orbit_index, tag, duplicate)
                field = _raw_field(
                    artifacts, occurrence, bindings, key, raw_item_id, key,
                    child["raw"])
                raw_fields.append(field)
                if tag == "number":
                    try:
                        value = int(child["value"])
                        if value < 0:
                            raise ValueError
                    except ValueError:
                        items.append(_nonassertion(
                            occurrence, bindings, key, "SOURCE_PARSE_UNRESOLVED",
                            [field], "ghy-orbit-count-parse-unresolved@v1-candidate"))
                    else:
                        counts.append(value)
                        count_fields.append(field)
                        payload = _payload(artifacts, {
                            "claim_kind": "source_reported_simple_orbit_object_count",
                            "orbit_index": orbit_index,
                            "exact_count": value,
                            "derivation": "source_explicit_orbit_number",
                        })
                        items.append(_assertion(
                            occurrence, bindings, field, item_key=key,
                            payload=payload,
                            assertion_profile=semantic["field_semantics"][
                                "orbit_simple_object_count"]["assertion_profile"],
                            subject_level=semantic["subject_level"],
                            source_subject_key=source_subject,
                            convention="ghy-simple-object-orbit-count@v1-candidate",
                            ordering="ghy-source-simple-orbit-order@v1-candidate"))
                elif tag == "weights":
                    try:
                        values = _weight_values(child["value"])
                    except (ValueError, ZeroDivisionError):
                        items.append(_nonassertion(
                            occurrence, bindings, key, "SOURCE_PARSE_UNRESOLVED",
                            [field],
                            "ghy-conformal-weights-parse-unresolved@v1-candidate"))
                    else:
                        payload = _payload(artifacts, {
                            "claim_kind": "conformal_weights_mod_1",
                            "orbit_index": orbit_index,
                            "source_tokens": [value.strip() for value in
                                              child["value"].split(",")],
                            "exact_values_mod_1": [
                                _fraction_text(value, 1) for value in values],
                            "entry_count": len(values),
                            "twist_or_t_matrix_interpretation_asserted": False,
                        })
                        items.append(_assertion(
                            occurrence, bindings, field, item_key=key,
                            payload=payload,
                            assertion_profile=semantic["field_semantics"][
                                "weights"]["assertion_profile"],
                            subject_level=semantic["subject_level"],
                            source_subject_key=source_subject,
                            convention=(
                                "ghy-conformal-weights-rational-mod-1@v1-candidate"),
                            ordering="ghy-source-simple-orbit-order@v1-candidate"))
                elif tag == "qdims":
                    rule = semantic["field_semantics"]["qdims"]
                    tokens = _split_top_level_commas(child["value"])
                    terminal_fields = [field] + list(
                        exact_m_fields_by_std_key.get(key, ()))
                    _append_qdim_terminal(
                        items, artifacts, occurrence, bindings,
                        terminal_fields, key,
                        tokens, rule,
                        subject_level=semantic["subject_level"],
                        source_subject=source_subject,
                        ordering="ghy-source-simple-orbit-order@v1-candidate",
                        orbit_index=orbit_index)
                else:
                    items.append(_nonassertion(
                        occurrence, bindings, key,
                        "SOURCE_SEMANTICS_UNRESOLVED", [field],
                        "ghy-present-field-semantics-unresolved@v1-candidate"))
        for tag in ("number", "weights", "qdims"):
            if tag not in by_tag:
                key = "%s/orbit/%04d/%s" % (base_key, orbit_index, tag)
                items.append(NATIVE.build_non_assertion_item(
                    occurrence, bindings, key, "SOURCE_FIELD_ABSENT", [key], [],
                    detail_profile="ghy-simple-orbit-field-absent@v1-candidate"))
    # The exact orbit-count sum is derived relation evidence.  The individual
    # source number leaves remain the only terminal occurrences.
    return raw_fields, items


def _current_support_occurrence_id(capture_id, occurrence_key):
    digest = _sha256(CI.canonical_bytes([
        "autotqft-ghy-current-support-occurrence@v1",
        capture_id, occurrence_key]))
    return "gannon_hoehn:current-support-sha256-" + digest


def _build_current_profile_base(
        *, support_summary, support_capture_id, source_record_body,
        occurrence_key, locator, semantic_raw, query_raw, adapter_raw,
        parse_body):
    artifacts = {}
    snapshot_raw = CI.canonical_bytes({
        "schema": "ghy-current-semantic-support-snapshot@v1-candidate",
        "capture_id": support_capture_id,
        "support": support_summary,
        "historical_enrichment_permitted": False,
    })
    record_raw = CI.canonical_bytes(source_record_body)
    snapshot = _artifact(
        artifacts, "ghy-current-semantic-support-snapshot@v1-candidate",
        snapshot_raw)
    source_record = _artifact(
        artifacts, source_record_body["schema"], record_raw)
    occurrence = NATIVE.build_source_occurrence(
        "gannon_hoehn",
        _current_support_occurrence_id(support_capture_id, occurrence_key),
        NATIVE.build_source_locator("SOURCE_LOCAL_LOGICAL_KEY", locator),
        snapshot, source_record)
    bindings = {
        "parse_envelope": _artifact(
            artifacts, parse_body["schema"], CI.canonical_bytes(parse_body)),
        "source_schema": _artifact(
            artifacts, SUPPORT_CAPTURE.QUERY_SCHEMA, query_raw),
        "source_adapter": _artifact(
            artifacts, CURRENT_ADAPTER_CONTRACT_SCHEMA, adapter_raw),
        "semantic_profile": _artifact(
            artifacts, SEMANTIC_SCHEMA, semantic_raw),
    }
    return artifacts, occurrence, bindings


def _finish_candidate(artifacts, occurrence, bindings, raw_fields, items):
    _validate_unique_terminal_partition(raw_fields, items)
    profile = NATIVE.build_profile(
        source_occurrence=occurrence, bindings=bindings,
        raw_fields=raw_fields, items=items,
        adapter_declared_native_item_keys=sorted(
            value["native_item_key"] for value in items),
        adapter_declared_raw_field_occurrence_keys=sorted(
            value["source_field_occurrence_key"] for value in raw_fields),
        adapter_declared_source_field_occurrence_keys=sorted({
            key for value in items
            for key in value["source_field_occurrence_keys"]}))
    return GHYNativeClaimCandidate(profile, artifacts)


def _build_current_membership_candidate(
        projection, row, *, support_bytes, semantic, semantic_raw,
        query_raw, adapter_raw):
    if not row["current_total_catalog_membership"]:
        raise GHYNativeClaimRejected(
            "systematic-only locator has no current catalog membership occurrence")
    support = projection["body"]["current_semantic_support"]
    anchor = row["current_total_catalog_anchor"]
    snippets = _listing_anchor_bytes(
        support_bytes["complete_mtc_list"], row["source_locator"])
    if len(snippets) != 1:
        raise GHYNativeClaimRejected("current MTC membership anchor is not unique")
    snippet = snippets[0]
    if anchor["anchor_body"] != {
            "byte_length": len(snippet), "sha256": _sha256(snippet)}:
        raise GHYNativeClaimRejected("current MTC membership anchor changed")
    source_record_body = {
        "schema": "ghy-current-mtc-membership-record@v1-candidate",
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "external_union_membership_authority": False,
        "legacy_denominator_record_count": projection["body"][
            "legacy_denominator_record_count"],
        "capture_id": projection["body"][
            "current_semantic_support_capture_id"],
        "source_locator": row["source_locator"],
        "current_total_catalog_anchor": anchor,
        "cross_time_legacy_record_id": row["legacy_record_id"],
        "cross_time_relation_role": "exact_locator_equality_only",
        "category_identity_authority": False,
        "historical_enrichment_authority": False,
    }
    parse_body = {
        "schema": "ghy-current-mtc-membership-parse-envelope@v1-candidate",
        "capture_id": source_record_body["capture_id"],
        "source_locator": row["source_locator"],
        "anchor_occurrence_count": 1,
        "current_pages_added_to_legacy_capture": False,
    }
    artifacts, occurrence, bindings = _build_current_profile_base(
        support_summary=support,
        support_capture_id=source_record_body["capture_id"],
        source_record_body=source_record_body,
        occurrence_key="total-catalog-membership/" + row["source_locator"],
        locator="current-support/total-catalog-membership/" + row["source_locator"],
        semantic_raw=semantic_raw, query_raw=query_raw, adapter_raw=adapter_raw,
        parse_body=parse_body)
    field = _raw_field(
        artifacts, occurrence, bindings, "total-catalog/membership-anchor",
        anchor["request_id"],
        "current-total-mtc/%s" % row["source_locator"], snippet)
    payload = _payload(artifacts, {
        "claim_kind": "source_listed_mtc_occurrence",
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "external_union_membership_authority_asserted": False,
        "source_locator": row["source_locator"],
        "current_total_catalog_membership": True,
        "complete_over_all_mathematical_mtcs_asserted": False,
        "proof_availability_asserted": False,
        "exact_category_mapping_authority_asserted": False,
    })
    item = _assertion(
        occurrence, bindings, field, item_key="total-catalog:mtc-membership",
        payload=payload,
        assertion_profile=semantic["field_semantics"][
            "current_total_catalog_membership"]["assertion_profile"],
        subject_level=semantic["current_support_subject_level"],
        source_subject_key=row["source_locator"],
        convention="ghy-current-total-catalog-membership@v1-candidate")
    return _finish_candidate(
        artifacts, occurrence, bindings, [field], [item])


def _build_current_global_candidate(
        projection, *, support_bytes, semantic, semantic_raw,
        query_raw, adapter_raw):
    support = projection["body"]["current_semantic_support"]
    capture_id = projection["body"]["current_semantic_support_capture_id"]
    locators = sorted(
        row["source_locator"] for row in projection["body"]["records"]
        if row["current_total_catalog_membership"])
    source_record_body = {
        "schema": "ghy-current-semantic-support-global-record@v1-candidate",
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "external_union_membership_authority": False,
        "legacy_denominator_record_count": projection["body"][
            "legacy_denominator_record_count"],
        "capture_id": capture_id,
        "support": support,
        "current_total_catalog_locators": locators,
        "current_total_catalog_locator_count": len(locators),
        "current_total_catalog_locator_set_sha256": _sha256(
            CI.canonical_bytes(locators)),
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
    artifacts, occurrence, bindings = _build_current_profile_base(
        support_summary=support, support_capture_id=capture_id,
        source_record_body=source_record_body,
        occurrence_key="semantic-support-global",
        locator="current-support/semantic-support-global",
        semantic_raw=semantic_raw, query_raw=query_raw, adapter_raw=adapter_raw,
        parse_body=parse_body)
    response_by_role = {value["resource_role"]: value
                        for value in support["responses"]}
    raw_fields = []
    items = []
    whole_fields = {}
    for role in sorted(support_bytes):
        if role == "known_mtc_isomorphisms":
            continue
        key = "support-page/%s" % role
        response = response_by_role[role]
        field = _raw_field(
            artifacts, occurrence, bindings, key, response["request_id"],
            "current-support-page/" + response["relative_url"],
            support_bytes[role])
        raw_fields.append(field)
        whole_fields[role] = field

    for role, detail in (
            ("database_homepage", "ghy-current-homepage-role-metadata@v1-candidate"),
            ("mtc_glossary", "ghy-current-glossary-semantics-metadata@v1-candidate"),
            ("correctness_notice", "ghy-source-correctness-and-proof-availability-qualification@v1-candidate"),
            ("known_bugs", "ghy-known-numeric-approximation-limitations@v1-candidate")):
        items.append(_nonassertion(
            occurrence, bindings, "support-page:%s" % role,
            "SOURCE_METADATA_NONASSERTION", [whole_fields[role]], detail))

    status_payload = _payload(artifacts, {
        "claim_kind": "source_reported_current_catalog_scope",
        "annex_role": "VALIDATION_SUPPORT_ANNEX",
        "external_union_membership_authority_asserted": False,
        "source_scope_text": "currently_only_unitary_rational_voas_and_mtcs",
        "quantified_membership_set": "current_total_catalog_membership_set",
        "membership_locator_count": len(locators),
        "membership_locator_set_sha256": _sha256(CI.canonical_bytes(locators)),
        "repo_compatible_unitary_ribbon_profile_asserted": False,
        "translation_hypotheses_authenticated": False,
        "source_correctness_authority_asserted": False,
    })
    items.append(_assertion(
        occurrence, bindings,
        [whole_fields["database_status"], whole_fields["complete_mtc_list"]],
        item_key="support-page:current-catalog-scope",
        payload=status_payload,
        assertion_profile=semantic["field_semantics"][
            "current_database_scope"]["assertion_profile"],
        subject_level=semantic["current_support_subject_level"],
        source_subject_key="current-total-catalog-membership-set",
        convention="ghy-current-database-status-scope@v1-candidate"))

    # Partition the exact page into ordered line occurrences.  A synthetic
    # empty line represents an empty page, so no source byte state disappears.
    isomorphism_raw = support_bytes["known_mtc_isomorphisms"]
    isomorphism_lines = isomorphism_raw.splitlines(keepends=True)
    if not isomorphism_lines:
        isomorphism_lines = [b""]
    if b"".join(isomorphism_lines) != isomorphism_raw:
        raise GHYNativeClaimRejected(
            "current isomorphism line partition does not restore the page")
    for index, line in enumerate(isomorphism_lines):
        key = "known-mtc-isomorphism/line/%04d" % index
        field = _raw_field(
            artifacts, occurrence, bindings, key,
            response_by_role["known_mtc_isomorphisms"]["request_id"],
            key, line)
        raw_fields.append(field)
        if not line.strip():
            items.append(_nonassertion(
                occurrence, bindings,
                "known-mtc-isomorphism:blank-line:%04d" % index,
                "SOURCE_METADATA_NONASSERTION", [field],
                ("ghy-known-mtc-isomorphism-blank-line-metadata@"
                 "v1-candidate")))
            continue
        try:
            ids = [value.strip() for value in line.decode("utf-8").strip().split(",")]
        except UnicodeDecodeError as exc:
            raise GHYNativeClaimRejected(
                "current isomorphism line is not UTF-8") from exc
        if len(ids) < 2 or any(not value for value in ids):
            raise GHYNativeClaimRejected(
                "current isomorphism line is not a relation group")
        payload = _payload(artifacts, {
            "claim_kind": "source_reported_mtc_isomorphism_group",
            "source_ids": ids,
            "exact_category_mapping_authority_asserted": False,
            "category_equivalence_authority_asserted": False,
            "source_correctness_authority_asserted": False,
        })
        items.append(_assertion(
            occurrence, bindings, field,
            item_key="known-mtc-isomorphism:group:%04d" % index,
            payload=payload,
            assertion_profile=semantic["field_semantics"]["id_secondary"][
                "assertion_profile"],
            subject_level=semantic["current_support_subject_level"],
            source_subject_key="known-mtc-isomorphisms/group/%04d" % index,
            convention="ghy-known-mtc-isomorphism-list@v1-candidate"))
    return _finish_candidate(artifacts, occurrence, bindings, raw_fields, items)


class GHYCurrentSupportSession:
    """Build the separately timed current validation-support annex only."""

    __slots__ = (
        "_universe", "_projection", "_records", "_legacy_root",
        "_semantic", "_semantic_raw", "_query_raw", "_support_bytes",
        "_legacy_glossary_raw", "_adapter_raw")

    def __init__(
            self, universe, *, legacy_capture_root, artifact_root,
            source_registry, current_semantic_support_root,
            semantic_profile_path=SEMANTIC_PROFILE_PATH,
            adapter_contract_path=CURRENT_ADAPTER_CONTRACT_PATH):
        exact = CI.loads_exact_json(CI.canonical_json(universe))
        projection = build_current_support_annex_projection(
            exact, legacy_capture_root=legacy_capture_root,
            artifact_root=artifact_root, source_registry=source_registry,
            current_semantic_support_root=current_semantic_support_root,
            semantic_profile_path=semantic_profile_path)
        semantic, semantic_raw = load_semantic_profile(semantic_profile_path)
        _query, query_raw = SUPPORT_CAPTURE.load_query_manifest()
        _support, support_bytes = SUPPORT_CAPTURE.response_bytes_by_role(
            current_semantic_support_root)
        legacy_capture = LEGACY_CAPTURE.validate_capture(legacy_capture_root)
        glossary_rows = [
            value for value in legacy_capture["body"]["responses"]
            if value["request_role"] == "source_auxiliary" and
            value["auxiliary_relative_path"] == "glossary.txt"]
        if len(glossary_rows) != 1:
            raise GHYNativeClaimRejected("legacy GHY glossary is not unique")
        legacy_glossary_raw = _bound_body(
            legacy_capture_root, glossary_rows[0]["body"], "legacy glossary")
        records = {row["legacy_record_id"]: row
                   for row in projection["body"]["records"]}
        if len(records) != len(projection["body"]["records"]):
            raise GHYNativeClaimRejected("GHY successor record IDs alias")
        self._universe = exact
        self._projection = projection
        self._records = records
        self._legacy_root = os.path.realpath(legacy_capture_root)
        self._semantic = semantic
        self._semantic_raw = semantic_raw
        self._query_raw = query_raw
        self._support_bytes = dict(support_bytes)
        self._legacy_glossary_raw = legacy_glossary_raw
        _contract, contract_raw = _load_adapter_contract(
            adapter_contract_path, CURRENT_ADAPTER_CONTRACT_SCHEMA,
            legacy=False)
        self._adapter_raw = contract_raw

    @property
    def projection(self):
        return CI.loads_exact_json(CI.canonical_json(self._projection))

    def supported_record_ids(self):
        return tuple(sorted(self._records))

    def current_membership_locators(self):
        """Return the exact captured locator set in the current catalog page."""
        return tuple(sorted(
            row["source_locator"] for row in self._records.values()
            if row["current_total_catalog_membership"]))

    def build_current_global(self):
        """Build the one global current-support occurrence/profile."""
        return _build_current_global_candidate(
            self._projection, support_bytes=self._support_bytes,
            semantic=self._semantic, semantic_raw=self._semantic_raw,
            query_raw=self._query_raw, adapter_raw=self._adapter_raw)

    def build_current_membership(self, source_locator):
        """Build one current catalog-membership occurrence, never legacy."""
        rows = [row for row in self._records.values()
                if row["source_locator"] == source_locator]
        if len(rows) != 1:
            raise GHYNativeClaimRejected(
                "current membership locator is absent or aliased")
        return _build_current_membership_candidate(
            self._projection, rows[0], support_bytes=self._support_bytes,
            semantic=self._semantic, semantic_raw=self._semantic_raw,
            query_raw=self._query_raw, adapter_raw=self._adapter_raw)

    def build_current_memberships(self, source_locators):
        if isinstance(source_locators, (str, bytes)):
            raise GHYNativeClaimRejected(
                "current membership request is not a sequence")
        requested = list(source_locators)
        if (
                any(not isinstance(value, str) or not value for value in requested) or
                len(requested) != len(set(requested))):
            raise GHYNativeClaimRejected(
                "current membership request is invalid or duplicated")
        return {value: self.build_current_membership(value)
                for value in sorted(requested)}

    def build(self, record_id):
        raise GHYNativeClaimRejected(
            "current validation-support annex cannot build a legacy profile")

    def build_many(self, record_ids):
        raise GHYNativeClaimRejected(
            "current validation-support annex cannot build legacy profiles")


class GHYNativeClaimSession:
    """Time-local legacy session with no current-support input or dependency."""

    __slots__ = (
        "_universe", "_projection", "_records", "_legacy_root",
        "_semantic", "_semantic_raw", "_legacy_glossary_raw",
        "_adapter_contract_raw")

    def __init__(
            self, universe, *, legacy_capture_root, artifact_root,
            source_registry,
            semantic_profile_path=LEGACY_SEMANTIC_PROFILE_PATH,
            adapter_contract_path=LEGACY_ADAPTER_CONTRACT_PATH):
        exact = CI.loads_exact_json(CI.canonical_json(universe))
        projection = build_legacy_successor_projection(
            exact, legacy_capture_root=legacy_capture_root,
            artifact_root=artifact_root, source_registry=source_registry,
            semantic_profile_path=semantic_profile_path)
        semantic, semantic_raw = load_legacy_semantic_profile(
            semantic_profile_path)
        _contract, adapter_contract_raw = _load_adapter_contract(
            adapter_contract_path, LEGACY_ADAPTER_CONTRACT_SCHEMA,
            legacy=True)
        capture = LEGACY_CAPTURE.validate_capture(legacy_capture_root)
        glossary_rows = [
            value for value in capture["body"]["responses"]
            if value["request_role"] == "source_auxiliary" and
            value["auxiliary_relative_path"] == "glossary.txt"]
        if len(glossary_rows) != 1:
            raise GHYNativeClaimRejected("legacy GHY glossary is not unique")
        glossary_raw = _validate_legacy_glossary(_bound_body(
            legacy_capture_root, glossary_rows[0]["body"],
            "legacy glossary"))
        records = {value["legacy_record_id"]: value
                   for value in projection["body"]["records"]}
        if len(records) != len(projection["body"]["records"]):
            raise GHYNativeClaimRejected("GHY legacy record IDs alias")
        self._universe = exact
        self._projection = projection
        self._records = records
        self._legacy_root = os.path.realpath(legacy_capture_root)
        self._semantic = semantic
        self._semantic_raw = semantic_raw
        self._legacy_glossary_raw = glossary_raw
        self._adapter_contract_raw = adapter_contract_raw

    @property
    def projection(self):
        return CI.loads_exact_json(CI.canonical_json(self._projection))

    def supported_record_ids(self):
        return tuple(sorted(self._records))

    def build(self, record_id):
        try:
            row = self._records[record_id]
        except KeyError as exc:
            raise GHYNativeClaimRejected(
                "GHY legacy successor lacks the requested record") from exc
        return _build_record_candidate(
            self._universe, self._projection, row,
            legacy_capture_root=self._legacy_root,
            semantic=self._semantic, semantic_raw=self._semantic_raw,
            legacy_glossary_raw=self._legacy_glossary_raw,
            adapter_contract_raw=self._adapter_contract_raw)

    def build_many(self, record_ids):
        if isinstance(record_ids, (str, bytes)):
            raise GHYNativeClaimRejected("GHY bulk request is not a sequence")
        requested = list(record_ids)
        if (
                any(not isinstance(value, str) or not value
                    for value in requested) or
                len(requested) != len(set(requested))):
            raise GHYNativeClaimRejected(
                "GHY bulk request contains an invalid or duplicate ID")
        return {record_id: self.build(record_id)
                for record_id in sorted(requested)}


def build_record_profile(
        universe, record_id, *, legacy_capture_root, artifact_root,
        source_registry,
        semantic_profile_path=LEGACY_SEMANTIC_PROFILE_PATH,
        adapter_contract_path=LEGACY_ADAPTER_CONTRACT_PATH):
    """Standalone time-local legacy profile builder."""
    return GHYNativeClaimSession(
        universe, legacy_capture_root=legacy_capture_root,
        artifact_root=artifact_root, source_registry=source_registry,
        semantic_profile_path=semantic_profile_path,
        adapter_contract_path=adapter_contract_path).build(record_id)


def build_record_profiles(
        universe, record_ids, *, legacy_capture_root, artifact_root,
        source_registry,
        semantic_profile_path=LEGACY_SEMANTIC_PROFILE_PATH,
        adapter_contract_path=LEGACY_ADAPTER_CONTRACT_PATH):
    """Validate once and build an explicit finite record set."""
    return GHYNativeClaimSession(
        universe, legacy_capture_root=legacy_capture_root,
        artifact_root=artifact_root, source_registry=source_registry,
        semantic_profile_path=semantic_profile_path,
        adapter_contract_path=adapter_contract_path).build_many(record_ids)
