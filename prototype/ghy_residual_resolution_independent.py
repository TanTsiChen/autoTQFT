"""Independent replay of a proposal-only GHY residual-resolution artifact.

This implementation does not import the primary residual builder.  It parses
listing context with a byte-oriented extractor, checks the conflicting record
through the HTML representation rather than the primary machine-record
parsers, and invokes the independent GHY and Kac universe replayers before it
checks any proposed cross-source binding.

Success authenticates the proposal bytes only.  It does not release the
proposed mapping rule or grant equivalence, source-correctness, external-error,
product-input, ingest, or writer authority.
"""

import argparse
from fractions import Fraction
import hashlib
import html
import json
import os
import re

import jsonschema

import gen_kac_query_manifest_v2 as KAC_QUERY
import ghy_online_capture as CAPTURE
import source_universe as SOURCE
import source_universe_ghy_independent as GHY_REPLAY
import source_universe_kac_independent as KAC_REPLAY
import theory_candidate as CANDIDATE


SCHEMA = "ghy-residual-resolution-proposal@v1"
AUTHORITY = (
    "untrusted_ghy_residual_resolution_proposal_no_mapping_no_equivalence_"
    "no_external_error_no_writer_authority")
_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_residual_resolution_proposal_v1.schema.json")
SOURCE_REGISTRY_PATH = os.path.join(REPO, "sources", "manifest.json")
_ANCHOR = re.compile(
    r"<\s*A\b(?P<attrs>[^>]*)>(?P<label>.*?)<\s*/\s*A\s*>",
    flags=re.IGNORECASE | re.DOTALL)
_HREF = re.compile(
    r"\bhref\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+))",
    flags=re.IGNORECASE)
_HEADING = re.compile(
    r"<\s*LI\s*>\s*<\s*B\s*>(.*?)<\s*/\s*B\s*>",
    flags=re.IGNORECASE | re.DOTALL)
_WZW = re.compile(r"^km([ABCDEFG])(\d+)_(\d+)$")


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _proposal_id(body):
    return "ghy-residual-resolution-proposal-sha256:" + _sha(
        b"autoTQFT\0ghy-residual-resolution-proposal@v1\0" +
        _canonical_bytes(body))


def _load(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _plain(value):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", value)).split())


def _item_id(relative_path):
    return "gannon_hoehn:item-sha256:" + hashlib.sha256(
        b"autoTQFT\0ghy-source-item@v1\0" +
        relative_path.encode("utf-8")).hexdigest()


def _response_bytes(root, response):
    return open(os.path.join(root, response["body"]["file"]), "rb").read()


def _listing_anchors(raw):
    text = raw.decode("utf-8", errors="strict")
    anchors = []
    for match in _ANCHOR.finditer(text):
        href_match = _HREF.search(match.group("attrs"))
        if href_match is None:
            continue
        href = next(
            value for value in href_match.groups() if value is not None)
        headings = list(_HEADING.finditer(text, 0, match.start()))
        heading = _plain(headings[-1].group(1)) if headings else ""
        anchors.append({
            "href": href,
            "label": _plain(match.group("label")),
            "heading": heading,
        })
    return anchors


def _listing_occurrences(
        capture_root, capture_record, responses, universe_items):
    expected_href = capture_record["source_locator"] + ".html"
    occurrences = []
    for relative in capture_record["listing_relative_paths"]:
        response = next(
            row for row in responses
            if row["request_role"] == "listing" and
            row["listing_relative_path"] == relative)
        selected = [
            anchor for anchor in _listing_anchors(
                _response_bytes(capture_root, response))
            if anchor["href"] == expected_href
        ]
        if not selected:
            raise ValueError(
                "independent residual replay found no listing occurrence")
        item = universe_items[response["body"]["file"]]
        if item["item_id"] != _item_id(response["body"]["file"]):
            raise ValueError("independent listing item identity is stale")
        occurrences.extend({
            "listing_relative_path": relative,
            "raw_item_id": item["item_id"],
            **anchor,
        } for anchor in selected)
    return sorted(
        occurrences,
        key=lambda row: (
            row["listing_relative_path"], row["raw_item_id"], row["href"],
            row["label"], row["heading"]))


def _fraction(value):
    value = Fraction(value)
    return "%d/%d" % (value.numerator, value.denominator)


def _html_unchecked_simple(raw):
    text = raw.decode("utf-8", errors="replace")
    mtc, _end = GHY_REPLAY._field_block(text, "mtc")
    id_block, _end = GHY_REPLAY._field_block(mtc, "id")
    anchor = re.search(
        r"<\s*A\b[^>]*>([^<]+)<\s*/\s*A\s*>", id_block,
        flags=re.IGNORECASE)
    if anchor is None:
        raise ValueError("independent HTML conflict replay found no source ID")
    simple, _end = GHY_REPLAY._field_block(mtc, "simple")
    number, _end = GHY_REPLAY._field_block(simple, "number")
    weights, _end = GHY_REPLAY._field_block(simple, "weights")
    central, _end = GHY_REPLAY._field_block(mtc, "central_charge")
    weight_values = [
        _fraction(token.strip())
        for token in GHY_REPLAY._plain(weights).split(",") if token.strip()
    ]
    return {
        "source_record_declared_id": html.unescape(anchor.group(1)).strip(),
        "declared_simple_number": int(GHY_REPLAY._plain(number)),
        "listed_weight_count": len(weight_values),
        "listed_weights": weight_values,
        "central_charge": _fraction(GHY_REPLAY._plain(central)),
    }


def _validate_envelope(document):
    CANDIDATE._reject_floats(document)
    jsonschema.Draft202012Validator(json.load(open(
        SCHEMA_PATH, encoding="utf-8"))).validate(document)
    if document["body"]["authority"] != AUTHORITY:
        raise ValueError("independent residual replay found stale authority")
    if document["proposal_id"] != _proposal_id(document["body"]):
        raise ValueError("independent residual replay found stale identity")


def replay(
        proposal_path, *, capture_root, ghy_universe_path, ghy_artifact_root,
        kac_universe_path, kac_artifact_root, kac_capture_path,
        query_manifest_path, source_registry_path=SOURCE_REGISTRY_PATH):
    """Independently replay every source and proposed residual binding."""
    proposal, _proposal_raw = _load(
        proposal_path, "GHY residual proposal")
    _validate_envelope(proposal)
    source_registry, _registry_raw = _load(
        source_registry_path, "source registry")
    ghy_summary = GHY_REPLAY.replay(
        ghy_universe_path, capture_root=capture_root,
        artifact_root=ghy_artifact_root, source_registry=source_registry)
    kac_summary = KAC_REPLAY.replay(
        kac_universe_path, capture_path=kac_capture_path,
        artifact_root=kac_artifact_root, source_registry=source_registry,
        query_manifest_path=query_manifest_path)

    capture_root = os.path.realpath(capture_root)
    capture = CAPTURE.validate_capture(capture_root)
    ghy_universe, ghy_raw = _load(
        ghy_universe_path, "GHY source universe")
    kac_universe, kac_raw = _load(
        kac_universe_path, "Kac source universe")
    query, query_raw = _load(query_manifest_path, "Kac query manifest")
    KAC_QUERY.validate(query)
    inputs = proposal["body"]["inputs"]
    if inputs != {
            "ghy_capture_id": capture["capture_id"],
            "ghy_source_universe": {
                "schema": ghy_universe["schema"],
                "universe_id": ghy_universe["universe_id"],
                "sha256": _sha(ghy_raw),
            },
            "kac_source_universe": {
                "schema": kac_universe["schema"],
                "universe_id": kac_universe["universe_id"],
                "sha256": _sha(kac_raw),
            },
            "kac_query_manifest": {
                "schema": query["schema"],
                "id": query["id"],
                "sha256": _sha(query_raw),
            }}:
        raise ValueError("independent residual replay input binding is stale")

    responses = capture["body"]["responses"]
    response_by_id = {row["request_id"]: row for row in responses}
    capture_by_locator = {
        row["source_locator"]: row for row in capture["body"]["records"]}
    ghy_items = {
        item["relative_path"]: item
        for item in ghy_universe["body"]["source_items"]}
    ghy_records = {
        row["record_id"]: row for row in ghy_universe["body"]["records"]}
    kac_by_locator = {
        row["source_locator"]: row
        for row in kac_universe["body"]["records"]}
    query_points = {
        (row["algebra_type"], row["lie_rank"], row["level"]): row
        for row in query["query_points"]}
    proposal_records = proposal["body"]["records"]
    expected_residual_ids = sorted(
        row["record_id"] for row in ghy_universe["body"]["records"]
        if row["parse_state"] in {
            "SOURCE_FIELD_ABSENT", "SOURCE_PARSE_UNRESOLVED"})
    if [row["record_id"] for row in proposal_records] != expected_residual_ids:
        raise ValueError(
            "independent residual replay found omitted or extra source records")

    counts = {
        "WZW_COORDINATE_RECONSTRUCTION_PROPOSED": 0,
        "BROKEN_LISTING_LOCATOR": 0,
        "SOURCE_FIELD_CARDINALITY_CONFLICT": 0,
        "OTHER_UNRESOLVED": 0,
    }
    for row in proposal_records:
        source_record = ghy_records[row["record_id"]]
        locator = source_record["source_locator"]
        if not (
                row["source_locator"] == locator and
                row["source_parse_state"] == source_record["parse_state"] and
                row["source_state_preserved"] is True):
            raise ValueError("independent residual replay found source-state drift")
        capture_record = capture_by_locator[locator]
        occurrences = _listing_occurrences(
            capture_root, capture_record, responses, ghy_items)
        if row["listing_occurrences"] != occurrences:
            raise ValueError("independent listing-context replay disagrees")
        endpoints = {
            suffix: response_by_id[request_id]
            for suffix, request_id in capture_record[
                "endpoint_request_ids"].items()}
        statuses = {
            suffix: endpoints[suffix]["http_status"]
            for suffix in (".html", ".m", ".std")}
        if row["endpoint_statuses"] != statuses:
            raise ValueError("independent endpoint-status replay disagrees")

        kind = row["adjudication_kind"]
        counts[kind] += 1
        reconstruction = row["validation_reconstruction"]
        match = _WZW.fullmatch(locator)
        if kind == "WZW_COORDINATE_RECONSTRUCTION_PROPOSED":
            if not (
                    match is not None and
                    source_record["parse_state"] == "SOURCE_FIELD_ABSENT" and
                    set(statuses.values()) == {404}):
                raise ValueError("independent WZW residual classification fails")
            algebra_type, rank_text, level_text = match.groups()
            coordinate = {
                "algebra_type": algebra_type,
                "lie_rank": int(rank_text),
                "level": int(level_text),
            }
            if not all(
                    occurrence["href"] == locator + ".html" and
                    occurrence["label"] == algebra_type + rank_text and
                    occurrence["heading"] == "Level %d:" % int(level_text)
                    for occurrence in occurrences):
                raise ValueError(
                    "independent source coordinate authentication fails")
            point = query_points.get((
                algebra_type, int(rank_text), int(level_text)))
            if point is None or "ghy_listing_universe" not in point[
                    "selection_sources"]:
                raise ValueError("independent Kac query binding is absent")
            kac_locator = "%s%s_%s" % (
                algebra_type, rank_text, level_text)
            kac_record = kac_by_locator[kac_locator]
            mappings = [
                value for value in kac_record["comparison_mappings"]
                if value["mapping_kind"] == "exact_necessary_invariants"]
            if len(mappings) != 1 or mappings[0]["state"] != "AVAILABLE":
                raise ValueError(
                    "independent Kac coordinate lacks one exact mapping")
            mapping = mappings[0]
            profile, profile_raw = _load(
                os.path.join(kac_artifact_root, mapping["artifact"]["file"]),
                "independently replayed Kac invariant profile")
            SOURCE.validate_exact_reference_invariants(profile)
            expected_kac = {
                "record_id": kac_record["record_id"],
                "source_locator": kac_locator,
                "mapping_id": mapping["mapping_id"],
                "profile_id": profile["profile_id"],
                "artifact": mapping["artifact"],
            }
            if not (
                    reconstruction["coordinate"] == coordinate and
                    reconstruction["kac_mapping"] == expected_kac and
                    _sha(profile_raw) == mapping["artifact"]["sha256"]):
                raise ValueError(
                    "independent exact Kac mapping replay disagrees")
        elif kind == "BROKEN_LISTING_LOCATOR":
            evidence = reconstruction["evidence"]
            expected_evidence = {
                "anchor_labels": sorted(set(
                    occurrence["label"] for occurrence in occurrences)),
                "hrefs": sorted(set(
                    occurrence["href"] for occurrence in occurrences)),
                "all_configured_endpoints_http_404": (
                    set(statuses.values()) == {404}),
                "inference_from_anchor_label_authorized": False,
            }
            if not (
                    source_record["parse_state"] == "SOURCE_FIELD_ABSENT" and
                    reconstruction["state"] == "UNRESOLVED" and
                    reconstruction["reason"] == "BROKEN_LISTING_LOCATOR" and
                    evidence == expected_evidence and locator.endswith("-")):
                raise ValueError("independent broken-locator replay disagrees")
        elif kind == "SOURCE_FIELD_CARDINALITY_CONFLICT":
            html_response = endpoints[".html"]
            if html_response["http_status"] != 200:
                raise ValueError("independent conflict replay lacks HTML source")
            exact = _html_unchecked_simple(
                _response_bytes(capture_root, html_response))
            expected_evidence = {
                **exact,
                "agreeing_machine_representations": [".m", ".std"],
                "exact_relation_under_test": (
                    "declared_simple_number_equals_listed_weight_count"),
                "exact_contradiction": "%d != %d" % (
                    exact["declared_simple_number"],
                    exact["listed_weight_count"]),
                "external_error_dossier_state": "NOT_CREATED_OR_RELEASED",
            }
            evidence = reconstruction["evidence"]
            if not (
                    source_record["parse_state"] ==
                    "SOURCE_PARSE_UNRESOLVED" and
                    evidence == expected_evidence and
                    exact["declared_simple_number"] !=
                    exact["listed_weight_count"] and
                    reconstruction["state"] == "UNRESOLVED" and
                    reconstruction["reason"] ==
                    "SOURCE_FIELD_CARDINALITY_CONFLICT"):
                raise ValueError("independent conflict relation is not exact")
        elif kind == "OTHER_UNRESOLVED":
            if not (
                    reconstruction["state"] == "UNRESOLVED" and
                    reconstruction["reason"] ==
                    "NO_AUTHENTICATED_RECONSTRUCTION" and
                    reconstruction["evidence"] == {
                        "source_diagnostics": source_record[
                            "source_diagnostics"]}):
                raise ValueError("independent generic residual is overstated")
        else:
            raise ValueError("independent residual replay found unknown kind")

    expected_summary = {
        "source_residual_count": len(proposal_records),
        "wzw_coordinate_reconstruction_count": counts[
            "WZW_COORDINATE_RECONSTRUCTION_PROPOSED"],
        "broken_listing_locator_count": counts["BROKEN_LISTING_LOCATOR"],
        "source_field_conflict_count": counts[
            "SOURCE_FIELD_CARDINALITY_CONFLICT"],
        "other_unresolved_count": counts["OTHER_UNRESOLVED"],
    }
    if proposal["body"]["summary"] != expected_summary:
        raise ValueError("independent residual replay found stale summary")
    return {
        **expected_summary,
        "ghy_universe_independent_replay": ghy_summary,
        "kac_universe_independent_replay": kac_summary,
        "comparison_mapping_released": False,
        "external_error_claimed": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--proposal", required=True)
    parser.add_argument("--capture-root", required=True)
    parser.add_argument("--ghy-universe", required=True)
    parser.add_argument("--ghy-artifact-root", required=True)
    parser.add_argument("--kac-universe", required=True)
    parser.add_argument("--kac-artifact-root", required=True)
    parser.add_argument("--kac-capture", required=True)
    parser.add_argument("--kac-query-manifest", required=True)
    parser.add_argument("--source-registry", default=SOURCE_REGISTRY_PATH)
    args = parser.parse_args(argv)
    result = replay(
        args.proposal, capture_root=args.capture_root,
        ghy_universe_path=args.ghy_universe,
        ghy_artifact_root=args.ghy_artifact_root,
        kac_universe_path=args.kac_universe,
        kac_artifact_root=args.kac_artifact_root,
        kac_capture_path=args.kac_capture,
        query_manifest_path=args.kac_query_manifest,
        source_registry_path=args.source_registry)
    print("ghy_residual_resolution_independent=PASS %s" % json.dumps(
        result, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
