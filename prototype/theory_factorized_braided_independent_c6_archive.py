#!/usr/bin/env python3
"""Independent C6 assurance for one factorized braided survivor.

This claim-specific successor deep-reopens the durable local C4/C5 archive,
passes its sole complete scalar N/F/R presentation to the shared independent
C6 core, and archives the resulting parent-bound receipt and full execution
closure.  It does not rerun the proposer and grants no category identity,
comparison, novelty, admission, release, or product authority.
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
import category_l0_exact_independent_c6_archive_core_candidate as CORE
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_family_independent_c6 as C6
import solver_verifier_contract as CONTRACT
import theory_factorized_braided_local_verification_archive as PRIMARY
import theory_factorized_braided_source_reopen as SOURCE


SCHEMA = "theory-factorized-braided-independent-c6@v1-candidate"
ID_PREFIX = "theory-factorized-braided-independent-c6-sha256-"
IMPLEMENTATION_PREFIX = (
    "theory-factorized-braided-independent-c6-implementation-sha256-")
CONTRACT_PROPOSITION = (
    "factorized-braided-local-verification-archive-binding@v1")

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "theory_factorized_braided_independent_c6_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/theory_factorized_braided_independent_c6_archive.py",
    "prototype/schemas/"
    "theory_factorized_braided_independent_c6_v1_candidate.schema.json",
    "prototype/category_l0_exact_independent_c6_archive_core_candidate.py",
    "prototype/theory_factorized_braided_local_verification_archive.py",
    "prototype/schemas/"
    "theory_factorized_braided_local_verification_v1_candidate.schema.json",
    "prototype/theory_factorized_braided_source_reopen.py",
    "prototype/solver_verifier_causal_family_independent_c6.py",
    "prototype/solver_verifier_contract.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/exact_runtime_attestation_v2.py",
    "prototype/solver_verifier_local_verification_batch.py",
    "prototype/db_schema.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "proposal_verdict_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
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
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_PROGRESS_PHASES = (
    "SOURCE_REOPEN", "INDEPENDENT_C6", "PHYSICAL_ARCHIVE")


class FactorizedBraidedIndependentC6Rejected(ValueError):
    """The local receipt, independent kernel, or archive join changed."""


class FactorizedBraidedIndependentC6Unavailable(RuntimeError):
    """The fresh independent Julia C6 process did not return normally."""


def _reject(message):
    raise FactorizedBraidedIndependentC6Rejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _binding(relative, repo=None):
    source_root = _ROOT if repo is None else Path(repo)
    raw = (source_root / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation_reference(repo=None):
    try:
        bindings = [_binding(relative, repo) for relative in _SOURCE_PATHS]
    except OSError as exc:
        raise FactorizedBraidedIndependentC6Unavailable(
            "factorized independent-C6 source is unavailable") from exc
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
        raise FactorizedBraidedIndependentC6Unavailable(
            "factorized independent-C6 schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _parse_json(raw, label):
    try:
        return CORE.parse_json(raw, label)
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise FactorizedBraidedIndependentC6Rejected(str(exc)) from exc


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise FactorizedBraidedIndependentC6Rejected(
            "factorized independent-C6 root fails its strict schema") from exc
    body = document["body"]
    ids = [row["artifact_id"] for row in body["artifact_index"]]
    if (
            document["assurance_id"] != ID_PREFIX + _sha256(
                CI.canonical_bytes(body)) or
            ids != sorted(ids) or len(ids) != len(set(ids)) or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        _reject("factorized independent-C6 root changed its exact scope")
    return document


def _root_document(body):
    exact = _copy_exact(body)
    return _validate_root({
        "schema": SCHEMA,
        "assurance_id": ID_PREFIX + _sha256(CI.canonical_bytes(exact)),
        "body": exact,
    })


def _root_reference(document):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["assurance_id"], SCHEMA, raw)


def _root_loader(raw):
    return _validate_root(_parse_json(raw, "factorized independent-C6 root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="assurance_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _primary_root_loader(raw):
    return PRIMARY._root_loader(raw)


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    targets = tuple(sorted(
        set(CORE.common_artifact_schemas()) | {PRIMARY.SCHEMA}))
    root_profile = CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "factorized-independent-c6-root-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "complete-factorized-independent-c6-index@v1"),
        dependency_rules=(("assurance_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )
    primary_profile = CLOSURE.ArtifactProfile(
        artifact_schema=PRIMARY.SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "factorized-local-verification-root-content-address@candidate-v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=_primary_root_loader,
        dependency_extractor=_no_dependencies,
    )
    try:
        return CORE.compile_profile_registry((root_profile, primary_profile))
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise FactorizedBraidedIndependentC6Rejected(str(exc)) from exc


def _emit_progress(phase, state):
    try:
        if phase not in _PROGRESS_PHASES or state not in {"STARTED", "RETURNED"}:
            return
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "theory_factorized_braided_independent_c6",
            "context": "SINGLE_CANDIDATE_ASSURANCE",
            "phase": phase,
            "unit_kind": "CAMPAIGN_PHASE",
            "unit_id": phase,
            "unit_ordinal": _PROGRESS_PHASES.index(phase) + 1,
            "unit_count": len(_PROGRESS_PHASES),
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


def _open_primary(discovery_directory, source_root, archive_directory,
                  manifest_id, repo):
    try:
        summary = PRIMARY.reopen(
            discovery_directory, source_root, archive_directory, manifest_id,
            repo=repo)
        archive = PRIMARY.ARCHIVE.open_archive_session(
            PRIMARY._profile_registry())
        resolved = archive.load(
            str(Path(archive_directory).absolute()), manifest_id)
        if PRIMARY._deep_validate(
                resolved, discovery_directory, source_root, repo) != summary:
            _reject("factorized C6 source changed between durable reopens")
        root_id = resolved.root_ids[0]
        root_raw = resolved.artifact_bytes(root_id)
        root = PRIMARY._root_loader(root_raw)
    except (
            PRIMARY.FactorizedBraidedLocalVerificationRejected,
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedIndependentC6Rejected(
            "factorized C6 source archive did not deeply reopen") from exc
    if summary["member_count"] != 1:
        _reject("factorized C6 source denominator changed")
    return summary, resolved, root, root_raw


def _body(source_manifest_id, execution):
    all_proved = all(row["outcome"] == "PROVED" for row in execution["rows"])
    return {
        "implementation": _implementation_reference(),
        "source_verification_manifest_id": source_manifest_id,
        "source_verification": execution["source_reference"],
        "independent_implementation": execution["implementation_reference"],
        "runtime_contract": execution["runtime_reference"],
        "kernel_input": execution["input_reference"],
        "kernel_result": execution["kernel_reference"],
        "rows": execution["rows"],
        "artifact_index": sorted(
            [reference for reference, _raw in execution["artifacts"].values()],
            key=lambda row: row["artifact_id"]),
        "member_count": 1,
        "fusion_execution_count": execution["kernel"]["fusion_execution_count"],
        "braided_execution_count": execution["kernel"][
            "braided_kernel_execution_count"],
        "one_fresh_independent_process": True,
        "source_verification_deep_reopened": True,
        "primary_implementation_excluded_from_independent_kernel": True,
        "every_primary_and_independent_outcome_proved": all_proved,
        "independent_c6_assurance_established": all_proved,
        "solver_invoked": False,
        "independent_c7_executed": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _deep_validate(resolved, discovery_directory, source_root,
                   source_directory, source_manifest_id, repo):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("factorized C6 reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("factorized C6 closure has the wrong root count")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    body = root["body"]
    if (
            root["assurance_id"] != root_id or
            body["implementation"] != _implementation_reference(repo) or
            body["source_verification_manifest_id"] != source_manifest_id):
        _reject("factorized C6 implementation or source manifest changed")
    source_summary, source_resolved, source_document, source_raw = _open_primary(
        discovery_directory, source_root, source_directory,
        source_manifest_id, repo)
    fusion, braided, source_rows = CORE.source_inventory(
        source_resolved, source_document["body"]["rows"])
    try:
        receipt_ids, kernel = CORE.validate_reopened(
            resolved,
            root_id,
            body["artifact_index"],
            source_document["verification_id"],
            PRIMARY.SCHEMA,
            source_raw,
            source_rows,
            body,
            contract_proposition=CONTRACT_PROPOSITION,
            implementation_repo=repo,
        )
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise FactorizedBraidedIndependentC6Rejected(str(exc)) from exc
    if (
            body["member_count"] != 1 or
            body["fusion_execution_count"] != 1 or
            body["braided_execution_count"] != 1 or
            kernel["fusion_execution_count"] != 1 or
            kernel["braided_kernel_execution_count"] != 1 or
            not body["every_primary_and_independent_outcome_proved"] or
            not body["independent_c6_assurance_established"] or
            len(receipt_ids) != 1):
        _reject("factorized C6 positive accounting changed")
    return {
        "assurance_id": root_id,
        "manifest_id": resolved.manifest_id,
        "source_verification_id": source_summary["verification_id"],
        "source_verification_manifest_id": source_manifest_id,
        "source_identity_result_id": source_summary["source_identity_result_id"],
        "candidate_record_id": source_summary["candidate_record_id"],
        "member_count": 1,
        "independent_receipt_ids": list(receipt_ids),
        "fusion_execution_count": 1,
        "braided_execution_count": 1,
        "every_primary_and_independent_outcome_proved": True,
        "independent_c6_assurance_established": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _require_output(output_directory, discovery_directory, source_directory,
                    environment, repo):
    try:
        target = SOURCE.require_fresh_output(
            output_directory, discovery_directory, environment, repo=repo)
        source = Path(os.path.realpath(Path(source_directory).absolute()))
    except (
            SOURCE.FactorizedBraidedSourceRejected,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedIndependentC6Rejected(
            "factorized C6 output isolation failed") from exc
    if SOURCE._contains(source, target) or SOURCE._contains(target, source):
        _reject("factorized C6 output overlaps its primary archive")
    return target


def run_real(discovery_directory, source_root, source_directory,
             source_manifest_id, output_directory, *,
             repo=SOURCE.DISCOVERY.REPO, environment=None):
    configured = os.environ.copy() if environment is None else dict(environment)
    if configured != dict(os.environ):
        _reject("factorized independent C6 requires current environment")
    output = _require_output(
        output_directory, discovery_directory, source_directory,
        configured, repo)
    _emit_progress("SOURCE_REOPEN", "STARTED")
    source_summary, source_resolved, source_document, source_raw = _open_primary(
        discovery_directory, source_root, source_directory,
        source_manifest_id, repo)
    fusion, braided, rows = CORE.source_inventory(
        source_resolved, source_document["body"]["rows"])
    _emit_progress("SOURCE_REOPEN", "RETURNED")
    _emit_progress("INDEPENDENT_C6", "STARTED")
    try:
        execution = CORE.execute(
            source_summary["verification_id"],
            PRIMARY.SCHEMA,
            source_raw,
            fusion,
            braided,
            rows,
            configured,
            contract_proposition=CONTRACT_PROPOSITION,
        )
    except CORE.ExactIndependentC6ArchiveCoreUnavailable as exc:
        raise FactorizedBraidedIndependentC6Unavailable(str(exc)) from exc
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise FactorizedBraidedIndependentC6Rejected(str(exc)) from exc
    _emit_progress("INDEPENDENT_C6", "RETURNED")
    if (
            len(execution["rows"]) != 1 or
            execution["rows"][0]["outcome"] != "PROVED"):
        _reject("factorized independent C6 did not prove its sole member")
    root = _root_document(_body(source_manifest_id, execution))
    root_raw = CI.canonical_bytes(root)
    root_reference = _root_reference(root)
    assignments = list(execution["artifacts"].values())
    assignments.append((root_reference, root_raw))
    registry = _profile_registry()
    try:
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [root_reference], assignments, registry)
        _emit_progress("PHYSICAL_ARCHIVE", "STARTED")
        archive = ARCHIVE.open_archive_session(registry)
        archived = archive.archive(resolved, str(output))
        reopened = archive.load(str(output), archived["manifest_id"])
        result = _deep_validate(
            reopened, discovery_directory, source_root, source_directory,
            source_manifest_id, repo)
        _emit_progress("PHYSICAL_ARCHIVE", "RETURNED")
        return result
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedIndependentC6Rejected(
            "factorized independent-C6 archive did not close") from exc


def reopen(discovery_directory, source_root, source_directory,
           source_manifest_id, assurance_directory, assurance_manifest_id, *,
           repo=SOURCE.DISCOVERY.REPO):
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(
            str(Path(assurance_directory).absolute()), assurance_manifest_id)
        return _deep_validate(
            resolved, discovery_directory, source_root, source_directory,
            source_manifest_id, repo)
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            CORE.ExactIndependentC6ArchiveCoreRejected,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedIndependentC6Rejected(
            "factorized independent-C6 archive did not reopen") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--discovery-output")
    parser.add_argument("--source-root")
    parser.add_argument("--source-archive")
    parser.add_argument("--source-manifest-id")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest-id")
    parser.add_argument("--repo", default=SOURCE.DISCOVERY.REPO)
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "factorized braided independent C6: UNRUN "
            "(explicit --run-real required)")
        return 0
    required = (
        "discovery_output", "source_root", "source_archive",
        "source_manifest_id", "output_dir")
    for field in required:
        if not getattr(arguments, field):
            parser.error("--run-real requires --" + field.replace("_", "-"))
    if arguments.reopen_manifest_id:
        result = reopen(
            arguments.discovery_output, arguments.source_root,
            arguments.source_archive, arguments.source_manifest_id,
            arguments.output_dir, arguments.reopen_manifest_id,
            repo=arguments.repo)
    else:
        result = run_real(
            arguments.discovery_output, arguments.source_root,
            arguments.source_archive, arguments.source_manifest_id,
            arguments.output_dir, repo=arguments.repo,
            environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
