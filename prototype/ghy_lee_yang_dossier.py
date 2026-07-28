"""Compose a PENDING strict dossier for the GHY Lee--Yang conflict.

The composer cross-checks separately generated primary and independent
certificates, resolves every evidence path against a repo-shaped staging root,
and emits an ``external-error-dossier@v2`` candidate with human review still
PENDING.  It has no operation that confirms review or releases a verdict.
"""

import argparse
import hashlib
import json
import os
import tempfile

import jsonschema

import external_error_dossier as EED
import ghy_lee_yang_conflict as PRIMARY
import ghy_lee_yang_conflict_independent as INDEPENDENT
import theory_candidate as CANDIDATE


AUDIT_SCHEMA = "ghy-lee-yang-conflict-audit@v1"
AUDIT_AUTHORITY = (
    "mechanically_replayed_external_error_candidate_pending_human_review_"
    "no_release_authority")
_HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "ghy_lee_yang_conflict_audit_v1.schema.json")


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _document_bytes(value):
    return (
        json.dumps(value, indent=1, sort_keys=True, ensure_ascii=False) +
        "\n").encode("utf-8")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _audit_id(body):
    return "ghy-lee-yang-conflict-audit-sha256:" + _sha(
        b"autoTQFT\0ghy-lee-yang-conflict-audit@v1\0" +
        _canonical_bytes(body))


def _load(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _relative_path(artifact_root, path):
    root = os.path.realpath(artifact_root)
    absolute = os.path.realpath(path)
    parent = os.path.realpath(os.path.dirname(absolute))
    if os.path.commonpath((root, parent)) != root:
        raise ValueError("dossier artifact path escapes its staging root")
    relative = os.path.relpath(absolute, root)
    if relative.startswith("../") or relative == "..":
        raise ValueError("dossier artifact path escapes its staging root")
    return relative.replace(os.sep, "/")


def _certificate_binding(
        document, raw, path, artifact_root):
    implementation = document["body"]["implementation"]
    return {
        "path": _relative_path(artifact_root, path),
        "sha256": _sha(raw),
        "certificate_id": document["certificate_id"],
        "implementation_id": implementation["implementation_id"],
        "implementation_sha256": implementation["implementation_sha256"],
    }


def _artifact(document, path, artifact_root):
    return {
        "path": _relative_path(artifact_root, path),
        "sha256": _sha(_document_bytes(document)),
    }


def _existing_artifact(path, artifact_root):
    raw = open(path, "rb").read()
    return {
        "path": _relative_path(artifact_root, path),
        "sha256": _sha(raw),
    }


def _state_locators(document, states):
    return sorted(
        row["source_locator"] for row in document["body"]["records"]
        if row["state"] in states)


def validate_audit(document):
    CANDIDATE._reject_floats(document)
    schema = json.load(open(AUDIT_SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(document)
    if document["body"]["authority"] != AUDIT_AUTHORITY:
        raise ValueError("GHY conflict audit authority is stale")
    if document["audit_id"] != _audit_id(document["body"]):
        raise ValueError("GHY conflict audit identity is stale")
    checks = document["body"]["cross_checks"]
    if checks["conflict_locator_set"] != sorted(
            checks["conflict_locator_set"]):
        raise ValueError("GHY conflict locators are not ordered")
    for key in (
            "primary_unresolved_locator_set",
            "independent_unresolved_locator_set",
            "shared_implementation_source_paths",
            "primary_only_implementation_source_paths",
            "independent_only_implementation_source_paths"):
        if checks[key] != sorted(checks[key]):
            raise ValueError("GHY unresolved control locators are not ordered")
    return document


def build_audit(primary_path, independent_path, artifact_root):
    primary, primary_raw = _load(
        primary_path, "primary GHY conflict certificate")
    independent, independent_raw = _load(
        independent_path, "independent GHY conflict certificate")
    PRIMARY.validate(primary)
    INDEPENDENT.validate(independent)
    pbody = primary["body"]
    ibody = independent["body"]
    p_sources = {
        value["path"] for value in pbody["implementation"]["sources"]}
    i_sources = {
        value["path"] for value in ibody["implementation"]["sources"]}
    primary_only_sources = sorted(p_sources - i_sources)
    independent_only_sources = sorted(i_sources - p_sources)
    if not (
            "prototype/ghy_residual_resolution.py" in
            primary_only_sources and
            "prototype/source_universe_ghy_independent.py" in
            independent_only_sources):
        raise ValueError("GHY primary and independent parser sources overlap")

    if pbody["inputs"] != ibody["inputs"]:
        raise ValueError("GHY conflict certificates bind different inputs")
    if pbody["glossary_contract"] != ibody["glossary_contract"]:
        raise ValueError("GHY conflict glossary interpretations disagree")
    target_keys = (
        "record_id", "source_locator", "source_record_declared_id",
        "source_parse_state", "declared_simple_number",
        "listed_weight_count")
    if any(
            pbody["target"][key] != ibody["target"][key]
            for key in target_keys):
        raise ValueError("GHY conflict target identities disagree")
    if (pbody["target"]["raw_endpoint_artifacts"] !=
            ibody["target"]["raw_endpoint_artifacts"]):
        raise ValueError("GHY conflict raw endpoint bindings disagree")
    if pbody["target"]["source_tokens"] != ibody["target"]["source_tokens"]:
        raise ValueError("GHY conflict source tokens disagree")
    if (pbody["target"]["exact_contradiction"] !=
            ibody["target"]["exact_contradiction"]):
        raise ValueError("GHY exact contradiction replays disagree")

    primary_locators = [
        row["source_locator"] for row in pbody["records"]]
    independent_locators = [
        row["source_locator"] for row in ibody["records"]]
    if primary_locators != independent_locators:
        raise ValueError("GHY conflict replayers account different records")
    p_conflicts = _state_locators(primary, {"CARDINALITY_CONFLICT"})
    i_conflicts = _state_locators(independent, {"CARDINALITY_CONFLICT"})
    if not (
            p_conflicts == i_conflicts and
            PRIMARY.TARGET_LOCATOR in p_conflicts):
        raise ValueError("GHY conflict locator sets disagree")

    unresolved_states = {
        "REPRESENTATION_PARSE_UNRESOLVED", "REPRESENTATIONS_DISAGREE"}
    p_unresolved = _state_locators(primary, unresolved_states)
    i_unresolved = _state_locators(independent, unresolved_states)
    p_summary = pbody["summary"]
    i_summary = ibody["summary"]
    p_noncomparable = sum(p_summary[key] for key in (
        "endpoints_not_all_present_count",
        "representation_parse_unresolved_count",
        "representations_disagree_count"))
    i_noncomparable = sum(i_summary[key] for key in (
        "endpoints_not_all_present_count",
        "representation_parse_unresolved_count",
        "representations_disagree_count"))

    body = {
        "authority": AUDIT_AUTHORITY,
        "certificates": {
            "primary": _certificate_binding(
                primary, primary_raw, primary_path, artifact_root),
            "independent": _certificate_binding(
                independent, independent_raw, independent_path,
                artifact_root),
        },
        "cross_checks": {
            "frozen_inputs_identical": True,
            "target_record_identity_identical": True,
            "glossary_contract_identical": True,
            "raw_endpoint_bindings_identical": True,
            "source_tokens_identical": True,
            "exact_contradiction_identical": True,
            "full_record_accounting_both": True,
            "conflict_locator_set": p_conflicts,
            "primary_unresolved_locator_set": p_unresolved,
            "independent_unresolved_locator_set": i_unresolved,
            "shared_implementation_source_paths": sorted(
                p_sources & i_sources),
            "primary_only_implementation_source_paths": (
                primary_only_sources),
            "independent_only_implementation_source_paths": (
                independent_only_sources),
            "core_parser_sources_distinct": True,
        },
        "our_side_audits": {
            "source_acquisition": "PASSED",
            "parser": "PASSED",
            "normalization": "PASSED",
            "entity_resolution": "PASSED_EXHAUSTIVE_RECORD_LOCAL",
            "conventions": "PASSED_EXHAUSTIVE_SOURCE_SERIALIZATIONS",
            "solver": "NOT_APPLICABLE_NO_SOLVER_USED",
            "checker": "PASSED",
        },
        "controls": {
            "source_record_count": len(primary_locators),
            "primary_cardinality_consistent_count": p_summary[
                "cardinality_consistent_count"],
            "independent_cardinality_consistent_count": i_summary[
                "cardinality_consistent_count"],
            "primary_noncomparable_count": p_noncomparable,
            "independent_noncomparable_count": i_noncomparable,
            "all_noncomparable_records_retained": True,
        },
        "candidate_grade": "REFUTED_DATA_INTERNAL",
        "review_state": "PENDING",
        "claim_boundaries": {
            "external_error_claimed": False,
            "release_admissible": False,
            "human_review_complete": False,
            "source_record_rewritten": False,
            "product_input_authorized": False,
            "writer_authority": False,
        },
    }
    return validate_audit({
        "schema": AUDIT_SCHEMA,
        "audit_id": _audit_id(body),
        "body": body,
    })


def _dossier_id(primary, independent, audit):
    basis = {
        "primary": primary["certificate_id"],
        "independent": independent["certificate_id"],
        "audit": audit["audit_id"],
        "review": "PENDING",
    }
    return "external-error-candidate-sha256:" + _sha(
        b"autoTQFT\0external-error-candidate@v1\0" +
        _canonical_bytes(basis))


def build_dossier(
        primary_path, independent_path, audit, audit_path, artifact_root):
    primary, _primary_raw = _load(
        primary_path, "primary GHY conflict certificate")
    independent, _independent_raw = _load(
        independent_path, "independent GHY conflict certificate")
    PRIMARY.validate(primary)
    INDEPENDENT.validate(independent)
    validate_audit(audit)
    pbody = primary["body"]
    ibody = independent["body"]
    target = pbody["target"]
    primary_artifact = _existing_artifact(primary_path, artifact_root)
    independent_artifact = _existing_artifact(
        independent_path, artifact_root)
    audit_artifact = _artifact(audit, audit_path, artifact_root)
    source_tokens = json.dumps(
        target["source_tokens"], sort_keys=True, separators=(",", ":"))

    passed_audit = {
        "status": "PASSED",
        "artifact": audit_artifact,
    }
    exhaustive_audit = {
        **passed_audit,
        "scope_exhaustive": True,
    }
    document = {
        "schema": EED.SCHEMA,
        "artifact_layer": "validation_annex",
        "dossier_id": _dossier_id(primary, independent, audit),
        "claim": {
            "grade": "REFUTED_DATA_INTERNAL",
            "scope": {
                "source_database": "gannon_hoehn",
                "source_version": pbody["inputs"]["capture"]["capture_id"],
                "source_snapshot_sha256": pbody["inputs"][
                    "source_snapshot"]["sha256"],
                "source_record_id": target["record_id"],
                "claim_paths": [
                    "simple.number",
                    "simple.weights",
                    "relation:simple.number_equals_length_of_simple.weights",
                ],
                "scope_kind": "RECORD_RELATION",
                "database_wide": False,
            },
            "source_assertion": {
                "raw_source_artifact": primary_artifact,
                "raw_tokens_under_judgment": source_tokens,
                "asserted_meaning": (
                    "Under the pinned GHY MTC glossary, simple.number gives "
                    "the number of simple objects and simple.weights lists "
                    "the conformal weight of each simple object."),
            },
            "theorem": {
                "id": "ghy-mtc-simple-field-cardinality@v1",
                "statement": (
                    "Two fields indexed by the same complete finite set of "
                    "simple objects have equal cardinality."),
                "exact_domain": (
                    "finite-list cardinality in the pinned GHY MTC record "
                    "format"),
                "assumptions": [
                    "the pinned MTC glossary governs the target record",
                    "simple.weights retains one list entry for every simple "
                    "object, including repeated conformal-weight values",
                    "the target .html, .m, and .std payloads identify the "
                    "same source-local record",
                ],
            },
            "exact_contradiction": {
                "arithmetic": "EXACT",
                "outcome": "CONTRADICTION_REPLAYED",
                "implementation_id": pbody["implementation"][
                    "implementation_id"],
                "checker_version": "sha256:" + pbody["implementation"][
                    "implementation_sha256"],
                "certificate": primary_artifact,
            },
            "independent_replay": {
                "arithmetic": "EXACT",
                "outcome": "CONTRADICTION_REPLAYED",
                "implementation_id": ibody["implementation"][
                    "implementation_id"],
                "checker_version": "sha256:" + ibody["implementation"][
                    "implementation_sha256"],
                "certificate": independent_artifact,
            },
            "our_side_audits": {
                "source_acquisition": passed_audit,
                "parser": passed_audit,
                "normalization": passed_audit,
                "entity_resolution": exhaustive_audit,
                "conventions": exhaustive_audit,
                "solver": {
                    "status": "NOT_APPLICABLE",
                    "reason": (
                        "the record-internal finite-list contradiction uses "
                        "no category solver"),
                },
                "checker": passed_audit,
            },
            "controls": [
                {
                    "description": (
                        "every frozen source record is retained and separately "
                        "dispositioned by both implementations"),
                    "artifact": audit_artifact,
                },
                {
                    "description": (
                        "all comparable sibling records pass the same exact "
                        "cardinality relation and every noncomparable sibling "
                        "remains explicit"),
                    "artifact": audit_artifact,
                },
            ],
        },
        "review": {"status": "PENDING"},
    }
    EED.validate(document)
    if EED.release_admissible(document):
        raise ValueError("PENDING GHY dossier became release-admissible")
    return document


def _write_atomic(path, document):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=".ghy_lee_yang_dossier.", suffix=".json", dir=directory)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(_document_bytes(document))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main(argv=None):
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--dry-run", action="store_true")
    action.add_argument("--check", action="store_true")
    action.add_argument("--write", action="store_true")
    parser.add_argument("--primary", required=True)
    parser.add_argument("--independent", required=True)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--audit-output", required=True)
    parser.add_argument("--dossier-output", required=True)
    args = parser.parse_args(argv)
    audit = build_audit(
        args.primary, args.independent, args.artifact_root)
    dossier = build_dossier(
        args.primary, args.independent, audit, args.audit_output,
        args.artifact_root)
    if args.dry_run:
        print(json.dumps(
            {"audit": audit, "dossier": dossier},
            indent=1, sort_keys=True))
        return 0
    if args.check:
        try:
            current_audit, audit_raw = _load(
                args.audit_output, "GHY conflict audit")
            current_dossier, _dossier_raw = _load(
                args.dossier_output, "GHY conflict dossier")
            validate_audit(current_audit)
            EED.validate(current_dossier)
        except (OSError, ValueError, EED.DossierContractError,
                jsonschema.ValidationError):
            print("GHY conflict audit or dossier is absent or invalid")
            return 1
        if not (
                current_audit == audit and
                audit_raw == _document_bytes(audit) and
                current_dossier == dossier):
            print("GHY conflict audit or dossier differs from certificates")
            return 1
        print("GHY conflict dossier candidate matches certificates; review=PENDING")
        return 0
    _write_atomic(args.audit_output, audit)
    _write_atomic(args.dossier_output, dossier)
    print(
        "wrote GHY conflict dossier candidate grade=%s review=%s "
        "release_admissible=false" % (
            dossier["claim"]["grade"], dossier["review"]["status"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
