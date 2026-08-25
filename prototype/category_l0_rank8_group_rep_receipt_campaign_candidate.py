#!/usr/bin/env python3
"""Durable local verification of three rank-eight group presentations.

The source-blind group lane supplies three untrusted complete scalar N/F/R
presentations.  This candidate verifies all three in one existing
``LocalVerificationBatch`` process and archives the exact proposals, subjects,
shared batch, kernels, runtime/source closure, and receipts through the generic
closed-artifact archive.  Physical reopen rederives every proposal and replays
the complete positive receipt joins without rerunning Julia.

This is local verification evidence only.  It does not mint category identity,
change the 45-item realization-search denominator, or grant downstream
comparison, novelty, activation, admission, release, or product authority.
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
import category_l0_rank8_group_rep_proposals_candidate as GROUP
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_batch as BATCH


SCHEMA = "category-l0-rank8-group-rep-local-verification@v1-candidate"
ID_PREFIX = "category-l0-rank8-group-rep-local-verification-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-group-rep-local-verification-implementation-sha256-")
PROFILE = CORE.PROFILE
SUBJECT_SCHEMA = CORE.SUBJECT_SCHEMA

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_group_rep_receipt_campaign_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_group_rep_receipt_campaign_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_receipt_campaign_v1_candidate.schema.json",
    "prototype/category_l0_exact_local_verification_archive_core_candidate.py",
    "prototype/category_l0_rank8_group_rep_proposals_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_proposal_v1_candidate.schema.json",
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
_EXPECTED = {
    "Rep(D20)": (11, 1, "rep-d20"),
    "Rep(D26)": (17, 34, "rep-d26"),
    "Rep(Dic5)": (12, 56, "rep-dic5"),
}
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
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_PROGRESS_PHASES = frozenset({"SHARED_C4_C5_BATCH", "PHYSICAL_ARCHIVE"})


class Rank8GroupRepReceiptCampaignRejected(ValueError):
    """The exact proposal, verification, archive, or receipt join changed."""


class Rank8GroupRepReceiptCampaignUnavailable(RuntimeError):
    """The exact shared Julia verifier did not return a complete batch."""


def _reject(message):
    raise Rank8GroupRepReceiptCampaignRejected(message)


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
        _reject("rank-eight group verification output must be one fresh directory")
    try:
        parent = Path(os.path.realpath(output.parent))
        repo = Path(os.path.realpath(_ROOT))
    except (OSError, ValueError) as exc:
        raise Rank8GroupRepReceiptCampaignRejected(
            "rank-eight group verification path could not be resolved") from exc
    target = parent / output.name
    protected = [repo]
    configured = dict(os.environ if environment is None else environment)
    project = configured.get("JULIA_VERIFY_PROJECT", "").strip()
    if project:
        protected.append(Path(os.path.realpath(project)))
    for depot in configured.get("JULIA_DEPOT_PATH", "").split(os.pathsep):
        if depot.strip():
            protected.append(Path(os.path.realpath(depot.strip())))
    if any(_contains(root, target) or _contains(target, root)
           for root in protected):
        _reject("rank-eight group verification output overlaps protected inputs")
    return target


@functools.lru_cache(maxsize=1)
def _schema_validator():
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _parse_json(raw, label):
    try:
        return CORE.parse_json(raw, label)
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise Rank8GroupRepReceiptCampaignRejected(str(exc)) from exc


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8GroupRepReceiptCampaignRejected(
            "rank-eight group local-verification root fails its strict schema") \
            from exc
    body = document["body"]
    if document["verification_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(body)):
        _reject("rank-eight group local-verification identity is stale")
    ids = [row["artifact_id"] for row in body["artifact_index"]]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        _reject("rank-eight group artifact index is not canonical and unique")
    if any(body[name] is not False for name in _FALSE_AUTHORITIES):
        _reject("rank-eight group local-verification root acquired authority")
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
    return _validate_root(_parse_json(raw, "rank-eight group verification root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="verification_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _proposal_loader(raw):
    document = _parse_json(raw, "rank-eight group source proposal")
    try:
        return GROUP._validate_envelope(document)
    except GROUP.Rank8GroupRepProposalRejected as exc:
        raise Rank8GroupRepReceiptCampaignRejected(
            "rank-eight group source proposal envelope changed") from exc


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    targets = tuple(sorted(
        set(CORE.common_artifact_schemas()) | {GROUP.SCHEMA}))
    root_profile = CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank8-group-local-verification-root-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "complete-rank8-group-verification-artifact-index@v1"),
        dependency_rules=(("verification_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )
    proposal_profile = CLOSURE.ArtifactProfile(
        artifact_schema=GROUP.SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank8-group-source-proposal-content-address@candidate-v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=_proposal_loader,
        dependency_extractor=_no_dependencies,
    )
    try:
        return CORE.compile_profile_registry((root_profile, proposal_profile))
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise Rank8GroupRepReceiptCampaignRejected(str(exc)) from exc


def _source_state():
    proposal_rows = []
    items = []
    references = {}
    resolver = {}
    for family, input_raw in GROUP.routed_inputs():
        proposal = GROUP.build_proposal(input_raw)
        GROUP.validate_proposal(proposal, input_raw=input_raw)
        expected_workload, expected_ring, slug = _EXPECTED[family]
        body = proposal["body"]
        if (
                body["source_fixture"]["category_family"] != family or
                body["input"]["workload_ordinal"] != expected_workload or
                body["input"]["ring_ordinal"] != expected_ring):
            _reject(family + " source proposal route changed")
        proposal_raw = CI.canonical_bytes(proposal)
        proposal_ref = CONTRACT.artifact_reference(
            proposal["proposal_id"], GROUP.SCHEMA, proposal_raw)
        spec_raw = CI.canonical_bytes(body["proposal"]["spec"])
        subject_id = (
            "rank8-group-rep-%s-complete-spec-sha256-%s" %
            (slug, _sha256(spec_raw)))
        subject_ref = CONTRACT.artifact_reference(
            subject_id, SUBJECT_SCHEMA, spec_raw)
        coordinates = {
            "category_family": family,
            "workload_ordinal": expected_workload,
            "ring_ordinal": expected_ring,
            "source_proposal_id": proposal["proposal_id"],
        }
        proposal_rows.append({
            "coordinates": coordinates,
            "proposal": proposal_ref,
        })
        items.append({
            "coordinates": coordinates,
            "subject": subject_ref,
            "raw": spec_raw,
        })
        references[proposal_ref["artifact_id"]] = proposal_ref
        resolver[proposal_ref["artifact_id"]] = proposal_raw
    if [row["coordinates"]["category_family"] for row in proposal_rows] != list(
            GROUP._EXPECTED_ORDER):
        _reject("rank-eight group source proposal order changed")
    return tuple(proposal_rows), tuple(items), references, resolver


def _emit_progress(phase, state):
    try:
        if phase not in _PROGRESS_PHASES or state not in {"STARTED", "RETURNED"}:
            return
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "category_l0_rank8_group_rep_local_verification",
            "context": "RUN",
            "phase": phase,
            "unit_kind": "campaign_phase",
            "unit_id": phase,
            "unit_ordinal": 1 if phase == "SHARED_C4_C5_BATCH" else 2,
            "unit_count": 2,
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


def _deep_validate(resolved):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("rank-eight group reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("rank-eight group verification closure has the wrong root count")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["verification_id"] != root_id:
        _reject("rank-eight group verification root identity changed")
    body = root["body"]
    if body["implementation"] != _implementation_reference():
        _reject("rank-eight group verification source binding changed")

    proposal_rows, items, _references, _resolver = _source_state()
    if body["source_proposals"] != list(proposal_rows):
        _reject("rank-eight group source proposal references changed")
    try:
        receipt_ids = CORE.validate_reopened(
            resolved,
            root_id,
            body["artifact_index"],
            items,
            body["rows"],
            body["shared_batch"],
            tuple(row["proposal"] for row in proposal_rows),
        )
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise Rank8GroupRepReceiptCampaignRejected(str(exc)) from exc
    if (
            body["input_work_item_count"] != 45 or
            body["locally_verified_group_member_count"] != 3 or
            body["remaining_general_realization_work_item_count"] != 42 or
            len(receipt_ids) != 3):
        _reject("rank-eight group verification denominator changed")
    return {
        "verification_id": root_id,
        "manifest_id": resolved.manifest_id,
        "proved_member_count": 3,
        "category_families": list(GROUP._EXPECTED_ORDER),
        "workload_ordinals": [11, 17, 12],
        "ring_ordinals": [1, 34, 56],
        "receipt_ids": list(receipt_ids),
        "all_contract_fusion_braided_outcomes_proved": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def run_real(output_directory, *, environment=None):
    output = Path(output_directory).absolute()
    output = _require_fresh_output(output, environment)
    proposal_rows, items, references, resolver = _source_state()
    _emit_progress("SHARED_C4_C5_BATCH", "STARTED")
    try:
        executions = BATCH.execute_primary_batch(
            tuple((item["subject"], item["raw"]) for item in items),
            PROFILE,
            environment=environment,
        )
    except (BATCH.LocalVerificationBatchRejected,
            BATCH.LocalVerificationBatchUnavailable) as exc:
        raise Rank8GroupRepReceiptCampaignUnavailable(
            "rank-eight group shared exact verifier did not close") from exc
    _emit_progress("SHARED_C4_C5_BATCH", "RETURNED")
    try:
        rows, execution_refs, execution_raw, batch_ref = CORE.execution_state(
            items, executions)
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise Rank8GroupRepReceiptCampaignRejected(str(exc)) from exc
    for artifact_id, reference in execution_refs.items():
        prior = references.get(artifact_id)
        if prior is not None and prior != reference:
            _reject("rank-eight group source/execution artifact collision")
        references[artifact_id] = reference
        resolver[artifact_id] = execution_raw[artifact_id]
    body = {
        "implementation": _implementation_reference(),
        "source_proposals": list(proposal_rows),
        "verification_profile": PROFILE,
        "shared_batch": batch_ref,
        "rows": rows,
        "artifact_index": sorted(
            references.values(), key=lambda row: row["artifact_id"]),
        "input_work_item_count": 45,
        "source_proposal_count": 3,
        "locally_verified_group_member_count": 3,
        "remaining_general_realization_work_item_count": 42,
        "one_shared_verifier_process": True,
        "every_member_contract_fusion_braided_proved": True,
        "solver_invoked": False,
        "category_identities_minted": False,
        "general_search_denominator_changed": False,
        **dict(_FALSE_AUTHORITIES),
    }
    root = _root_document(body)
    root_raw = CI.canonical_bytes(root)
    root_ref = _root_reference(root)
    assignments = [
        (references[artifact_id], resolver[artifact_id])
        for artifact_id in sorted(references)]
    assignments.append((root_ref, root_raw))
    registry = _profile_registry()
    try:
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
            OSError, ValueError) as exc:
        raise Rank8GroupRepReceiptCampaignRejected(
            "rank-eight group verification archive did not close") from exc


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
            OSError, ValueError) as exc:
        raise Rank8GroupRepReceiptCampaignRejected(
            "rank-eight group verification archive did not reopen") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest-id")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print("rank8 group local verification: UNRUN (explicit --run-real required)")
        return 0
    if not arguments.output_dir:
        parser.error("--run-real requires --output-dir")
    if arguments.reopen_manifest_id:
        result = reopen(arguments.output_dir, arguments.reopen_manifest_id)
    else:
        result = run_real(arguments.output_dir, environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
