#!/usr/bin/env python3
"""Durable fresh local C4/C5 verification of one factorized survivor.

The source adapter deeply reopens the already-completed factorized discovery.
This successor then uses the shared local-verification batch and generic
closed-artifact mechanics for exactly one complete scalar N/F/R presentation.
It neither reruns the proposer nor grants identity, comparison, admission, or
product authority.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import sys

import jsonschema

import canonical_identity as CI
import category_l0_exact_local_verification_archive_core_candidate as CORE
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_batch as BATCH
import theory_factorized_braided_source_reopen as SOURCE


SCHEMA = "theory-factorized-braided-local-verification@v1-candidate"
ID_PREFIX = "theory-factorized-braided-local-verification-sha256-"
IMPLEMENTATION_PREFIX = (
    "theory-factorized-braided-local-verification-implementation-sha256-")
PROFILE = CORE.PROFILE

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "theory_factorized_braided_local_verification_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/theory_factorized_braided_local_verification_archive.py",
    "prototype/schemas/"
    "theory_factorized_braided_local_verification_v1_candidate.schema.json",
    "prototype/theory_factorized_braided_source_reopen.py",
    "prototype/theory_factorized_braided_discovery.py",
    "prototype/causal_discovery_braided_identity.py",
    "prototype/solver_verifier_causal_survivor_identity.py",
    "prototype/category_l0_exact_local_verification_archive_core_candidate.py",
    "prototype/solver_verifier_local_verification_batch.py",
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_contract.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "proposal_verdict_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "categorification_exhaustion_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PHASES = ("SOURCE_REOPEN", "SHARED_C4_C5_BATCH", "PHYSICAL_ARCHIVE")


class FactorizedBraidedLocalVerificationRejected(ValueError):
    """The source, local receipt, archive, or exact join changed."""


class FactorizedBraidedLocalVerificationUnavailable(RuntimeError):
    """The fresh shared verifier did not return normally."""


def _reject(message):
    raise FactorizedBraidedLocalVerificationRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _binding(relative):
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation_reference():
    try:
        bindings = [_binding(relative) for relative in _SOURCE_PATHS]
    except OSError as exc:
        raise FactorizedBraidedLocalVerificationUnavailable(
            "factorized local-verification source is unavailable") from exc
    return {
        "implementation_id": IMPLEMENTATION_PREFIX + _sha256(
            CI.canonical_bytes(bindings)),
        "source_bindings": bindings,
        "complete_transitive_source_closure_claimed": False,
    }


@functools.lru_cache(maxsize=1)
def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise FactorizedBraidedLocalVerificationUnavailable(
            "factorized local-verification schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _parse_json(raw, label):
    try:
        return CORE.parse_json(raw, label)
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise FactorizedBraidedLocalVerificationRejected(str(exc)) from exc


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise FactorizedBraidedLocalVerificationRejected(
            "factorized local-verification root fails its strict schema") \
            from exc
    body = document["body"]
    if (
            document["verification_id"] != ID_PREFIX + _sha256(
                CI.canonical_bytes(body)) or
            [row["artifact_id"] for row in body["artifact_index"]] != sorted(
                row["artifact_id"] for row in body["artifact_index"]) or
            len({row["artifact_id"] for row in body["artifact_index"]}) !=
                len(body["artifact_index"]) or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        _reject("factorized local-verification root changed its exact scope")
    return document


def _root_document(body):
    exact = _copy_exact(body)
    return _validate_root({
        "schema": SCHEMA,
        "verification_id": ID_PREFIX + _sha256(CI.canonical_bytes(exact)),
        "body": exact,
    })


def _root_reference(document):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["verification_id"], SCHEMA, raw)


def _root_loader(raw):
    return _validate_root(_parse_json(raw, "factorized local-verification root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="verification_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _identity_loader(raw):
    document = _parse_json(raw, "factorized source identity")
    if document.get("schema") != SOURCE.IDENTITY.SCHEMA:
        _reject("factorized source identity schema changed")
    return document


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    targets = tuple(sorted(
        set(CORE.common_artifact_schemas()) | {SOURCE.IDENTITY.SCHEMA}))
    root_profile = CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "factorized-local-verification-root-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "complete-factorized-local-verification-index@v1"),
        dependency_rules=(("verification_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )
    source_profile = CLOSURE.ArtifactProfile(
        artifact_schema=SOURCE.IDENTITY.SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "factorized-source-identity-content-address@candidate-v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=_identity_loader,
        dependency_extractor=_no_dependencies,
    )
    try:
        return CORE.compile_profile_registry((root_profile, source_profile))
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise FactorizedBraidedLocalVerificationRejected(str(exc)) from exc


def _emit_progress(phase, state):
    try:
        if phase not in _PHASES or state not in {"STARTED", "RETURNED"}:
            return
        event = {
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "theory_factorized_braided_local_verification",
            "context": "SINGLE_CANDIDATE_ASSURANCE",
            "phase": phase,
            "unit_kind": "CAMPAIGN_PHASE",
            "unit_id": phase,
            "unit_ordinal": _PHASES.index(phase) + 1,
            "unit_count": len(_PHASES),
            "state": state,
            "message": "best-effort operational progress only",
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _source_state(discovery_directory, source_root, repo):
    try:
        reopened = SOURCE.reopen(
            discovery_directory, source_root, repo=repo)
        identity = reopened["identity"]
        identity_raw = reopened["identity_raw"]
        identity_reference = CONTRACT.artifact_reference(
            identity["result_id"], SOURCE.IDENTITY.SCHEMA, identity_raw)
        coordinates = {
            "campaign_id": identity["campaign_id"],
            "candidate_record_id": identity["candidate_record_id"],
            "source_identity_result_id": identity["result_id"],
        }
        item = {
            "coordinates": coordinates,
            "subject": _copy_exact(reopened["subject"]),
            "raw": reopened["subject_raw"],
        }
    except SOURCE.FactorizedBraidedSourceRejected as exc:
        raise FactorizedBraidedLocalVerificationRejected(
            "factorized source did not deeply reopen") from exc
    except (KeyError, TypeError, ValueError) as exc:
        raise FactorizedBraidedLocalVerificationRejected(
            "factorized source state is incomplete") from exc
    return reopened, identity_reference, item


def _body(identity_reference, rows, references, batch_reference):
    return {
        "implementation": _implementation_reference(),
        "source_braided_identity": identity_reference,
        "verification_profile": PROFILE,
        "shared_batch": batch_reference,
        "rows": rows,
        "artifact_index": sorted(
            references.values(), key=lambda row: row["artifact_id"]),
        "member_count": 1,
        "verifier_process_count": 1,
        "source_identity_deep_reopened": True,
        "one_shared_verifier_process": True,
        "contract_fusion_braided_proved": True,
        "solver_invoked": False,
        "category_identity_minted": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _deep_validate(resolved, discovery_directory, source_root, repo):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("factorized local-verification reopen is not one closure")
    if len(resolved.root_ids) != 1:
        _reject("factorized local-verification root count changed")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    body = root["body"]
    if (
            root["verification_id"] != root_id or
            body["implementation"] != _implementation_reference()):
        _reject("factorized local-verification implementation changed")
    _reopened, identity_reference, item = _source_state(
        discovery_directory, source_root, repo)
    if body["source_braided_identity"] != identity_reference:
        _reject("factorized local-verification source identity changed")
    try:
        receipt_ids = CORE.validate_reopened(
            resolved, root_id, body["artifact_index"], (item,),
            body["rows"], body["shared_batch"], (identity_reference,))
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise FactorizedBraidedLocalVerificationRejected(str(exc)) from exc
    if (
            body["member_count"] != 1 or
            body["verifier_process_count"] != 1 or
            len(receipt_ids) != 1):
        _reject("factorized local-verification denominator changed")
    identity = _reopened["identity"]
    return {
        "verification_id": root_id,
        "manifest_id": resolved.manifest_id,
        "source_identity_result_id": identity["result_id"],
        "candidate_record_id": identity["candidate_record_id"],
        "member_count": 1,
        "receipt_ids": list(receipt_ids),
        "contract_fusion_braided_proved": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def run_real(discovery_directory, source_root, output_directory, *,
             repo=SOURCE.DISCOVERY.REPO, environment=None):
    configured = os.environ.copy() if environment is None else dict(environment)
    if configured != dict(os.environ):
        _reject("factorized local verification requires current environment")
    try:
        output = SOURCE.require_fresh_output(
            output_directory, discovery_directory, configured, repo=repo)
    except SOURCE.FactorizedBraidedSourceRejected as exc:
        raise FactorizedBraidedLocalVerificationRejected(
            "factorized local-verification output isolation failed") from exc
    _emit_progress("SOURCE_REOPEN", "STARTED")
    reopened, identity_reference, item = _source_state(
        discovery_directory, source_root, repo)
    _emit_progress("SOURCE_REOPEN", "RETURNED")
    _emit_progress("SHARED_C4_C5_BATCH", "STARTED")
    try:
        executions = BATCH.execute_primary_batch(
            ((item["subject"], item["raw"]),), PROFILE,
            environment=configured)
    except (BATCH.LocalVerificationBatchRejected,
            BATCH.LocalVerificationBatchUnavailable) as exc:
        raise FactorizedBraidedLocalVerificationUnavailable(
            "factorized shared exact verifier did not close") from exc
    _emit_progress("SHARED_C4_C5_BATCH", "RETURNED")
    try:
        rows, execution_refs, execution_raw, batch_ref = CORE.execution_state(
            (item,), executions)
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise FactorizedBraidedLocalVerificationRejected(str(exc)) from exc
    references = {identity_reference["artifact_id"]: identity_reference}
    resolver = {identity_reference["artifact_id"]: reopened["identity_raw"]}
    for artifact_id, reference in execution_refs.items():
        prior = references.get(artifact_id)
        if prior is not None and prior != reference:
            _reject("factorized local-verification artifact collided")
        references[artifact_id] = reference
        resolver[artifact_id] = execution_raw[artifact_id]
    body = _body(identity_reference, rows, references, batch_ref)
    root = _root_document(body)
    root_raw = CI.canonical_bytes(root)
    root_reference = _root_reference(root)
    assignments = [
        (references[artifact_id], resolver[artifact_id])
        for artifact_id in sorted(references)]
    assignments.append((root_reference, root_raw))
    registry = _profile_registry()
    try:
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [root_reference], assignments, registry)
        _emit_progress("PHYSICAL_ARCHIVE", "STARTED")
        archive = ARCHIVE.open_archive_session(registry)
        archived = archive.archive(resolved, str(output))
        physically_reopened = archive.load(str(output), archived["manifest_id"])
        result = _deep_validate(
            physically_reopened, discovery_directory, source_root, repo)
        _emit_progress("PHYSICAL_ARCHIVE", "RETURNED")
        return result
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedLocalVerificationRejected(
            "factorized local-verification archive did not close") from exc


def reopen(discovery_directory, source_root, assurance_directory,
           assurance_manifest_id, *, repo=SOURCE.DISCOVERY.REPO):
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(
            str(Path(assurance_directory).absolute()), assurance_manifest_id)
        return _deep_validate(
            resolved, discovery_directory, source_root, repo)
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            CORE.ExactLocalVerificationArchiveCoreRejected,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedLocalVerificationRejected(
            "factorized local-verification archive did not reopen") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--discovery-output")
    parser.add_argument("--source-root")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest")
    parser.add_argument("--repo", default=SOURCE.DISCOVERY.REPO)
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "factorized braided local verification: UNRUN "
            "(explicit --run-real required)")
        return 0
    if not all((arguments.discovery_output, arguments.source_root,
                arguments.output_dir)):
        parser.error(
            "--run-real requires --discovery-output, --source-root, and "
            "--output-dir")
    if arguments.reopen_manifest:
        result = reopen(
            arguments.discovery_output, arguments.source_root,
            arguments.output_dir, arguments.reopen_manifest,
            repo=arguments.repo)
    else:
        result = run_real(
            arguments.discovery_output, arguments.source_root,
            arguments.output_dir, repo=arguments.repo,
            environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
