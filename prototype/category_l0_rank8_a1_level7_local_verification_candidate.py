#!/usr/bin/env python3
"""Archive one exact rank-eight verification of the A1 level-7 member.

The input is accepted only after the complete levels 5--13 construction and
dense/path differential roots have both passed their public durable reopen.
The already qualified coordinate transport relabels the exact level-7 scalar
presentation onto rank-eight workload row 31 / ring 14.  A fresh shared local
verifier then checks the transported presentation through the ordinary C4/C5
route and the generic exact local-verification archive core retains the full
receipt, kernel, implementation, source, and physical-reopen closure.

This candidate neither treats the symmetry differential as category validity
nor removes a realization-search row.  Identity, C6, C7, solver-skip,
activation, admission, release, and product authority remain downstream.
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
import category_l0_rank8_a1_level7_coordinate_transport_candidate as TRANSPORT
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import db_schema as DBS
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_batch as BATCH
import symmetry_a1_level5_fusion_path_real_differential as DIFFERENTIAL
import symmetry_a1_levels_5_13_family_same_campaign_resume as FAMILY
import symmetry_a1_levels_5_13_fusion_path_same_campaign_differential as PATH
import symmetry_a1_s1 as A1


SCHEMA = "category-l0-rank8-a1-level7-local-verification@v1-candidate"
ID_PREFIX = "category-l0-rank8-a1-level7-local-verification-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-a1-level7-local-verification-implementation-sha256-")
SCALAR_SOURCE_SCHEMA = (
    "symmetry-a1-level7-differential-scalar-input@v1-candidate")
DIFFERENTIAL_SCHEMA = (
    "symmetry-a1-fusion-path-verifier-differential@v1-candidate")
PROFILE = CORE.PROFILE
SUBJECT_SCHEMA = CORE.SUBJECT_SCHEMA
LEVEL = 7
WORKLOAD_ORDINAL = 31
RING_ORDINAL = 14

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_a1_level7_local_verification_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_a1_level7_local_verification_candidate.py",
    "prototype/schemas/category_l0_rank8_a1_level7_local_verification_v1_candidate.schema.json",
    "prototype/category_l0_exact_local_verification_archive_core_candidate.py",
    "prototype/category_l0_rank8_a1_level7_coordinate_transport_candidate.py",
    "prototype/schemas/category_l0_rank8_a1_level7_coordinate_transport_v1_candidate.schema.json",
    "prototype/category_l0_rank8_a1_level7_route_candidate.py",
    "prototype/schemas/category_l0_rank8_a1_level7_route_v1_candidate.schema.json",
    "prototype/category_l0_rank8_pointed_construction_candidate.py",
    "prototype/category_l0_rank8_realization_workload_candidate.py",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/symmetry_a1_levels_5_13_family_same_campaign_resume.py",
    "prototype/schemas/symmetry_a1_levels_5_13_family_same_campaign_resume_v1_candidate.schema.json",
    "prototype/symmetry_a1_levels_5_13_family_real_integration.py",
    "prototype/symmetry_a1_levels_5_13_fusion_path_same_campaign_differential.py",
    "prototype/schemas/symmetry_a1_levels_5_13_fusion_path_same_campaign_differential_v1_candidate.schema.json",
    "prototype/symmetry_a1_level5_fusion_path_real_differential.py",
    "prototype/schemas/symmetry_a1_fusion_path_verifier_differential_v1_candidate.schema.json",
    "prototype/symmetry_a1_s1.py",
    "prototype/schemas/spec_v3.schema.json",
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
    "path_differential_qualification_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "general_solver_skip_authority": False,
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


class Rank8A1Level7LocalVerificationRejected(ValueError):
    """The upstream root, transport, verification, or archive changed."""


class Rank8A1Level7LocalVerificationUnavailable(RuntimeError):
    """The fresh category verifier did not return a complete batch."""


def _reject(message):
    raise Rank8A1Level7LocalVerificationRejected(message)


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
        _reject("A1 level-7 verification output must be one fresh directory")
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
        _reject("A1 level-7 verification output overlaps protected inputs")
    return target


@functools.lru_cache(maxsize=1)
def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank8A1Level7LocalVerificationRejected(
            "A1 level-7 local-verification schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _line_json(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    payload = raw[:-1] if raw.endswith(b"\n") else raw
    if not payload or b"\n" in payload:
        _reject(label + " has a noncanonical envelope")
    try:
        document = CI.loads_exact_json(payload.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise Rank8A1Level7LocalVerificationRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != payload:
        _reject(label + " is not canonical exact JSON")
    return document


def _primary_loader(raw):
    try:
        return TRANSPORT._parse_primary(raw)
    except TRANSPORT.Rank8A1Level7CoordinateTransportRejected as exc:
        raise Rank8A1Level7LocalVerificationRejected(str(exc)) from exc


def _scalar_loader(raw):
    document = _line_json(raw, "A1 level-7 differential scalar source")
    try:
        DBS.validate_spec_v3(document)
    except (jsonschema.ValidationError, TypeError, ValueError) as exc:
        raise Rank8A1Level7LocalVerificationRejected(
            "A1 level-7 differential scalar source is invalid") from exc
    return document


def _differential_loader(raw):
    document = _line_json(raw, "A1 level-7 dense/path observation")
    try:
        exact = DIFFERENTIAL._validate_candidate(document)
    except DIFFERENTIAL.A1Level5FusionPathDifferentialRejected as exc:
        raise Rank8A1Level7LocalVerificationRejected(str(exc)) from exc
    if exact["level"] != LEVEL or not PATH._positive_gate(exact):
        _reject("A1 level-7 dense/path observation is not full-positive")
    return exact


def _transport_loader(raw):
    document = CORE.parse_json(raw, "A1 level-7 coordinate transport")
    try:
        return TRANSPORT._validate_envelope(document)
    except TRANSPORT.Rank8A1Level7CoordinateTransportRejected as exc:
        raise Rank8A1Level7LocalVerificationRejected(str(exc)) from exc


def _no_dependencies(_value):
    return ()


def _custom_profile(schema, loader, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json-line-or-document@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=loader,
        dependency_extractor=_no_dependencies,
    )


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8A1Level7LocalVerificationRejected(
            "A1 level-7 local-verification root fails its strict schema") \
            from exc
    body = document["body"]
    if document["verification_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(body)):
        _reject("A1 level-7 local-verification identity is stale")
    ids = [row["artifact_id"] for row in body["artifact_index"]]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        _reject("A1 level-7 artifact index is not canonical and unique")
    if any(body[name] is not False for name in _FALSE_AUTHORITIES):
        _reject("A1 level-7 local-verification root acquired authority")
    return document


def _root_document(body):
    exact = _copy_exact(body)
    return _validate_root({
        "schema": SCHEMA,
        "verification_id": ID_PREFIX + _sha256(CI.canonical_bytes(exact)),
        "body": exact,
    })


def _root_loader(raw):
    return _validate_root(CORE.parse_json(raw, "A1 level-7 verification root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="verification_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


@functools.lru_cache(maxsize=1)
def _profile_registry():
    custom = (
        _custom_profile(
            A1.PRIMARY_SCHEMA, _primary_loader,
            "a1-level7-family-primary-content-address@candidate-v1"),
        _custom_profile(
            SCALAR_SOURCE_SCHEMA, _scalar_loader,
            "a1-level7-differential-scalar-content-address@candidate-v1"),
        _custom_profile(
            DIFFERENTIAL_SCHEMA, _differential_loader,
            "a1-level7-differential-observation-content-address@candidate-v1"),
        _custom_profile(
            TRANSPORT.SCHEMA, _transport_loader,
            "rank8-a1-level7-coordinate-transport-content-address@candidate-v1"),
    )
    targets = tuple(sorted(
        set(CORE.common_artifact_schemas()) |
        {profile.artifact_schema for profile in custom}))
    root_profile = CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank8-a1-level7-local-verification-root-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "complete-rank8-a1-level7-verification-artifact-index@v1"),
        dependency_rules=(("verification_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )
    try:
        return CORE.compile_profile_registry((root_profile, *custom))
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise Rank8A1Level7LocalVerificationRejected(str(exc)) from exc


def _reference(identity, schema, raw):
    return CONTRACT.artifact_reference(identity, schema, raw)


def _source_state_from_bytes(primary_raw, scalar_raw, differential_raw):
    primary = _primary_loader(primary_raw)
    scalar = _scalar_loader(scalar_raw)
    differential = _differential_loader(differential_raw)
    if scalar != primary["spec"]:
        _reject("family primary and differential scalar source differ")
    try:
        transport = TRANSPORT.build_transport(primary_raw)
        TRANSPORT.validate_transport(transport, primary_raw=primary_raw)
    except TRANSPORT.Rank8A1Level7CoordinateTransportRejected as exc:
        raise Rank8A1Level7LocalVerificationRejected(str(exc)) from exc
    transported = transport["body"]["transport"]["transported_spec"]
    transported_raw = CI.canonical_bytes(transported)
    coordinates = {
        "source": "A1_LEVEL_7",
        "level": LEVEL,
        "workload_ordinal": WORKLOAD_ORDINAL,
        "ring_ordinal": RING_ORDINAL,
        "route_id": transport["body"]["route"]["route_id"],
    }
    primary_ref = _reference(
        transport["body"]["source_primary"]["artifact_id"],
        A1.PRIMARY_SCHEMA, primary_raw)
    scalar_ref = _reference(
        "symmetry-a1-level7-differential-scalar-file-sha256-" +
        _sha256(scalar_raw), SCALAR_SOURCE_SCHEMA, scalar_raw)
    differential_ref = _reference(
        "symmetry-a1-level7-differential-observation-file-sha256-" +
        _sha256(differential_raw), DIFFERENTIAL_SCHEMA, differential_raw)
    transport_raw = CI.canonical_bytes(transport)
    transport_ref = _reference(
        transport["transport_id"], TRANSPORT.SCHEMA, transport_raw)
    subject_ref = _reference(
        "rank8-a1-level7-transported-spec-sha256-" +
        _sha256(transported_raw), SUBJECT_SCHEMA, transported_raw)
    source_artifacts = {
        "family_primary": primary_ref,
        "differential_scalar": scalar_ref,
        "differential_observation": differential_ref,
        "coordinate_transport": transport_ref,
    }
    resolver = {
        primary_ref["artifact_id"]: primary_raw,
        scalar_ref["artifact_id"]: scalar_raw,
        differential_ref["artifact_id"]: differential_raw,
        transport_ref["artifact_id"]: transport_raw,
    }
    return {
        "coordinates": coordinates,
        "source_artifacts": source_artifacts,
        "item": {
            "coordinates": coordinates,
            "subject": subject_ref,
            "raw": transported_raw,
        },
        "resolver": resolver,
    }


def _read_regular(path, label):
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
            _reject(label + " is not one regular file")
        return path.read_bytes()
    except OSError as exc:
        raise Rank8A1Level7LocalVerificationRejected(
            label + " could not be read") from exc


def _file_reference(path):
    raw = _read_regular(path, "A1 level-7 upstream artifact")
    return {
        "relative_name": path.name,
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _member_receipt_id(result, level, label):
    rows = [row for row in result["members"] if row["level"] == level]
    if len(rows) != 1:
        _reject(label + " lacks one level-7 member")
    return rows[0]["receipt_id"]


def _upstream_state(
        repo, expected_commit, family_output_dir, differential_output_dir,
        environment):
    family = FAMILY.reopen_completed_family(
        repo=repo, expected_commit=expected_commit,
        output_dir=family_output_dir, environment=environment)
    differential = PATH.reopen_completed_differential(
        repo=repo, expected_commit=expected_commit,
        family_output_dir=family_output_dir,
        output_dir=differential_output_dir, environment=environment)
    if (
            family.get("public_durable_reopen_passed") is not True or
            differential.get("public_durable_reopen_passed") is not True or
            differential["result"]["upstream_family_campaign_id"] !=
                family["campaign_id"] or
            differential["result"]["upstream_family_complete_id"] !=
                family["complete_id"]):
        _reject("A1 family and differential public roots do not join")
    primary_path = Path(family["canonical_primary_paths"][LEVEL])
    family_member = primary_path.parent
    differential_member = (
        Path(differential_output_dir).absolute() / "members" /
        ("level-%04d" % LEVEL))
    try:
        family_receipt = FAMILY._validate_receipt(
            member=family_member, campaign_id=family["campaign_id"],
            level=LEVEL)
        differential_campaign = PATH._validate_campaign(PATH._load_json(
            Path(differential_output_dir).absolute() / PATH.CAMPAIGN_FILE,
            canonical=True))
        differential_receipt = PATH._validate_receipt(
            member=differential_member, campaign=differential_campaign,
            level=LEVEL)
    except (FAMILY.A1Levels5Through13ResumeRejected,
            PATH.A1Levels5Through13PathDifferentialRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank8A1Level7LocalVerificationRejected(
            "A1 level-7 upstream member receipts did not reopen") from exc
    if (
            family_receipt["receipt_id"] != _member_receipt_id(
                family["result"], LEVEL, "A1 family") or
            differential_receipt["receipt_id"] != _member_receipt_id(
                differential["result"], LEVEL, "A1 differential")):
        _reject("A1 level-7 upstream member receipt identities changed")
    primary_raw = _read_regular(primary_path, "A1 level-7 family primary")
    scalar_path = differential_member / PATH.SCALAR_SPEC_FILE
    differential_path = differential_member / PATH.DIFFERENTIAL_FILE
    scalar_raw = _read_regular(
        scalar_path,
        "A1 level-7 differential scalar")
    differential_raw = _read_regular(
        differential_path,
        "A1 level-7 differential observation")
    if (
            family_receipt["body"]["artifacts"][FAMILY.PRIMARY_FILE] !=
                _file_reference(primary_path) or
            differential_receipt["body"]["artifacts"][
                PATH.SCALAR_SPEC_FILE] != _file_reference(scalar_path) or
            differential_receipt["body"]["artifacts"][
                PATH.DIFFERENTIAL_FILE] !=
                _file_reference(differential_path)):
        _reject("A1 level-7 retained source bytes differ from member receipts")
    again_family = FAMILY.reopen_completed_family(
        repo=repo, expected_commit=expected_commit,
        output_dir=family_output_dir, environment=environment)
    again_differential = PATH.reopen_completed_differential(
        repo=repo, expected_commit=expected_commit,
        family_output_dir=family_output_dir,
        output_dir=differential_output_dir, environment=environment)
    if again_family != family or again_differential != differential:
        _reject("A1 upstream roots changed while level-7 bytes were read")
    source = _source_state_from_bytes(
        primary_raw, scalar_raw, differential_raw)
    source["upstream"] = {
        "family_campaign_id": family["campaign_id"],
        "family_complete_id": family["complete_id"],
        "family_level7_receipt_id": _member_receipt_id(
            family["result"], LEVEL, "A1 family"),
        "differential_campaign_id": differential["campaign_id"],
        "differential_complete_id": differential["complete_id"],
        "differential_level7_receipt_id": _member_receipt_id(
            differential["result"], LEVEL, "A1 differential"),
        "both_public_durable_reopens_passed": True,
    }
    return source


def _deep_validate(resolved):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("A1 level-7 reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("A1 level-7 verification closure has the wrong root count")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["verification_id"] != root_id:
        _reject("A1 level-7 verification root identity changed")
    body = root["body"]
    if body["implementation"] != _implementation_reference():
        _reject("A1 level-7 verification source binding changed")
    sources = body["source_artifacts"]
    rebuilt = _source_state_from_bytes(
        resolved.artifact_bytes(sources["family_primary"]["artifact_id"]),
        resolved.artifact_bytes(sources["differential_scalar"]["artifact_id"]),
        resolved.artifact_bytes(
            sources["differential_observation"]["artifact_id"]),
    )
    if (
            rebuilt["coordinates"] != body["coordinates"] or
            rebuilt["source_artifacts"] != sources):
        _reject("A1 level-7 retained source/transport join changed")
    try:
        receipt_ids = CORE.validate_reopened(
            resolved, root_id, body["artifact_index"],
            (rebuilt["item"],), body["rows"], body["shared_batch"],
            tuple(sources.values()))
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise Rank8A1Level7LocalVerificationRejected(str(exc)) from exc
    if (
            body["input_work_item_count"] != 45 or
            body["locally_verified_a1_member_count"] != 1 or
            body["remaining_general_realization_work_item_count"] != 44 or
            len(receipt_ids) != 1):
        _reject("A1 level-7 local-verification denominator changed")
    return {
        "verification_id": root_id,
        "manifest_id": resolved.manifest_id,
        "source": "A1_LEVEL_7",
        "workload_ordinal": WORKLOAD_ORDINAL,
        "ring_ordinal": RING_ORDINAL,
        "receipt_ids": list(receipt_ids),
        "all_contract_fusion_braided_outcomes_proved": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _emit_progress(phase, state):
    try:
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "category_l0_rank8_a1_level7_local_verification",
            "context": "RUN",
            "phase": phase,
            "unit_kind": "campaign_phase",
            "unit_id": phase,
            "unit_ordinal": 1 if phase == "FAMILY_DIFFERENTIAL_REOPEN" else (
                2 if phase == "C4_C5_BATCH" else 3),
            "unit_count": 3,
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


def run_real(
        repo, expected_commit, family_output_dir, differential_output_dir,
        output_directory, *, environment=None):
    output = _require_fresh_output(
        Path(output_directory).absolute(), environment)
    _emit_progress("FAMILY_DIFFERENTIAL_REOPEN", "STARTED")
    source = _upstream_state(
        repo, expected_commit, family_output_dir,
        differential_output_dir, environment)
    _emit_progress("FAMILY_DIFFERENTIAL_REOPEN", "RETURNED")
    _emit_progress("C4_C5_BATCH", "STARTED")
    try:
        executions = BATCH.execute_primary_batch(
            ((source["item"]["subject"], source["item"]["raw"]),),
            PROFILE, environment=environment)
    except (BATCH.LocalVerificationBatchRejected,
            BATCH.LocalVerificationBatchUnavailable) as exc:
        raise Rank8A1Level7LocalVerificationUnavailable(
            "A1 level-7 exact category verifier did not close") from exc
    _emit_progress("C4_C5_BATCH", "RETURNED")
    try:
        rows, execution_refs, execution_raw, batch_ref = CORE.execution_state(
            (source["item"],), executions)
    except CORE.ExactLocalVerificationArchiveCoreRejected as exc:
        raise Rank8A1Level7LocalVerificationRejected(str(exc)) from exc
    references = dict(source["source_artifacts"])
    references = {row["artifact_id"]: row for row in references.values()}
    resolver = dict(source["resolver"])
    for artifact_id, reference in execution_refs.items():
        prior = references.get(artifact_id)
        if prior is not None and prior != reference:
            _reject("A1 source/execution artifact collision")
        references[artifact_id] = reference
        resolver[artifact_id] = execution_raw[artifact_id]
    body = {
        "implementation": _implementation_reference(),
        "upstream": source["upstream"],
        "source_artifacts": source["source_artifacts"],
        "coordinates": source["coordinates"],
        "verification_profile": PROFILE,
        "shared_batch": batch_ref,
        "rows": rows,
        "artifact_index": sorted(
            references.values(), key=lambda row: row["artifact_id"]),
        "input_work_item_count": 45,
        "locally_verified_a1_member_count": 1,
        "remaining_general_realization_work_item_count": 44,
        "one_shared_verifier_process": True,
        "full_category_contract_fusion_braided_proved": True,
        "solver_invoked": False,
        "category_identity_minted": False,
        "general_search_denominator_changed": False,
        **dict(_FALSE_AUTHORITIES),
    }
    root = _root_document(body)
    root_raw = CI.canonical_bytes(root)
    root_ref = _reference(root["verification_id"], SCHEMA, root_raw)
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
            OSError, ValueError) as exc:
        raise Rank8A1Level7LocalVerificationRejected(
            "A1 level-7 local-verification archive did not close") from exc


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
        raise Rank8A1Level7LocalVerificationRejected(
            "A1 level-7 local-verification archive did not reopen") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--repo")
    parser.add_argument("--expected-commit")
    parser.add_argument("--family-output-dir")
    parser.add_argument("--differential-output-dir")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest")
    args = parser.parse_args(argv)
    if not args.run_real:
        print("rank8 A1 level7 local verification: UNRUN (explicit --run-real required)")
        return 0
    if not args.output_dir:
        parser.error("--run-real requires --output-dir")
    if args.reopen_manifest:
        result = reopen(args.output_dir, args.reopen_manifest)
    else:
        required = (
            args.repo, args.expected_commit, args.family_output_dir,
            args.differential_output_dir)
        if not all(required):
            parser.error(
                "fresh --run-real requires repo, commit, and upstream roots")
        result = run_real(
            args.repo, args.expected_commit, args.family_output_dir,
            args.differential_output_dir, args.output_dir,
            environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
