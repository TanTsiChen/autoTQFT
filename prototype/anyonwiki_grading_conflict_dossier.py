"""Compose strictly PENDING AnyonWiki universal-grading error candidates.

The composer freshly replays both complete 353-record certificates before it
builds an audit or a generic ``external-error-dossier@v2`` document.  It has no
operation that confirms human review, assigns a record disposition, rewrites a
source, or releases an external-error claim.
"""

import argparse
import hashlib
import json
import os
import tempfile

import jsonschema

import anyonwiki_grading_conflict as PRIMARY
import anyonwiki_grading_conflict_independent as INDEPENDENT
import external_error_dossier as EED
import theory_candidate as CANDIDATE


AUDIT_SCHEMA = "anyonwiki-grading-conflict-audit@candidate-v1"
AUDIT_AUTHORITY = (
    "mechanically_replayed_external_error_candidates_pending_human_review_"
    "no_release_authority")
IMPLEMENTATION_ID = "anyonwiki-grading-dossier-composer@candidate-v1"
_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
AUDIT_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "anyonwiki_grading_conflict_audit_v1_candidate.schema.json")
_IMPLEMENTATION_PATHS = (
    "prototype/anyonwiki_grading_conflict_dossier.py",
    "prototype/external_error_dossier.py",
    "prototype/schemas/anyonwiki_grading_conflict_audit_v1_candidate.schema.json",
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
    "product_input_authorized": False,
    "writer_authority": False,
}


class AnyonWikiGradingDossierRejected(ValueError):
    """Raised when pending dossier evidence is incomplete or inconsistent."""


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
        raise AnyonWikiGradingDossierRejected(
            "dossier artifact escapes its staging root")
    value = os.path.relpath(path, root).replace(os.sep, "/")
    if value in ("", ".", "..") or value.startswith("../"):
        raise AnyonWikiGradingDossierRejected(
            "dossier artifact has no portable relative path")
    return value


def _implementation():
    sources = []
    for relative in sorted(_IMPLEMENTATION_PATHS):
        raw = open(os.path.join(REPO, relative), "rb").read()
        sources.append({"path": relative, "sha256": _sha(raw)})
    return {
        "implementation_id": IMPLEMENTATION_ID,
        "implementation_sha256": _sha(
            b"autoTQFT\0anyonwiki-grading-dossier-composer@candidate-v1\0" +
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


def _audit_id(body):
    return "anyonwiki-grading-conflict-audit-sha256:" + _sha(
        b"autoTQFT\0anyonwiki-grading-conflict-audit@candidate-v1\0" +
        _canonical(body))


def validate_audit(document):
    CANDIDATE._reject_floats(document)
    schema = json.load(open(AUDIT_SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(document)
    body = document["body"]
    if (
            body["authority"] != AUDIT_AUTHORITY or
            body["implementation"] != _implementation() or
            body["claim_boundaries"] != _BOUNDARIES or
            document["audit_id"] != _audit_id(body)):
        raise AnyonWikiGradingDossierRejected(
            "grading audit implementation, boundary, or identity is stale")
    conflict_ids = body["cross_checks"]["conflict_record_ids"]
    if conflict_ids != sorted(conflict_ids):
        raise AnyonWikiGradingDossierRejected(
            "grading audit conflict records are not ordered")
    controls = body["controls"]
    if controls["source_record_count"] != (
            controls["grading_compatible_sibling_count"] +
            controls["grading_conflict_count"]):
        raise AnyonWikiGradingDossierRejected(
            "grading audit record accounting does not close")
    if controls["grading_conflict_count"] != len(conflict_ids):
        raise AnyonWikiGradingDossierRejected(
            "grading audit conflict census does not close")
    if not all(
            controls[field] == controls["source_record_count"]
            for field in (
                "group_axiom_pass_count",
                "source_group_name_match_count",
                "page_csv_exact_N_match_count")):
        raise AnyonWikiGradingDossierRejected(
            "grading audit full-denominator controls do not close")
    if controls["abstractly_isomorphic_conflict_count"] != controls[
            "grading_conflict_count"]:
        raise AnyonWikiGradingDossierRejected(
            "grading audit conflict isomorphism census does not close")
    return document


def build_audit(*, primary_path, independent_path, artifact_root,
                replay_kwargs):
    primary, primary_raw = _load(
        primary_path, "primary AnyonWiki grading certificate")
    independent, independent_raw = _load(
        independent_path, "independent AnyonWiki grading certificate")
    PRIMARY.replay(primary, **replay_kwargs)
    INDEPENDENT.replay(independent, **replay_kwargs)
    pbody = primary["body"]
    ibody = independent["body"]
    if pbody["inputs"] != ibody["inputs"]:
        raise AnyonWikiGradingDossierRejected(
            "grading certificates bind different frozen inputs")
    if pbody["theorem"] != ibody["theorem"]:
        raise AnyonWikiGradingDossierRejected(
            "grading certificates state different theorems")
    if pbody["records"] != ibody["records"]:
        raise AnyonWikiGradingDossierRejected(
            "grading certificate record projections disagree")
    if pbody["summary"] != ibody["summary"]:
        raise AnyonWikiGradingDossierRejected(
            "grading certificate summaries disagree")
    summary = pbody["summary"]
    # These are exact current-snapshot regression facts, not future source or
    # capability bounds.  A changed snapshot requires a successor contract.
    if summary != {
            "source_record_count": 353,
            "source_group_axioms_hold_count": 353,
            "source_group_name_match_count": 353,
            "page_csv_exact_N_match_count": 353,
            "grading_compatible_count": 350,
            "grading_table_conflict_count": 3,
            "abstractly_isomorphic_conflict_count": 3,
            "degree_map_compatible_conflict_count": 0,
            "unresolved_count": 0,
    }:
        raise AnyonWikiGradingDossierRejected(
            "pinned grading candidate census changed")
    conflicts = sorted(
        row["source_record_id"] for row in pbody["records"]
        if row["state"] == "GRADING_TABLE_CONFLICT")
    p_paths = {
        row["path"] for row in pbody["implementation"]["sources"]}
    i_paths = {
        row["path"] for row in ibody["implementation"]["sources"]}
    if not (
            "prototype/anyonwiki_based_ring_scientific_inventory.py" in
            p_paths - i_paths and
            "prototype/anyonwiki_grading_conflict_independent.py" in
            i_paths - p_paths and
            pbody["implementation"]["implementation_id"] !=
            ibody["implementation"]["implementation_id"]):
        raise AnyonWikiGradingDossierRejected(
            "grading certificate core implementations are not distinct")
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
            "all_record_projections_identical": True,
            "full_record_accounting_both": True,
            "conflict_record_ids": conflicts,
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
            "normalization": "PASSED_EXACT_LABELLED_COORDINATES",
            "entity_resolution": "PASSED_EXHAUSTIVE_SOURCE_RECORD_LOCAL",
            "conventions": "PASSED_EXHAUSTIVE_GROUP_RELABELINGS",
            "solver": "NOT_APPLICABLE_SOURCE_BLIND_FINITE_DERIVATION",
            "checker": "PASSED_TWO_IMPLEMENTATIONS",
        },
        "controls": {
            "source_record_count": summary["source_record_count"],
            "grading_compatible_sibling_count": summary[
                "grading_compatible_count"],
            "grading_conflict_count": summary[
                "grading_table_conflict_count"],
            "group_axiom_pass_count": summary[
                "source_group_axioms_hold_count"],
            "source_group_name_match_count": summary[
                "source_group_name_match_count"],
            "page_csv_exact_N_match_count": summary[
                "page_csv_exact_N_match_count"],
            "abstractly_isomorphic_conflict_count": summary[
                "abstractly_isomorphic_conflict_count"],
            "degree_map_compatible_conflict_count": summary[
                "degree_map_compatible_conflict_count"],
            "unresolved_count": summary["unresolved_count"],
            "all_sibling_records_retained": True,
        },
        "candidate_grade": "REFUTED_THEOREM_REPLAYED",
        "review_state": "PENDING",
        "claim_boundaries": dict(_BOUNDARIES),
    }
    return validate_audit({
        "schema": AUDIT_SCHEMA,
        "audit_id": _audit_id(body),
        "body": body,
    })


def _dossier_id(primary, independent, audit, record_id):
    basis = {
        "primary": primary["certificate_id"],
        "independent": independent["certificate_id"],
        "audit": audit["audit_id"],
        "source_record_id": record_id,
        "review": "PENDING",
    }
    return "external-error-candidate-sha256:" + _sha(
        b"autoTQFT\0anyonwiki-grading-external-error-candidate@v1\0" +
        _canonical(basis))


def build_dossiers(*, primary_path, independent_path, audit, audit_path,
                   artifact_root, replay_kwargs):
    expected_audit = build_audit(
        primary_path=primary_path,
        independent_path=independent_path,
        artifact_root=artifact_root,
        replay_kwargs=replay_kwargs)
    if audit != expected_audit:
        raise AnyonWikiGradingDossierRejected(
            "grading audit differs from fresh two-path replay")
    primary, _primary_raw = _load(
        primary_path, "primary AnyonWiki grading certificate")
    independent, _independent_raw = _load(
        independent_path, "independent AnyonWiki grading certificate")
    primary_artifact = _artifact_bytes(primary_path, artifact_root)
    independent_artifact = _artifact_bytes(
        independent_path, artifact_root)
    audit_artifact = _prospective_artifact(
        audit, audit_path, artifact_root)
    rows = {
        row["source_record_id"]: row
        for row in primary["body"]["records"]
        if row["state"] == "GRADING_TABLE_CONFLICT"}
    passed = {"status": "PASSED", "artifact": audit_artifact}
    exhaustive = {**passed, "scope_exhaustive": True}
    dossiers = {}
    for record_id in sorted(rows):
        row = rows[record_id]
        source_tokens = json.dumps({
            "group_name": row["source_group_name_token"],
            "degree_by_basis_label": row[
                "source_degree_by_basis_label"],
            "multiplication_table": row["source_multiplication_table"],
        }, sort_keys=True, separators=(",", ":"))
        document = {
            "schema": EED.SCHEMA,
            "artifact_layer": "validation_annex",
            "dossier_id": _dossier_id(
                primary, independent, audit, record_id),
            "claim": {
                "grade": "REFUTED_THEOREM_REPLAYED",
                "scope": {
                    "source_database": "anyonwiki",
                    "source_version": primary["body"]["inputs"][
                        "source_snapshot"]["identity"],
                    "source_snapshot_sha256": primary["body"]["inputs"][
                        "source_snapshot"]["sha256"],
                    "source_record_id": record_id,
                    "claim_paths": [
                        "Universal grading.degree_by_basis_label",
                        "Universal grading.multiplication_table",
                        "relation:N_ab^c_nonzero_implies_degree_homogeneity",
                    ],
                    "scope_kind": "RECORD_RELATION",
                    "database_wide": False,
                },
                "source_assertion": {
                    "raw_source_artifact": primary_artifact,
                    "raw_tokens_under_judgment": source_tokens,
                    "asserted_meaning": (
                        "The pinned record page assigns the displayed degree "
                        "to every basis element and states that the displayed "
                        "multiplication table is the group law on those same "
                        "degree labels."),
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
                            "of complete N and uses no category solver"),
                    },
                    "checker": passed,
                },
                "controls": [
                    {
                        "description": (
                            "all 353 pinned based-ring records are retained: "
                            "350 pass the identical grading relation and 3 "
                            "are exact candidate conflicts"),
                        "artifact": audit_artifact,
                    },
                    {
                        "description": (
                            "all displayed group-name tokens match exact named "
                            "Cayley tables; the displayed and derived groups "
                            "are abstractly isomorphic, while exhaustive "
                            "isomorphism search finds none compatible with "
                            "the displayed degree map for any candidate "
                            "conflict"),
                        "artifact": audit_artifact,
                    },
                ],
            },
            "review": {"status": "PENDING"},
        }
        EED.validate(document)
        if EED.release_admissible(document):
            raise AnyonWikiGradingDossierRejected(
                "pending grading dossier became release-admissible")
        dossiers[record_id] = document
    if sorted(dossiers) != audit["body"]["cross_checks"][
            "conflict_record_ids"]:
        raise AnyonWikiGradingDossierRejected(
            "grading dossier target accounting is incomplete")
    return dossiers


def _write_atomic(path, document):
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(
        prefix=".anyonwiki_grading_dossier.", suffix=".json", dir=directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(_document_bytes(document))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--primary", required=True)
    parser.add_argument("--independent", required=True)
    parser.add_argument("--artifact-root", required=True)
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--source-universe", required=True)
    parser.add_argument("--source-artifact-root", required=True)
    parser.add_argument("--audit-output", required=True)
    parser.add_argument("--dossier-directory", required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    replay_kwargs = {
        "root": args.source_root,
        "source_universe_path": args.source_universe,
        "artifact_root": args.source_artifact_root,
    }
    audit = build_audit(
        primary_path=args.primary,
        independent_path=args.independent,
        artifact_root=args.artifact_root,
        replay_kwargs=replay_kwargs)
    dossiers = build_dossiers(
        primary_path=args.primary,
        independent_path=args.independent,
        audit=audit,
        audit_path=args.audit_output,
        artifact_root=args.artifact_root,
        replay_kwargs=replay_kwargs)
    paths = {
        record_id: os.path.join(
            args.dossier_directory,
            record_id.split(":")[-1] + ".pending.json")
        for record_id in dossiers}
    if args.check:
        try:
            current_audit, audit_raw = _load(
                args.audit_output, "AnyonWiki grading audit")
            validate_audit(current_audit)
            if current_audit != audit or audit_raw != _document_bytes(audit):
                raise AnyonWikiGradingDossierRejected(
                    "stored grading audit is stale")
            for record_id, path in paths.items():
                current, raw = _load(path, "AnyonWiki grading dossier")
                EED.validate(current)
                if current != dossiers[record_id] or raw != _document_bytes(
                        dossiers[record_id]):
                    raise AnyonWikiGradingDossierRejected(
                        "stored grading dossier is stale")
        except (OSError, ValueError, EED.DossierContractError,
                jsonschema.ValidationError):
            print("AnyonWiki grading dossier candidates are absent or invalid")
            return 1
        print(
            "AnyonWiki grading dossier candidates match fresh replay; "
            "count=%d review=PENDING" % len(dossiers))
        return 0
    _write_atomic(args.audit_output, audit)
    for record_id, path in paths.items():
        _write_atomic(path, dossiers[record_id])
    print(
        "wrote AnyonWiki grading dossier candidates count=%d "
        "review=PENDING release_admissible=false" % len(dossiers))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
