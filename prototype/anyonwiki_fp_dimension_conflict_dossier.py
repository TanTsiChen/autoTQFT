"""Compose strictly PENDING AnyonWiki FP-dimension conflict dossiers.

The composer freshly replays the source-bound Python/SymPy and Julia/Nemo
certificates once each, compares their complete 353-record projections, and
then emits assertion-scoped ``external-error-dossier@v2`` candidates.  It has
no operation that confirms human review, assigns a record disposition,
rewrites an external source, or grants release/product authority.
"""

import argparse
import hashlib
import json
import os
import tempfile

import jsonschema

import anyonwiki_fp_dimension_conflict_evidence as EVIDENCE
import external_error_dossier as EED
import theory_candidate as CANDIDATE


AUDIT_SCHEMA = "anyonwiki-fp-dimension-conflict-audit@candidate-v1"
AUDIT_AUTHORITY = (
    "mechanically_replayed_fp_conflict_candidates_pending_human_review_"
    "no_release_authority")
IMPLEMENTATION_ID = "anyonwiki-fp-conflict-dossier-composer@candidate-v1"
_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
AUDIT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "anyonwiki_fp_dimension_conflict_audit_v1_candidate.schema.json")
_IMPLEMENTATION_PATHS = (
    "prototype/anyonwiki_fp_dimension_conflict_dossier.py",
    "prototype/anyonwiki_fp_dimension_conflict_evidence.py",
    "prototype/external_error_dossier.py",
    "prototype/schemas/anyonwiki_fp_dimension_conflict_audit_v1_candidate.schema.json",
    "prototype/schemas/external_error_dossier_v2.schema.json",
    "prototype/theory_candidate.py",
)
_BOUNDARIES = {
    "external_error_claimed": False,
    "release_admissible": False,
    "human_review_complete": False,
    "record_disposition_granted": False,
    "source_record_rewritten": False,
    "source_correctness_authority_granted": False,
    "mapping_authority_granted": False,
    "external_reproduction_authority_granted": False,
    "product_input_authorized": False,
    "writer_authority": False,
    "novelty_authority_granted": False,
    "census_authority_granted": False,
}


class AnyonWikiFPConflictDossierRejected(ValueError):
    """Raised when pending FP dossier evidence is incomplete or stale."""


def _canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _document_bytes(value):
    return (
        json.dumps(value, indent=1, sort_keys=True, ensure_ascii=False) +
        "\n").encode("utf-8")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _load(path, label):
    raw = open(path, "rb").read()
    return CANDIDATE._load_json_bytes(
        raw, label, allow_float=False), raw


def _relative(root, path):
    root = os.path.realpath(root)
    path = os.path.realpath(path)
    if os.path.commonpath((root, path)) != root:
        raise AnyonWikiFPConflictDossierRejected(
            "FP dossier artifact escapes its staging root")
    value = os.path.relpath(path, root).replace(os.sep, "/")
    if value in ("", ".", "..") or value.startswith("../"):
        raise AnyonWikiFPConflictDossierRejected(
            "FP dossier artifact has no portable relative path")
    return value


def _implementation():
    sources = []
    for relative in sorted(_IMPLEMENTATION_PATHS):
        raw = open(os.path.join(REPO, relative), "rb").read()
        sources.append({"path": relative, "sha256": _sha(raw)})
    return {
        "implementation_id": IMPLEMENTATION_ID,
        "implementation_sha256": _sha(
            b"autoTQFT\0anyonwiki-fp-dossier-composer@candidate-v1\0" +
            _canonical(sources)),
        "sources": sources,
    }


def _certificate_binding(document, raw, path, root):
    implementation = document["body"]["implementation"]
    return {
        "path": _relative(root, path),
        "sha256": _sha(raw),
        "certificate_id": document["certificate_id"],
        "implementation_id": implementation["implementation_id"],
        "implementation_sha256": implementation["implementation_sha256"],
    }


def _artifact_bytes(path, root):
    raw = open(path, "rb").read()
    return {"path": _relative(root, path), "sha256": _sha(raw)}


def _prospective_artifact(document, path, root):
    return {
        "path": _relative(root, path),
        "sha256": _sha(_document_bytes(document)),
    }


def _candidate_key(record, residual):
    return record["source_record_id"] + "#" + residual["assertion_key"]


def _audit_id(body):
    return "anyonwiki-fp-dimension-conflict-audit-sha256:" + _sha(
        b"autoTQFT\0anyonwiki-fp-conflict-audit@candidate-v1\0" +
        _canonical(body))


def _dossier_id(primary, independent, audit, candidate_key):
    return "external-error-dossier-sha256:" + _sha(
        b"autoTQFT\0anyonwiki-fp-conflict-dossier@candidate-v1\0" +
        primary["certificate_id"].encode("ascii") + b"\0" +
        independent["certificate_id"].encode("ascii") + b"\0" +
        audit["audit_id"].encode("ascii") + b"\0" +
        candidate_key.encode("utf-8"))


def _candidate_rows(records):
    rows = []
    for record in records:
        for residual in record["scientific_residuals"]:
            rows.append((_candidate_key(record, residual), record, residual))
    rows.sort(key=lambda value: value[0])
    return rows


def validate_audit(document):
    CANDIDATE._reject_floats(document)
    schema = json.load(open(AUDIT_SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(document)
    body = document["body"]
    if not (
            body["authority"] == AUDIT_AUTHORITY and
            body["implementation"] == _implementation() and
            body["claim_boundaries"] == _BOUNDARIES and
            document["audit_id"] == _audit_id(body)):
        raise AnyonWikiFPConflictDossierRejected(
            "FP audit implementation, boundary, or identity is stale")
    keys = body["cross_checks"]["candidate_assertion_keys"]
    if keys != sorted(keys) or len(keys) != len(set(keys)):
        raise AnyonWikiFPConflictDossierRejected(
            "FP audit candidate assertions are repeated or unordered")
    controls = body["controls"]
    if not (
            controls["source_record_count"] ==
            controls["fully_symbolic_matching_record_count"] +
            controls["symbolic_conflict_record_count"] and
            controls["symbolic_conflict_occurrence_count"] == len(keys) and
            controls["symbolic_conflict_occurrence_count"] ==
            controls["object_symbolic_conflict_count"] +
            controls["total_symbolic_conflict_count"] and
            controls["page_csv_exact_N_match_count"] ==
            controls["source_record_count"] and
            controls["based_ring_proved_count"] ==
            controls["source_record_count"]):
        raise AnyonWikiFPConflictDossierRejected(
            "FP audit finite-denominator accounting does not close")
    return document


def _replay_pair(*, primary_path, independent_path, artifact_root,
                 replay_kwargs):
    primary, primary_raw = _load(
        primary_path, "primary AnyonWiki FP certificate")
    independent, independent_raw = _load(
        independent_path, "independent AnyonWiki FP certificate")
    EVIDENCE.replay(primary, **replay_kwargs)
    EVIDENCE.replay(independent, **replay_kwargs)
    pbody = primary["body"]
    ibody = independent["body"]
    if not (
            pbody["implementation"]["role"] == EVIDENCE.PRIMARY_ROLE and
            ibody["implementation"]["role"] ==
            EVIDENCE.INDEPENDENT_ROLE):
        raise AnyonWikiFPConflictDossierRejected(
            "FP certificates do not occupy the primary/independent roles")
    for field in ("inputs", "theorem", "comparison_contract", "records",
                  "summary"):
        if pbody[field] != ibody[field]:
            raise AnyonWikiFPConflictDossierRejected(
                "FP certificates disagree on " + field)
    return primary, primary_raw, independent, independent_raw


def _build_audit(primary, primary_raw, primary_path,
                 independent, independent_raw, independent_path,
                 artifact_root):
    summary = primary["body"]["summary"]
    # Exact facts of the current pinned snapshot, not source/capability limits.
    expected = {
        "source_record_count": 353,
        "source_object_count": 2718,
        "page_csv_exact_N_match_count": 353,
        "based_ring_proved_count": 353,
        "fully_symbolic_matching_record_count": 349,
        "symbolic_conflict_record_count": 4,
        "exact_symbolic_equality_count": 3061,
        "symbolic_conflict_occurrence_count": 10,
        "object_symbolic_conflict_count": 6,
        "total_symbolic_conflict_count": 4,
        "golden_ratio_definition_count": 5,
        "page_decimal_unique_nearest_count": 3071,
        "csv_decimal_unique_nearest_count": 3071,
        "decimal_conflict_count": 0,
        "mathematical_comparison_unresolved_count": 0,
    }
    if summary != expected:
        raise AnyonWikiFPConflictDossierRejected(
            "pinned FP candidate census changed")
    candidate_keys = [
        key for key, _record, _residual in
        _candidate_rows(primary["body"]["records"])]
    p_paths = {
        row["path"] for row in
        primary["body"]["implementation"]["sources"]}
    i_paths = {
        row["path"] for row in
        independent["body"]["implementation"]["sources"]}
    if not (
            "prototype/anyonwiki_fp_dimensions.py" in p_paths - i_paths and
            "prototype/jl/anyonwiki_fp_dimensions_independent.jl" in
            i_paths - p_paths and
            primary["body"]["implementation"]["implementation_id"] !=
            independent["body"]["implementation"]["implementation_id"]):
        raise AnyonWikiFPConflictDossierRejected(
            "FP scientific implementations are not demonstrably distinct")
    body = {
        "authority": AUDIT_AUTHORITY,
        "implementation": _implementation(),
        "certificates": {
            "primary": _certificate_binding(
                primary, primary_raw, primary_path, artifact_root),
            "independent": _certificate_binding(
                independent, independent_raw, independent_path,
                artifact_root),
        },
        "cross_checks": {
            "frozen_inputs_identical": True,
            "theorem_identical": True,
            "comparison_contract_identical": True,
            "all_record_projections_identical": True,
            "full_record_accounting_both": True,
            "candidate_assertion_keys": candidate_keys,
            "shared_implementation_source_paths": sorted(p_paths & i_paths),
            "primary_only_implementation_source_paths": sorted(
                p_paths - i_paths),
            "independent_only_implementation_source_paths": sorted(
                i_paths - p_paths),
            "core_scientific_implementations_distinct": True,
        },
        "our_side_audits": {
            "source_acquisition": "PASSED_PINNED_SNAPSHOT",
            "parser": "PASSED_TWO_IMPLEMENTATIONS",
            "normalization": "PASSED_EXACT_ROOT_IDENTITIES",
            "entity_resolution": "PASSED_EXHAUSTIVE_SOURCE_RECORD_LOCAL",
            "conventions": "PASSED_CLOSED_FP_FIELD_AND_PRECISION_GRAMMARS",
            "solver": "NOT_APPLICABLE_SOURCE_BLIND_FINITE_DERIVATION",
            "checker": "PASSED_TWO_IMPLEMENTATIONS",
        },
        "controls": dict(summary),
        "candidate_grade": "REFUTED_THEOREM_REPLAYED",
        "review_state": "PENDING",
        "claim_boundaries": dict(_BOUNDARIES),
    }
    return validate_audit({
        "schema": AUDIT_SCHEMA,
        "audit_id": _audit_id(body),
        "body": body,
    })


def _build_dossiers(*, primary, primary_path, independent, independent_path,
                    audit, audit_path, artifact_root):
    validate_audit(audit)
    primary_artifact = _artifact_bytes(primary_path, artifact_root)
    independent_artifact = _artifact_bytes(
        independent_path, artifact_root)
    audit_artifact = _prospective_artifact(
        audit, audit_path, artifact_root)
    passed = {"status": "PASSED", "artifact": audit_artifact}
    exhaustive = {**passed, "scope_exhaustive": True}
    dossiers = {}
    for candidate_key, record, residual in _candidate_rows(
            primary["body"]["records"]):
        if residual["object_label"] is None:
            field_path = "Frobenius-Perron Dimensions.total.Symbolic"
            asserted_meaning = (
                "The pinned D_FP^2 Symbolic cell equals the total "
                "Frobenius--Perron dimension of this same labelled fusion "
                "ring.")
        else:
            field_path = (
                "Frobenius-Perron Dimensions.object[%s].Symbolic" %
                residual["object_label"])
            asserted_meaning = (
                "The pinned object-row Symbolic cell equals the "
                "Frobenius--Perron dimension of that same labelled simple "
                "basis element.")
        source_tokens = json.dumps({
            "assertion_key": residual["assertion_key"],
            "source_token": residual["source_token"],
            "source_exact_identity": residual["source_exact_identity"],
            "derived_exact_identity": residual["derived_exact_identity"],
        }, sort_keys=True, separators=(",", ":"))
        document = {
            "schema": EED.SCHEMA,
            "artifact_layer": "validation_annex",
            "dossier_id": _dossier_id(
                primary, independent, audit, candidate_key),
            "claim": {
                "grade": "REFUTED_THEOREM_REPLAYED",
                "scope": {
                    "source_database": "anyonwiki",
                    "source_version": primary["body"]["inputs"][
                        "source_snapshot"]["identity"],
                    "source_snapshot_sha256": primary["body"]["inputs"][
                        "source_snapshot"]["sha256"],
                    "source_record_id": record["source_record_id"],
                    "claim_paths": [
                        field_path,
                        "Fusion Rules.labelled exact N",
                        "relation:source_symbolic_value_equals_exact_FP_value",
                    ],
                    "scope_kind": "RECORD_RELATION",
                    "database_wide": False,
                },
                "source_assertion": {
                    "raw_source_artifact": primary_artifact,
                    "raw_tokens_under_judgment": source_tokens,
                    "asserted_meaning": asserted_meaning,
                },
                "theorem": primary["body"]["theorem"],
                "exact_contradiction": {
                    "arithmetic": "EXACT",
                    "outcome": "CONTRADICTION_REPLAYED",
                    "implementation_id": primary["body"][
                        "implementation"]["implementation_id"],
                    "checker_version": "sha256:" + primary["body"][
                        "implementation"]["implementation_sha256"],
                    "certificate": primary_artifact,
                },
                "independent_replay": {
                    "arithmetic": "EXACT",
                    "outcome": "CONTRADICTION_REPLAYED",
                    "implementation_id": independent["body"][
                        "implementation"]["implementation_id"],
                    "checker_version": "sha256:" + independent["body"][
                        "implementation"]["implementation_sha256"],
                    "certificate": independent_artifact,
                },
                "our_side_audits": {
                    "source_acquisition": passed,
                    "parser": passed,
                    "normalization": passed,
                    "entity_resolution": exhaustive,
                    "conventions": exhaustive,
                    "solver": {
                        "status": "NOT_APPLICABLE",
                        "reason": (
                            "the contradiction is a finite exact consequence "
                            "of complete labelled N and uses no category "
                            "solver"),
                    },
                    "checker": passed,
                },
                "controls": [
                    {
                        "description": (
                            "all 353 pinned based-ring records are retained: "
                            "349 have complete symbolic agreement and four "
                            "records contain the ten exact candidate "
                            "conflicts"),
                        "artifact": audit_artifact,
                    },
                    {
                        "description": (
                            "all 353 page fusion tables equal their exact CSV "
                            "tensors, all based-ring premises pass, 3061 "
                            "symbolic siblings agree, and all 6142 decimal "
                            "tokens pass strict unique-nearest comparison"),
                        "artifact": audit_artifact,
                    },
                ],
            },
            "review": {"status": "PENDING"},
        }
        EED.validate(document)
        if EED.release_admissible(document):
            raise AnyonWikiFPConflictDossierRejected(
                "pending FP dossier became release-admissible")
        dossiers[candidate_key] = document
    expected = audit["body"]["cross_checks"]["candidate_assertion_keys"]
    if sorted(dossiers) != expected:
        raise AnyonWikiFPConflictDossierRejected(
            "FP dossier target accounting is incomplete")
    return dossiers


def compose(*, primary_path, independent_path, audit_path, artifact_root,
            replay_kwargs):
    primary, primary_raw, independent, independent_raw = _replay_pair(
        primary_path=primary_path, independent_path=independent_path,
        artifact_root=artifact_root, replay_kwargs=replay_kwargs)
    audit = _build_audit(
        primary, primary_raw, primary_path,
        independent, independent_raw, independent_path, artifact_root)
    dossiers = _build_dossiers(
        primary=primary, primary_path=primary_path,
        independent=independent, independent_path=independent_path,
        audit=audit, audit_path=audit_path, artifact_root=artifact_root)
    return audit, dossiers


def _write_atomic(path, document):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".anyonwiki_fp_dossier.", suffix=".json", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(_document_bytes(document))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _filename(candidate_key):
    record, assertion = candidate_key.split("#", 1)
    return record.split(":")[-1] + "." + assertion.replace(":", "-") + (
        ".pending.json")


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--primary", required=True)
    parser.add_argument("--independent", required=True)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--source-universe", required=True)
    parser.add_argument("--source-artifact-root", required=True)
    parser.add_argument("--julia-bin", required=True)
    parser.add_argument("--julia-project", required=True)
    parser.add_argument("--audit-output", required=True)
    parser.add_argument("--dossier-directory", required=True)
    args = parser.parse_args(argv)
    replay_kwargs = {
        "root": args.source_root,
        "source_universe_path": args.source_universe,
        "artifact_root": args.source_artifact_root,
        "julia_bin": args.julia_bin,
        "julia_project": args.julia_project,
    }
    audit, dossiers = compose(
        primary_path=args.primary,
        independent_path=args.independent,
        audit_path=args.audit_output,
        artifact_root=args.artifact_root,
        replay_kwargs=replay_kwargs)
    _write_atomic(args.audit_output, audit)
    for candidate_key, dossier in dossiers.items():
        _write_atomic(
            os.path.join(args.dossier_directory, _filename(candidate_key)),
            dossier)
    print(
        "wrote AnyonWiki FP dossier candidates count=%d review=PENDING "
        "release_admissible=false" % len(dossiers))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
