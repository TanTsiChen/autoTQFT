#!/usr/bin/env python3
"""Durably verify the A1 level-7 even realization of ``R4_005``.

The source-blind symmetry constructor and the exact full-subcategory proposal
route first materialize one complete scalar ``N/F/R`` presentation.  The
ordinary shared C4/C5 verifier then checks that presentation, and the existing
closed-artifact archive core retains the complete proposal and verifier byte
closures.  Public reopen replays the finite subring/isomorphism/transport
derivation from retained bytes without invoking Julia, then rechecks every
receipt, kernel, implementation, and physical archive join.

This candidate proves one local presentation only.  It does not mint category
identity, change the released rank-four campaign, dispose of older search
arms, establish novelty or equivalence, or write product/database state.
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
import category_l0_rank4_a1_level7_even_proposal as ROUTE
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import db_schema as DBS
import scalar_fusion_subcategory_proposal as SUBCATEGORY
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_batch as BATCH
import solver_verifier_proposal_adapters as PROPOSAL
import symmetry_a1_s1 as A1


SCHEMA = (
    "category-l0-rank4-a1-level7-even-local-verification@v1-candidate")
ID_PREFIX = (
    "category-l0-rank4-a1-level7-even-local-verification-sha256-")
IMPLEMENTATION_PREFIX = (
    "category-l0-rank4-a1-level7-even-local-verification-implementation-"
    "sha256-")
PROFILE = CORE.PROFILE
SUBJECT_SCHEMA = CORE.SUBJECT_SCHEMA

_PARAMETER_SCHEMA = "symmetry-constructor-parameter@v1-candidate"
_RULESET_SCHEMA = "symmetry-construction-ruleset@v1-candidate"
_TARGET_SCHEMA = "complete-exact-n-presentation@v1"
_PROPOSAL_SCHEMAS = (
    A1.PRIMARY_SCHEMA,
    _TARGET_SCHEMA,
    PROPOSAL.ORIGIN_SCHEMA,
    SUBCATEGORY.SCHEMA,
    CONTRACT.BUNDLE_SCHEMA,
    CONTRACT.REQUEST_SCHEMA,
    _PARAMETER_SCHEMA,
    _RULESET_SCHEMA,
)

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank4_a1_level7_even_local_verification_v1_candidate."
    "schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank4_a1_level7_even_local_verification_candidate.py",
    "prototype/schemas/category_l0_rank4_a1_level7_even_local_verification_v1_candidate.schema.json",
    "prototype/category_l0_exact_local_verification_archive_core_candidate.py",
    "prototype/category_l0_rank4_a1_level7_even_proposal.py",
    "prototype/scalar_fusion_subcategory_proposal.py",
    "prototype/based_ring_exact_structure.py",
    "prototype/based_ring_exact_structure_independent.py",
    "prototype/solver_verifier_complete_based_ring_isomorphism.py",
    "prototype/solver_verifier_complete_based_ring_isomorphism_independent.py",
    "prototype/solver_verifier_proposal_adapters.py",
    "prototype/symmetry_a1_s1.py",
    "prototype/jl/symmetry_a1_s1_generate.jl",
    "prototype/jl/src/A1WZW.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/causal_discovery_bounded_rank4_runner.py",
    "prototype/causal_discovery_bounded_rank4_manifest.py",
    "prototype/campaigns/causal_discovery_bounded_rank4_manifest_v1.json",
    "prototype/schemas/causal_discovery_bounded_rank4_manifest_v1_candidate.schema.json",
    "prototype/category_l0_canon.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/solver_verifier_local_verification_batch.py",
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_contract.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/db_schema.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "proposal_verdict_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "search_coverage_authority": False,
    "general_solver_skip_authority": False,
    "categorification_exhaustion_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "r4_search_disposition_authority": False,
    "background_process_control_authority": False,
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


class Rank4A1Level7EvenLocalVerificationRejected(ValueError):
    """The proposal, exact verification, archive, or public replay changed."""


class Rank4A1Level7EvenLocalVerificationUnavailable(RuntimeError):
    """The configured constructor or ordinary exact verifier is unavailable."""


def _reject(message):
    raise Rank4A1Level7EvenLocalVerificationRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _binding(relative):
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation_reference():
    bindings = [_binding(relative) for relative in _SOURCE_PATHS]
    return {
        "implementation_id": IMPLEMENTATION_PREFIX + _sha256(
            CI.canonical_bytes(bindings)),
        "source_bindings": bindings,
        "complete_transitive_source_closure_claimed": False,
    }


def _contains(parent, child):
    try:
        return os.path.commonpath((str(parent), str(child))) == str(parent)
    except ValueError:
        return False


def _require_fresh_output(output, environment):
    if (
            output.exists() or output.is_symlink() or
            not output.is_absolute() or
            not output.parent.is_dir() or output.parent.is_symlink()):
        _reject("R4_005 verification output must be one fresh directory")
    parent = Path(os.path.realpath(output.parent))
    target = parent / output.name
    protected = [Path(os.path.realpath(_ROOT))]
    configured = dict(os.environ if environment is None else environment)
    project = configured.get("JULIA_VERIFY_PROJECT", "").strip()
    if project:
        protected.append(Path(os.path.realpath(project)))
    for depot in configured.get("JULIA_DEPOT_PATH", "").split(os.pathsep):
        if depot.strip():
            protected.append(Path(os.path.realpath(depot.strip())))
    if any(_contains(root, target) or _contains(target, root)
           for root in protected):
        _reject("R4_005 verification output overlaps protected inputs")
    return target


@functools.lru_cache(maxsize=1)
def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(
            "R4_005 local-verification schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(
            "R4_005 local-verification root fails its strict schema") from exc
    body = document["body"]
    if document["verification_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(body)):
        _reject("R4_005 local-verification identity is stale")
    proposal_ids = [
        row["artifact_id"] for row in body["proposal_artifacts"]]
    artifact_ids = [row["artifact_id"] for row in body["artifact_index"]]
    if (
            proposal_ids != sorted(proposal_ids) or
            len(proposal_ids) != len(set(proposal_ids)) or
            artifact_ids != sorted(artifact_ids) or
            len(artifact_ids) != len(set(artifact_ids)) or
            not set(proposal_ids).issubset(artifact_ids) or
            any(body[name] is not False for name in _FALSE_AUTHORITIES)):
        _reject("R4_005 local-verification root is noncanonical or authoritative")
    return document


def _root_document(body):
    exact = _copy_exact(body)
    return _validate_root({
        "schema": SCHEMA,
        "verification_id": ID_PREFIX + _sha256(CI.canonical_bytes(exact)),
        "body": exact,
    })


def _root_loader(raw):
    return _validate_root(CORE.parse_json(raw, "R4_005 verification root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="verification_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _no_dependencies(_value):
    return ()


def _generic_proposal_loader(raw):
    return CORE.parse_json(raw, "R4_005 retained proposal artifact")


def _primary_loader(raw):
    document = CORE.parse_json(raw, "R4_005 A1 parent primary")
    try:
        return A1.validate_primary_output(
            document, expected_level=ROUTE.LEVEL)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(
            "R4_005 A1 parent primary is invalid") from exc


def _target_loader(raw):
    document = CORE.parse_json(raw, "R4_005 N-only target")
    try:
        DBS.validate_spec_v3(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(
            "R4_005 retained target is not exact spec@v3") from exc
    if (
            document["ring"] != ROUTE.RING_ID or
            document["labels"] != ["1", "2", "3", "4"] or
            document["unit"] != "1" or document["F"] or document["R"] or
            document["multiplicity_free"] is not True):
        _reject("R4_005 retained target changed")
    return document


def _custom_profile(schema):
    loader = (
        _primary_loader if schema == A1.PRIMARY_SCHEMA else
        _target_loader if schema == _TARGET_SCHEMA else
        _generic_proposal_loader)
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank4-a1-level7-even-proposal-artifact-content-address@candidate-v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=loader,
        dependency_extractor=_no_dependencies,
    )


@functools.lru_cache(maxsize=1)
def _profile_registry():
    custom = tuple(_custom_profile(schema) for schema in _PROPOSAL_SCHEMAS)
    targets = tuple(sorted(
        set(CORE.common_artifact_schemas()) |
        {profile.artifact_schema for profile in custom}))
    root_profile = CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank4-a1-level7-even-local-verification-root-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "complete-rank4-a1-level7-even-verification-artifact-index@v1"),
        dependency_rules=(("verification_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )
    try:
        return CORE.compile_profile_registry((root_profile, *custom))
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(str(exc)) from exc


def _coordinates():
    return {
        "source": "A1_LEVEL_7_EVEN_FULL_SUBCATEGORY",
        "level": ROUTE.LEVEL,
        "ring_id": ROUTE.RING_ID,
        "cohort_ordinal": ROUTE.COHORT_ORDINAL,
        "source_subset": ["0", "2", "4", "6"],
        "source_to_target": _copy_exact(ROUTE.EXPECTED_SOURCE_TO_TARGET),
        "coordinate_counts": {"N": 30, "F": 335, "R": 23},
        "solver_route_profile": ROUTE.ROUTE,
    }


def _source_state(result):
    references, resolver = ROUTE.proposal_artifact_state(result)
    rebuilt = ROUTE.replay_artifact_closure(references, resolver)
    if rebuilt["rank4_manifest_id"] != result["rank4_manifest_id"]:
        _reject("R4_005 proposal replay changed the rank-four manifest")
    batch = rebuilt["proposal_batch"]
    if len(batch.proposal_ids) != 1:
        _reject("R4_005 proposal replay changed its member denominator")
    subject, raw = batch.proposal(batch.proposal_ids[0])
    return {
        "rank4_manifest_id": rebuilt["rank4_manifest_id"],
        "proposal_artifacts": references,
        "resolver": resolver,
        "item": {
            "coordinates": _coordinates(),
            "subject": subject,
            "raw": raw,
        },
    }


def _deep_validate(resolved):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("R4_005 reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("R4_005 verification closure has the wrong root count")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["verification_id"] != root_id:
        _reject("R4_005 verification root identity changed")
    body = root["body"]
    if body["implementation"] != _implementation_reference():
        _reject("R4_005 verification implementation binding changed")
    proposal_refs = tuple(body["proposal_artifacts"])
    proposal_raw = {
        reference["artifact_id"]: resolved.artifact_bytes(
            reference["artifact_id"])
        for reference in proposal_refs}
    try:
        rebuilt = ROUTE.replay_artifact_closure(proposal_refs, proposal_raw)
    except ROUTE.Rank4A1Level7EvenProposalRejected as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(str(exc)) from exc
    source = _source_state(rebuilt)
    if (
            source["rank4_manifest_id"] != body["rank4_manifest_id"] or
            source["proposal_artifacts"] != proposal_refs or
            source["item"]["coordinates"] != body["coordinates"]):
        _reject("R4_005 retained proposal source changed on public replay")
    try:
        receipt_ids = CORE.validate_reopened(
            resolved, root_id, body["artifact_index"],
            (source["item"],), body["rows"], body["shared_batch"],
            proposal_refs)
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(str(exc)) from exc
    if (
            body["proposal_artifact_count"] != 13 or
            body["locally_verified_member_count"] != 1 or
            len(receipt_ids) != 1):
        _reject("R4_005 local-verification denominator changed")
    return {
        "verification_id": root_id,
        "manifest_id": resolved.manifest_id,
        "rank4_manifest_id": body["rank4_manifest_id"],
        "ring_id": ROUTE.RING_ID,
        "cohort_ordinal": ROUTE.COHORT_ORDINAL,
        "source": "A1_LEVEL_7_EVEN_FULL_SUBCATEGORY",
        "source_to_target": _copy_exact(ROUTE.EXPECTED_SOURCE_TO_TARGET),
        "coordinate_counts": {"N": 30, "F": 335, "R": 23},
        "receipt_ids": list(receipt_ids),
        "proposal_byte_replay_without_julia_passed": True,
        "contract_fusion_braided_proved": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _emit_progress(phase, state):
    try:
        phases = (
            "PROPOSAL_MATERIALIZATION",
            "C4_C5_BATCH",
            "PHYSICAL_ARCHIVE",
        )
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "category_l0_rank4_a1_level7_even_local_verification",
            "context": "RUN",
            "phase": phase,
            "unit_kind": "campaign_phase",
            "unit_id": phase,
            "unit_ordinal": phases.index(phase) + 1,
            "unit_count": len(phases),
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


def run_real(output_directory, *, environment=None):
    output = _require_fresh_output(
        Path(output_directory).absolute(), environment)
    configured = dict(os.environ if environment is None else environment)
    _emit_progress("PROPOSAL_MATERIALIZATION", "STARTED")
    try:
        proposal = ROUTE.propose(
            environment=configured, source_mode="source_blind_discovery")
        source = _source_state(proposal)
    except ROUTE.Rank4A1Level7EvenProposalUnavailable as exc:
        raise Rank4A1Level7EvenLocalVerificationUnavailable(str(exc)) from exc
    except ROUTE.Rank4A1Level7EvenProposalRejected as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(str(exc)) from exc
    _emit_progress("PROPOSAL_MATERIALIZATION", "RETURNED")
    _emit_progress("C4_C5_BATCH", "STARTED")
    try:
        executions = BATCH.execute_primary_batch(
            ((source["item"]["subject"], source["item"]["raw"]),),
            PROFILE, environment=configured)
    except (BATCH.LocalVerificationBatchRejected,
            BATCH.LocalVerificationBatchUnavailable) as exc:
        raise Rank4A1Level7EvenLocalVerificationUnavailable(
            "R4_005 ordinary exact verifier did not close") from exc
    _emit_progress("C4_C5_BATCH", "RETURNED")
    try:
        rows, execution_refs, execution_raw, batch_ref = CORE.execution_state(
            (source["item"],), executions)
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(str(exc)) from exc
    references = {
        reference["artifact_id"]: reference
        for reference in source["proposal_artifacts"]}
    resolver = dict(source["resolver"])
    for artifact_id, reference in execution_refs.items():
        prior = references.get(artifact_id)
        if prior is not None and prior != reference:
            _reject("R4_005 proposal/verifier artifact reference collided")
        prior_raw = resolver.get(artifact_id)
        if prior_raw is not None and prior_raw != execution_raw[artifact_id]:
            _reject("R4_005 proposal/verifier artifact bytes collided")
        references[artifact_id] = reference
        resolver[artifact_id] = execution_raw[artifact_id]
    body = {
        "implementation": _implementation_reference(),
        "rank4_manifest_id": source["rank4_manifest_id"],
        "coordinates": source["item"]["coordinates"],
        "proposal_artifacts": list(source["proposal_artifacts"]),
        "verification_profile": PROFILE,
        "shared_batch": batch_ref,
        "rows": rows,
        "artifact_index": sorted(
            references.values(), key=lambda row: row["artifact_id"]),
        "proposal_artifact_count": len(source["proposal_artifacts"]),
        "locally_verified_member_count": 1,
        "proposal_byte_replay_without_julia_passed": True,
        "one_shared_verifier_process": True,
        "full_category_contract_fusion_braided_proved": True,
        "solver_invoked": False,
        "category_identity_minted": False,
        "rank4_general_algebra_search_state_changed": False,
        **dict(_FALSE_AUTHORITIES),
    }
    root = _root_document(body)
    root_raw = CI.canonical_bytes(root)
    root_ref = CONTRACT.artifact_reference(
        root["verification_id"], SCHEMA, root_raw)
    assignments = [
        (references[artifact_id], resolver[artifact_id])
        for artifact_id in sorted(references)]
    assignments.append((root_ref, root_raw))
    try:
        registry = _profile_registry()
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [root_ref], assignments, registry)
        _emit_progress("PHYSICAL_ARCHIVE", "STARTED")
        archive = ARCHIVE.open_archive_session(registry)
        archived = archive.archive(resolved, str(output))
        reopened = archive.load(str(output), archived["manifest_id"])
        result = _deep_validate(reopened)
        _emit_progress("PHYSICAL_ARCHIVE", "RETURNED")
        return result
    except (ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(
            "R4_005 local-verification archive did not close") from exc


def reopen(output_directory, manifest_id):
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(
            str(Path(output_directory).absolute()), manifest_id)
        return _deep_validate(resolved)
    except (ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            CORE.ExactLocalVerificationArchiveCoreRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenLocalVerificationRejected(
            "R4_005 local-verification archive did not reopen") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest")
    args = parser.parse_args(argv)
    if not args.run_real:
        print(
            "rank4 A1 level7 even local verification: UNRUN "
            "(explicit --run-real required)")
        return 0
    if not args.output_dir:
        parser.error("--run-real requires --output-dir")
    if args.reopen_manifest:
        result = reopen(args.output_dir, args.reopen_manifest)
    else:
        result = run_real(args.output_dir, environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
