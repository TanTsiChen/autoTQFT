#!/usr/bin/env python3
"""Two-path C6 receipt archive for one factorized braided survivor.

The source discovery already owns the ordinary F and dependent R receipts.
This successor deep-reopens their exact attempt bytes, runs the shared
independent F/R C6 kernel once, and publishes genuine primary, independent,
and composite receipts for both levels.  It performs no solver, C7, quotient,
identity remint, comparison, novelty, admission, release, or product action.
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
import solver_verifier_contract as CONTRACT
import theory_factorized_braided_source_reopen as SOURCE


SCHEMA = "theory-factorized-braided-two-path-c6@v1-candidate"
ID_PREFIX = "theory-factorized-braided-two-path-c6-sha256-"
IMPLEMENTATION_PREFIX = (
    "theory-factorized-braided-two-path-c6-implementation-sha256-")

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "theory_factorized_braided_two_path_c6_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/theory_factorized_braided_two_path_c6_archive.py",
    "prototype/schemas/"
    "theory_factorized_braided_two_path_c6_v1_candidate.schema.json",
    "prototype/category_l0_exact_independent_c6_archive_core_candidate.py",
    "prototype/theory_factorized_braided_source_reopen.py",
    "prototype/solver_verifier_causal_family_independent_c6.py",
    "prototype/solver_verifier_contract.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/exact_runtime_attestation_v2.py",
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
_PROGRESS_PHASES = ("SOURCE_REOPEN", "TWO_PATH_C6", "PHYSICAL_ARCHIVE")


class FactorizedBraidedTwoPathC6Rejected(ValueError):
    """The source pair, C6 replay, or durable receipt join changed."""


class FactorizedBraidedTwoPathC6Unavailable(RuntimeError):
    """The fresh independent C6 process did not return normally."""


def _reject(message):
    raise FactorizedBraidedTwoPathC6Rejected(message)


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
        raise FactorizedBraidedTwoPathC6Unavailable(
            "factorized two-path C6 source is unavailable") from exc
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
        raise FactorizedBraidedTwoPathC6Unavailable(
            "factorized two-path C6 schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _parse_json(raw, label):
    try:
        return CORE.parse_json(raw, label)
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise FactorizedBraidedTwoPathC6Rejected(str(exc)) from exc


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise FactorizedBraidedTwoPathC6Rejected(
            "factorized two-path C6 root fails its strict schema") from exc
    body = document["body"]
    ids = [row["artifact_id"] for row in body["artifact_index"]]
    if (
            document["assurance_id"] != ID_PREFIX + _sha256(
                CI.canonical_bytes(body)) or
            ids != sorted(ids) or len(ids) != len(set(ids)) or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        _reject("factorized two-path C6 root changed its exact scope")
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
    return _validate_root(_parse_json(raw, "factorized two-path C6 root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="assurance_artifact", occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _source_loader(raw):
    document = _parse_json(raw, "factorized two-path C6 source identity")
    if (
            not isinstance(document, dict) or
            document.get("schema") != SOURCE.IDENTITY.SCHEMA or
            not isinstance(document.get("result_id"), str)):
        _reject("factorized two-path C6 source identity changed")
    return document


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    targets = tuple(sorted(
        set(CORE.common_artifact_schemas()) | {SOURCE.IDENTITY.SCHEMA}))
    root_profile = CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA, media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "factorized-two-path-c6-root-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "complete-factorized-two-path-c6-index@v1"),
        dependency_rules=(("assurance_artifact", targets),),
        validator=_root_loader, dependency_extractor=_root_occurrences)
    source_profile = CLOSURE.ArtifactProfile(
        artifact_schema=SOURCE.IDENTITY.SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "factorized-source-identity-content-address@candidate-v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(), validator=_source_loader,
        dependency_extractor=_no_dependencies)
    try:
        return CORE.compile_profile_registry((root_profile, source_profile))
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise FactorizedBraidedTwoPathC6Rejected(str(exc)) from exc


def _emit_progress(phase, state):
    try:
        if phase not in _PROGRESS_PHASES or state not in {"STARTED", "RETURNED"}:
            return
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "theory_factorized_braided_two_path_c6",
            "context": "SINGLE_CANDIDATE_ASSURANCE",
            "phase": phase, "unit_kind": "CAMPAIGN_PHASE",
            "unit_id": phase,
            "unit_ordinal": _PROGRESS_PHASES.index(phase) + 1,
            "unit_count": len(_PROGRESS_PHASES), "state": state,
            "message": "best-effort operational progress only",
            "scientific_authority": False, "execution_authority": False,
            "resume_authority": False, "standalone_authority": False,
        }
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _source_state(discovery_directory, source_root, repo):
    try:
        state = SOURCE.reopen(
            discovery_directory, source_root, repo=repo)
    except SOURCE.FactorizedBraidedSourceRejected as exc:
        raise FactorizedBraidedTwoPathC6Rejected(str(exc)) from exc
    identity_reference = CONTRACT.artifact_reference(
        state["identity"]["result_id"], SOURCE.IDENTITY.SCHEMA,
        state["identity_raw"])
    pair = {
        key: state[key] for key in (
            "fusion_subject", "fusion_subject_raw", "fusion_receipt",
            "fusion_receipt_raw", "fusion_receipt_reference",
            "braided_subject", "braided_subject_raw", "braided_receipt",
            "braided_receipt_raw", "braided_receipt_reference")
    }
    return state, identity_reference, pair


def _body(execution):
    return {
        "implementation": _implementation_reference(),
        "source_discovery": execution["source_reference"],
        "independent_implementation": execution[
            "implementation_reference"],
        "join_implementation": execution["join_implementation_reference"],
        "runtime_contract": execution["runtime_reference"],
        "kernel_input": execution["input_state"]["reference"],
        "kernel_result": execution["kernel_reference"],
        "paths": execution["pair"],
        "artifact_index": sorted(
            [reference for reference, _raw in execution["artifacts"].values()],
            key=lambda row: row["artifact_id"]),
        "member_count": 1,
        "fusion_execution_count": execution["kernel"][
            "fusion_execution_count"],
        "braided_execution_count": execution["kernel"][
            "braided_kernel_execution_count"],
        "source_discovery_deep_reopened": True,
        "one_fresh_independent_process": True,
        "primary_independent_composite_fusion_receipts_bound": True,
        "primary_independent_composite_braided_receipts_bound": True,
        "all_six_receipts_proved": all(
            execution["pair"][level]["outcome"] == "PROVED"
            for level in ("fusion", "braided")),
        "solver_invoked": False,
        "independent_c7_executed": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _deep_validate(resolved, discovery_directory, source_root, repo):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("factorized two-path C6 reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("factorized two-path C6 closure has the wrong root count")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    body = root["body"]
    if (
            root["assurance_id"] != root_id or
            body["implementation"] != _implementation_reference(repo)):
        _reject("factorized two-path C6 implementation changed")
    source, identity_reference, pair = _source_state(
        discovery_directory, source_root, repo)
    if body["source_discovery"] != identity_reference:
        _reject("factorized two-path C6 source identity changed")
    try:
        result = CORE.validate_primary_pair_reopened(
            resolved, root_id, body["artifact_index"],
            source["identity"]["result_id"], SOURCE.IDENTITY.SCHEMA,
            source["identity_raw"], pair, body,
            implementation_repo=repo)
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise FactorizedBraidedTwoPathC6Rejected(str(exc)) from exc
    kernel = result.pop("kernel")
    if (
            body["member_count"] != 1 or
            body["fusion_execution_count"] != 1 or
            body["braided_execution_count"] != 1 or
            kernel["fusion_execution_count"] != 1 or
            kernel["braided_kernel_execution_count"] != 1 or
            not body["all_six_receipts_proved"]):
        _reject("factorized two-path C6 positive accounting changed")
    return {
        "assurance_id": root_id,
        "manifest_id": resolved.manifest_id,
        "source_identity_result_id": source["identity"]["result_id"],
        "survivor_identity_result_id": source["identity"]["body"][
            "survivor_identity_result"]["result_id"],
        "member_count": 1,
        **result,
        "fusion_execution_count": 1,
        "braided_execution_count": 1,
        "all_six_receipts_proved": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def run_real(discovery_directory, source_root, output_directory, *,
             repo=SOURCE.DISCOVERY.REPO, environment=None):
    configured = os.environ.copy() if environment is None else dict(environment)
    if configured != dict(os.environ):
        _reject("factorized two-path C6 requires current environment")
    try:
        output = SOURCE.require_fresh_output(
            output_directory, discovery_directory, configured, repo=repo)
    except SOURCE.FactorizedBraidedSourceRejected as exc:
        raise FactorizedBraidedTwoPathC6Rejected(str(exc)) from exc
    _emit_progress("SOURCE_REOPEN", "STARTED")
    source, _identity_reference, pair = _source_state(
        discovery_directory, source_root, repo)
    _emit_progress("SOURCE_REOPEN", "RETURNED")
    _emit_progress("TWO_PATH_C6", "STARTED")
    try:
        execution = CORE.execute_primary_pair(
            source["identity"]["result_id"], SOURCE.IDENTITY.SCHEMA,
            source["identity_raw"], pair, configured)
    except CORE.ExactIndependentC6ArchiveCoreUnavailable as exc:
        raise FactorizedBraidedTwoPathC6Unavailable(str(exc)) from exc
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise FactorizedBraidedTwoPathC6Rejected(str(exc)) from exc
    _emit_progress("TWO_PATH_C6", "RETURNED")
    if any(execution["pair"][level]["outcome"] != "PROVED"
           for level in ("fusion", "braided")):
        _reject("factorized two-path C6 did not prove both paths")
    root = _root_document(_body(execution))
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
            reopened, discovery_directory, source_root, repo)
        _emit_progress("PHYSICAL_ARCHIVE", "RETURNED")
        return result
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedTwoPathC6Rejected(
            "factorized two-path C6 archive did not close") from exc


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
            CORE.ExactIndependentC6ArchiveCoreRejected,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedTwoPathC6Rejected(
            "factorized two-path C6 durable reopen failed") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--discovery-directory")
    parser.add_argument("--source-root")
    parser.add_argument("--output-directory")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "factorized braided two-path C6: UNRUN "
            "(explicit --run-real required)")
        return 0
    if not all((arguments.discovery_directory, arguments.source_root,
                arguments.output_directory)):
        parser.error("real two-path C6 requires all exact paths")
    print(CI.canonical_json(run_real(
        arguments.discovery_directory, arguments.source_root,
        arguments.output_directory)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
