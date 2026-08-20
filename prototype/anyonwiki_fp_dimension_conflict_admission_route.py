"""Route-specific replay for reviewed AnyonWiki FP assertion dossiers.

The route verifies exact certificate, audit, predecessor, human-review report,
and assertion-scope joins inside the generic fresh-process admission wrapper.
It returns only the wrapper's OPEN candidate result and grants no record,
external-error, admission, release, writer, or product authority.
"""

import hashlib
import json

import anyonwiki_fp_dimension_conflict_dossier as DOSSIER
import anyonwiki_fp_dimension_conflict_evidence as EVIDENCE
import anyonwiki_fp_dimension_conflict_review as REVIEW
import canonical_identity as CI
import external_error_dossier_admission as ADMISSION
import theory_candidate as CANDIDATE


ROUTE_PROFILE = "anyonwiki-fp-reviewed-assertion-replay@candidate-v1"


def route_dependencies():
    """Return every repo file read while validating this candidate route."""
    paths = {
        "prototype/anyonwiki_fp_dimension_conflict_dossier.py",
        "prototype/anyonwiki_fp_dimension_conflict_evidence.py",
        "prototype/anyonwiki_fp_dimension_conflict_review.py",
        "prototype/schemas/anyonwiki_fp_dimension_conflict_audit_v1_candidate.schema.json",
        "prototype/schemas/anyonwiki_fp_dimension_conflict_certificate_v1_candidate.schema.json",
        "sources/manifest.json",
        *EVIDENCE._SHARED_IMPLEMENTATION_PATHS,
        *EVIDENCE._ROLE_IMPLEMENTATION_PATHS[EVIDENCE.PRIMARY_ROLE],
        *EVIDENCE._ROLE_IMPLEMENTATION_PATHS[EVIDENCE.INDEPENDENT_ROLE],
    }
    paths.discard("requirements.txt")  # already a generic shared dependency
    return tuple(
        ("route_dependency/%04d" % ordinal, path)
        for ordinal, path in enumerate(sorted(paths)))


def registry():
    return ADMISSION.AdmissionReplayRegistry((
        (ROUTE_PROFILE, replay_reviewed_fp_assertion,
         validate_reviewed_fp_assertion_replay, route_dependencies()),
    ))


def _json_artifact(reference, artifacts, label):
    if not isinstance(reference, dict) or set(reference) != {"path", "sha256"}:
        raise ValueError(label + " reference shape changed")
    try:
        raw = artifacts[reference["path"]]
    except KeyError as exc:
        raise ValueError(label + " exact bytes are absent") from exc
    if hashlib.sha256(raw).hexdigest() != reference["sha256"]:
        raise ValueError(label + " exact bytes changed")
    return CANDIDATE._load_json_bytes(raw, label, allow_float=False), raw


def _residual_by_key(records):
    rows = {}
    for record in records:
        for residual in record["scientific_residuals"]:
            key = record["source_record_id"] + "#" + residual["assertion_key"]
            if key in rows:
                raise ValueError("FP certificate repeats an assertion key")
            rows[key] = (record, residual)
    if tuple(sorted(rows)) != REVIEW.EXPECTED_ASSERTION_KEYS:
        raise ValueError("FP certificate does not contain the reviewed scope")
    return rows


def _expected_pending_dossier(
        primary, independent, audit, audit_reference, record, residual):
    key = record["source_record_id"] + "#" + residual["assertion_key"]
    primary_implementation = primary["body"]["implementation"]
    independent_implementation = independent["body"]["implementation"]
    primary_artifact = audit["body"]["certificates"]["primary"]
    independent_artifact = audit["body"]["certificates"]["independent"]
    primary_reference = {
        "path": primary_artifact["path"], "sha256": primary_artifact["sha256"]}
    independent_reference = {
        "path": independent_artifact["path"],
        "sha256": independent_artifact["sha256"]}
    if residual["object_label"] is None:
        field_path = "Frobenius-Perron Dimensions.total.Symbolic"
        asserted_meaning = (
            "The pinned D_FP^2 Symbolic cell equals the total "
            "Frobenius--Perron dimension of this same labelled fusion ring.")
    else:
        field_path = (
            "Frobenius-Perron Dimensions.object[%s].Symbolic" %
            residual["object_label"])
        asserted_meaning = (
            "The pinned object-row Symbolic cell equals the "
            "Frobenius--Perron dimension of that same labelled simple "
            "basis element.")
    tokens = json.dumps({
        "assertion_key": residual["assertion_key"],
        "source_token": residual["source_token"],
        "source_exact_identity": residual["source_exact_identity"],
        "derived_exact_identity": residual["derived_exact_identity"],
    }, sort_keys=True, separators=(",", ":"))
    passed = {"status": "PASSED", "artifact": audit_reference}
    exhaustive = {**passed, "scope_exhaustive": True}
    snapshot = primary["body"]["inputs"]["source_snapshot"]
    claim = {
        "grade": "REFUTED_THEOREM_REPLAYED",
        "scope": {
            "source_database": "anyonwiki",
            "source_version": snapshot["identity"],
            "source_snapshot_sha256": snapshot["sha256"],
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
            "raw_source_artifact": primary_reference,
            "raw_tokens_under_judgment": tokens,
            "asserted_meaning": asserted_meaning,
        },
        "theorem": primary["body"]["theorem"],
        "exact_contradiction": {
            "arithmetic": "EXACT",
            "outcome": "CONTRADICTION_REPLAYED",
            "implementation_id": primary_implementation["implementation_id"],
            "checker_version": "sha256:" + primary_implementation[
                "implementation_sha256"],
            "certificate": primary_reference,
        },
        "independent_replay": {
            "arithmetic": "EXACT",
            "outcome": "CONTRADICTION_REPLAYED",
            "implementation_id": independent_implementation[
                "implementation_id"],
            "checker_version": "sha256:" + independent_implementation[
                "implementation_sha256"],
            "certificate": independent_reference,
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
                    "the contradiction is a finite exact consequence of "
                    "complete labelled N and uses no category solver"),
            },
            "checker": passed,
        },
        "controls": [
            {
                "description": (
                    "all 353 pinned based-ring records are retained: 349 have "
                    "complete symbolic agreement and four records contain the "
                    "ten exact candidate conflicts"),
                "artifact": audit_reference,
            },
            {
                "description": (
                    "all 353 page fusion tables equal their exact CSV tensors, "
                    "all based-ring premises pass, 3061 symbolic siblings "
                    "agree, and all 6142 decimal tokens pass strict unique-"
                    "nearest comparison"),
                "artifact": audit_reference,
            },
        ],
    }
    return {
        "schema": "external-error-dossier@v2",
        "artifact_layer": "validation_annex",
        "dossier_id": DOSSIER._dossier_id(primary, independent, audit, key),
        "claim": claim,
        "review": {"status": "PENDING"},
    }


def _check_reviewed_fp_assertion(
        dossier, artifacts, evidence_rows, registry_entry):
    if registry_entry["route_profile"] != ROUTE_PROFILE:
        raise ValueError("FP admission route profile crossed")
    claim = dossier["claim"]
    controls = claim["controls"]
    if len(controls) != 4:
        raise ValueError("reviewed FP dossier control inventory changed")
    predecessor_control, report_control = controls[-2:]
    if not (
            predecessor_control["description"] ==
                REVIEW._PREDECESSOR_DESCRIPTION and
            report_control["description"] == REVIEW._REPORT_DESCRIPTION and
            report_control["artifact"]["path"] == REVIEW.REPORT_PATH):
        raise ValueError("reviewed FP predecessor/report controls changed")

    predecessor, predecessor_raw = _json_artifact(
        predecessor_control["artifact"], artifacts, "pending FP predecessor")
    report_raw = artifacts.get(REVIEW.REPORT_PATH)
    if not isinstance(report_raw, bytes) or hashlib.sha256(
            report_raw).hexdigest() != report_control["artifact"]["sha256"]:
        raise ValueError("accepted FP review report bytes changed")
    event_raw = ADMISSION.build_review_event_artifact(CI.canonical_bytes(dossier))
    REVIEW.validate_successor(
        CI.canonical_bytes(dossier), predecessor_raw,
        predecessor_control["artifact"]["path"], report_raw, event_raw)
    manifest = REVIEW.parse_report(report_raw)

    primary_reference = claim["exact_contradiction"]["certificate"]
    independent_reference = claim["independent_replay"]["certificate"]
    primary, primary_raw = _json_artifact(
        primary_reference, artifacts, "primary FP certificate")
    independent, independent_raw = _json_artifact(
        independent_reference, artifacts, "independent FP certificate")
    EVIDENCE.validate(primary)
    EVIDENCE.validate(independent)
    pbody = primary["body"]
    ibody = independent["body"]
    if not (
            pbody["implementation"]["role"] == EVIDENCE.PRIMARY_ROLE and
            ibody["implementation"]["role"] == EVIDENCE.INDEPENDENT_ROLE and
            pbody["implementation"]["implementation_id"] !=
                ibody["implementation"]["implementation_id"]):
        raise ValueError("FP certificate implementation roles crossed")
    for field in ("inputs", "theorem", "comparison_contract", "records",
                  "summary"):
        if pbody[field] != ibody[field]:
            raise ValueError("FP certificates disagree on " + field)

    audit_reference = controls[0]["artifact"]
    if not all(
            control["artifact"] == audit_reference for control in controls[:2]):
        raise ValueError("FP sibling controls do not bind one exact audit")
    audit, audit_raw = _json_artifact(
        audit_reference, artifacts, "FP conflict audit")
    DOSSIER.validate_audit(audit)
    certificate_bindings = audit["body"]["certificates"]
    for role, certificate, raw, reference in (
            ("primary", primary, primary_raw, primary_reference),
            ("independent", independent, independent_raw,
             independent_reference)):
        binding = certificate_bindings[role]
        implementation = certificate["body"]["implementation"]
        if binding != {
                "path": reference["path"],
                "sha256": hashlib.sha256(raw).hexdigest(),
                "certificate_id": certificate["certificate_id"],
                "implementation_id": implementation["implementation_id"],
                "implementation_sha256": implementation[
                    "implementation_sha256"]}:
            raise ValueError("FP audit certificate binding changed")
    if (
            audit["body"]["cross_checks"]["candidate_assertion_keys"] !=
                manifest["assertion_keys"] or
            audit["body"]["review_state"] != "PENDING"):
        raise ValueError("FP audit and human-review scope disagree")

    residuals = _residual_by_key(pbody["records"])
    key = REVIEW.candidate_key(dossier)
    record, residual = residuals[key]
    tokens = CANDIDATE._load_json_bytes(
        claim["source_assertion"]["raw_tokens_under_judgment"].encode("utf-8"),
        "reviewed FP source tokens", allow_float=False)
    expected_tokens = {
        "assertion_key": residual["assertion_key"],
        "source_token": residual["source_token"],
        "source_exact_identity": residual["source_exact_identity"],
        "derived_exact_identity": residual["derived_exact_identity"],
    }
    source_snapshot = pbody["inputs"]["source_snapshot"]
    source_registry_raw = open(EVIDENCE.SOURCE_REGISTRY_PATH, "rb").read()
    source_registry = CANDIDATE._load_json_bytes(
        source_registry_raw, "source registry", allow_float=False)
    registry_snapshot = source_registry["sources"]["anyonwiki"][
        "public_membership_snapshot"]
    if not (
            tokens == expected_tokens and
            claim["scope"]["source_database"] == "anyonwiki" and
            claim["scope"]["source_record_id"] == record["source_record_id"] and
            claim["scope"]["source_version"] == source_snapshot["identity"] ==
                registry_snapshot["identity"] and
            claim["scope"]["source_snapshot_sha256"] ==
                source_snapshot["sha256"] == registry_snapshot["sha256"] and
            pbody["inputs"]["source_registry"] == {
                "path": "sources/manifest.json",
                "sha256": hashlib.sha256(source_registry_raw).hexdigest()} and
            registry_snapshot["components"]["git_head"] ==
                manifest["source_version"] and
            claim["scope"]["database_wide"] is False and
            claim["theorem"] == pbody["theorem"] and
            claim["exact_contradiction"]["implementation_id"] ==
                pbody["implementation"]["implementation_id"] and
            claim["independent_replay"]["implementation_id"] ==
                ibody["implementation"]["implementation_id"] and
            claim["source_assertion"]["raw_source_artifact"] ==
                primary_reference):
        raise ValueError("reviewed FP dossier does not bind its exact residual")
    if predecessor != _expected_pending_dossier(
            primary, independent, audit, audit_reference, record, residual):
        raise ValueError(
            "reviewed FP predecessor is not the exact certificate-derived dossier")

    expected_roles = {row["role"] for row in evidence_rows}
    if expected_roles != {
            "source_assertion/raw_source_artifact",
            "proof/primary_certificate", "proof/independent_certificate",
            "audit/checker", "audit/conventions", "audit/entity_resolution",
            "audit/normalization", "audit/parser", "audit/source_acquisition",
            "control/00000000", "control/00000001", "control/00000002",
            "control/00000003"}:
        raise ValueError("reviewed FP evidence occurrence inventory changed")
    if predecessor["review"] != {"status": "PENDING"}:
        raise ValueError("reviewed FP predecessor is not PENDING")
    return True


def replay_reviewed_fp_assertion(
        dossier, artifacts, evidence_rows, registry_entry):
    _check_reviewed_fp_assertion(
        dossier, artifacts, evidence_rows, registry_entry)
    return ADMISSION.expected_typed_route_result(dossier, evidence_rows)


def validate_reviewed_fp_assertion_replay(
        dossier, artifacts, evidence_rows, result, registry_entry):
    _check_reviewed_fp_assertion(
        dossier, artifacts, evidence_rows, registry_entry)
    if result != ADMISSION.expected_typed_route_result(
            dossier, evidence_rows):
        raise ValueError("reviewed FP typed replay result changed")
    return True
