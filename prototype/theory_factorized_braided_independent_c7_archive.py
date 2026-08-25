#!/usr/bin/env python3
"""Durable independent-C7 assurance for one structured-ansatz survivor.

The upstream discovery owns exactification, causal F/R production, full local
C4/C5 verification, and the primary SP2 identity.  This successor first uses
that owner's public durable validator, then adapts the single validated scalar
R presentation and its SP2 kernel to the shared exact independent-C7 archive
core.  It does not claim a solution-family quotient, catalogue comparison,
novelty, admission, activation, release, or product authority.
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
import category_l0_exact_independent_c7_archive_core_candidate as CORE
import causal_discovery_braided_identity as IDENTITY
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import theory_factorized_braided_discovery as DISCOVERY


SCHEMA = "theory-factorized-braided-independent-c7-archive@v1-candidate"
ID_PREFIX = "theory-factorized-braided-independent-c7-sha256-"
IMPLEMENTATION_PREFIX = (
    "theory-factorized-braided-independent-c7-implementation-sha256-")
MATH_PREFIX = "theory-factorized-braided-independent-c7-math-sha256-"
KERNEL_PREFIX = "theory-factorized-braided-sp2-kernel-sha256-"

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "theory_factorized_braided_independent_c7_archive_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/theory_factorized_braided_independent_c7_archive.py",
    "prototype/schemas/"
    "theory_factorized_braided_independent_c7_archive_v1_candidate.schema.json",
    "prototype/category_l0_exact_independent_c7_archive_core_candidate.py",
    "prototype/theory_factorized_braided_discovery.py",
    "prototype/causal_discovery_braided_identity.py",
    "prototype/solver_verifier_causal_survivor_identity.py",
    "prototype/atlas_fr_independent_c7.py",
    "prototype/solver_verifier_cr1_independent_c7.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/canonical_identity.py",
    "prototype/solver_verifier_contract.py",
    "requirements.txt",
)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "categorification_exhaustion_authority": False,
    "equivalence_authority": False,
    "own_canon_authority": False,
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


class FactorizedBraidedIndependentC7ArchiveRejected(ValueError):
    """The source identity, independent replay, or durable join changed."""


class FactorizedBraidedIndependentC7ArchiveUnavailable(RuntimeError):
    """The fresh independent-C7 evaluator did not return normally."""


def _reject(message):
    raise FactorizedBraidedIndependentC7ArchiveRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _parse_json(raw, label):
    try:
        return CORE.parse_json(raw, label)
    except CORE.ExactIndependentC7ArchiveCoreRejected as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(str(exc)) from exc


def _read_regular(path, label):
    try:
        if path.is_symlink() or not path.is_file():
            _reject(label + " is not a regular file")
        return path.read_bytes()
    except OSError as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(
            label + " could not be read") from exc


def _binding(relative):
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation_reference():
    try:
        bindings = [_binding(relative) for relative in _SOURCE_PATHS]
    except OSError as exc:
        raise FactorizedBraidedIndependentC7ArchiveUnavailable(
            "factorized C7 implementation source is unavailable") from exc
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
    except (OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise FactorizedBraidedIndependentC7ArchiveUnavailable(
            "factorized C7 archive schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(
            "factorized C7 root fails its strict schema") from exc
    body = document["body"]
    if document["assurance_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(body)):
        _reject("factorized C7 root address changed")
    identities = [row["artifact_id"] for row in body["artifact_index"]]
    if identities != sorted(identities) or len(identities) != len(set(identities)):
        _reject("factorized C7 artifact index changed")
    if any(body[field] is not False for field in _FALSE_AUTHORITIES):
        _reject("factorized C7 root acquired authority")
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
    return _validate_root(_parse_json(raw, "factorized C7 root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="assurance_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _canonical_loader(raw):
    return _parse_json(raw, "factorized C7 evidence")


def _implementation_loader(raw):
    try:
        return CORE.C7_RECORD.loads_implementation(raw)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(
            "independent C7 implementation is invalid") from exc


def _opaque_loader(raw):
    if not isinstance(raw, bytes):
        _reject("factorized C7 source is not exact bytes")
    return raw


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    common = CORE.common_child_profiles()
    child_profiles = {IDENTITY.SCHEMA: "application/json", **common}
    targets = tuple(sorted(child_profiles))
    profiles = [CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "factorized-braided-independent-c7-root@candidate-v1"),
        dependency_extraction_profile="complete-root-artifact-index@v1",
        dependency_rules=(("assurance_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )]
    opaque = {"implementation-source@v1", "json-document-source@v1",
              "json-schema-source@v1", "julia-source@v1",
              "python-source@v1"}
    for schema, media_type in sorted(child_profiles.items()):
        if schema == CORE.C7_RECORD.IMPLEMENTATION_SCHEMA:
            loader = _implementation_loader
        elif schema in opaque or media_type != "application/json":
            loader = _opaque_loader
        else:
            loader = _canonical_loader
        profiles.append(CLOSURE.ArtifactProfile(
            artifact_schema=schema,
            media_type=media_type,
            byte_validation_profile=(
                "exact-byte-sequence@v1"
                if schema in opaque or media_type != "application/json"
                else "autotqft-exact-json@v1"),
            identity_validation_profile=(
                "factorized-braided-independent-c7-child-%s@candidate-v1" %
                schema),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=loader,
            dependency_extractor=_no_dependencies,
        ))
    return CLOSURE.compile_candidate_profile_registry(tuple(profiles))


def _emit_progress(phase, state):
    try:
        event = {
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "factorized_braided_independent_c7_archive",
            "context": "SINGLE_CANDIDATE_ASSURANCE",
            "phase": phase,
            "unit_kind": phase,
            "unit_id": "structured-ansatz-candidate",
            "unit_ordinal": 1,
            "unit_count": 1,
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


def _identity_reference(identity, raw):
    return CONTRACT.artifact_reference(
        identity["result_id"], IDENTITY.SCHEMA, raw)


def _source_row(identity, subject_raw):
    try:
        survivor = identity["body"]["survivor_identity_result"]
        SURVIVOR._validate_document(survivor)
        body = survivor["body"]
        subject_reference = body["braided_archive_binding"]["presentation"]
        kernel = body["kernel"]
        kernel_raw = CI.canonical_bytes(kernel)
        kernel_reference = CONTRACT.artifact_reference(
            KERNEL_PREFIX + _sha256(kernel_raw), SURVIVOR.KERNEL_SCHEMA,
            kernel_raw)
        row = {
            "coordinates": {
                "campaign_id": identity["campaign_id"],
                "candidate_record_id": identity["candidate_record_id"],
                "source_identity_result_id": identity["result_id"],
            },
            "occurrence_id": "structured-ansatz-survivor-000001",
            "subject": subject_reference,
            "subject_raw": subject_raw,
            "sp2_kernel": kernel_reference,
            "kernel_raw": kernel_raw,
        }
        return CORE.validate_source_rows((row,))[0]
    except (KeyError, TypeError, ValueError,
            SURVIVOR.CausalSurvivorIdentityRejected,
            SURVIVOR.CausalSurvivorIdentityUnavailable,
            SURVIVOR.CausalSurvivorIdentityDisagreement,
            CORE.ExactIndependentC7ArchiveCoreRejected) as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(
            "factorized survivor does not provide one complete C7 source") from exc


def _open_source(discovery_directory, source_root, repo):
    discovery = Path(discovery_directory).absolute()
    if discovery.is_symlink() or not discovery.is_dir():
        _reject("factorized braided discovery root is not a real directory")
    result_root = discovery / DISCOVERY._BRAIDED_DIRECTORY
    campaign_path = discovery / DISCOVERY.BASE._CAMPAIGN_FILE
    identity_path = result_root / IDENTITY.RESULT_FILE
    subject_path = result_root / IDENTITY.BRAIDED.OUTPUT_SPEC_FILE
    raw = _read_regular(identity_path, "factorized braided identity")
    subject_raw_before = _read_regular(
        subject_path, "factorized braided exact presentation")
    identity = _parse_json(raw, "factorized braided identity")
    try:
        IDENTITY.validate_result(
            identity, str(campaign_path), root=source_root,
            result_root=str(result_root), repo=repo)
    except (
            IDENTITY.CausalDiscoveryBraidedIdentityRejected,
            IDENTITY.CausalDiscoveryBraidedIdentityUnavailable,
            IDENTITY.CausalDiscoveryBraidedIdentityDisagreement,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(
            "factorized braided identity did not deeply reopen") from exc
    subject_raw_after = _read_regular(
        subject_path, "factorized braided exact presentation")
    if subject_raw_after != subject_raw_before:
        _reject("factorized braided exact presentation changed during reopen")
    if (
            identity["body"]["outcome"] != "EXACT_IDENTITY_ESTABLISHED" or
            identity["body"]["survivor_identity_result"] is None):
        _reject("factorized braided discovery has no proved survivor")
    return identity, raw, _source_row(identity, subject_raw_after)


def _execute(identity, identity_raw, source):
    def progress(state, _unit_id, _ordinal, _total):
        _emit_progress("JOINT_C7", state)

    try:
        execution = CORE.execute(
            ({key: source[key] for key in (
                "coordinates", "occurrence_id", "subject", "subject_raw",
                "sp2_kernel", "kernel_raw")},),
            math_prefix=MATH_PREFIX, progress=progress)
    except CORE.ExactIndependentC7ArchiveCoreUnavailable as exc:
        raise FactorizedBraidedIndependentC7ArchiveUnavailable(
            "factorized independent C7 did not return normally") from exc
    except CORE.ExactIndependentC7ArchiveCoreRejected as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(str(exc)) from exc
    reference = _identity_reference(identity, identity_raw)
    CORE.put_artifact(execution["artifacts"], reference, identity_raw)
    execution["source_identity"] = reference
    return execution


def _body(execution):
    row = execution["rows"][0]
    return {
        "implementation": _implementation_reference(),
        "source_braided_identity": execution["source_identity"],
        "independent_c7_implementation": execution[
            "implementation_reference"],
        "row": row,
        "artifact_index": sorted(
            [reference for reference, _raw in execution["artifacts"].values()],
            key=lambda value: value["artifact_id"]),
        "member_count": 1,
        "joint_replay_count": 1,
        "evaluator_launch_count": 1,
        "based_ring_minimizer_count": row[
            "based_ring_automorphism_order"],
        "invariant_candidate_count": row["joint_candidate_count"],
        "source_identity_deep_reopened": True,
        "complete_minimizer_fibre_consumed": True,
        "independent_sp2_envelope_agreed": True,
        "complete_independent_implementation_closure_retained": True,
        "single_candidate_independent_c7_assurance_established": True,
        "solution_family_exhaustion_computed": False,
        "family_quotient_computed": False,
        "primary_c7_implementation_imported": False,
        "category_algebra_recomputed": False,
        "durable_reopen_reexecutes_c7": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _deep_validate(resolved, discovery_directory, source_root, repo):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("factorized C7 reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("factorized C7 closure root count changed")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["assurance_id"] != root_id:
        _reject("factorized C7 root address changed")
    body = root["body"]
    if body["implementation"] != _implementation_reference():
        _reject("factorized C7 implementation bytes changed")
    indexed = {row["artifact_id"]: row for row in body["artifact_index"]}
    physical = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if set(indexed) != physical:
        _reject("factorized C7 physical closure changed")

    identity, identity_raw, source = _open_source(
        discovery_directory, source_root, repo)
    source_reference = _identity_reference(identity, identity_raw)
    if (
            body["source_braided_identity"] != source_reference or
            resolved.artifact_bytes(source_reference["artifact_id"]) !=
                identity_raw):
        _reject("factorized C7 source identity join changed")
    plain_source = {key: source[key] for key in (
        "coordinates", "occurrence_id", "subject", "subject_raw",
        "sp2_kernel", "kernel_raw")}
    try:
        implementation_reference, orders, children = CORE.validate_reopened(
            resolved, (body["row"],), (plain_source,),
            math_prefix=MATH_PREFIX)
    except CORE.ExactIndependentC7ArchiveCoreRejected as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(str(exc)) from exc
    if body["independent_c7_implementation"] != implementation_reference:
        _reject("factorized C7 implementation reference changed")
    referenced = {source_reference["artifact_id"]: source_reference}
    for artifact_id, reference in children.items():
        prior = referenced.get(artifact_id)
        if prior is not None and prior != reference:
            _reject("factorized C7 recursive reference collided")
        referenced[artifact_id] = reference
    order = orders[0]
    if (
            len(orders) != 1 or body["member_count"] != 1 or
            body["joint_replay_count"] != 1 or
            body["evaluator_launch_count"] != 1 or
            body["based_ring_minimizer_count"] != order or
            body["invariant_candidate_count"] != 2 * order or
            body["source_identity_deep_reopened"] is not True or
            body["complete_minimizer_fibre_consumed"] is not True or
            body["independent_sp2_envelope_agreed"] is not True or
            body["complete_independent_implementation_closure_retained"] is
                not True or
            body["single_candidate_independent_c7_assurance_established"] is
                not True or
            any(body[field] is not False for field in (
                "solution_family_exhaustion_computed",
                "family_quotient_computed",
                "primary_c7_implementation_imported",
                "category_algebra_recomputed",
                "durable_reopen_reexecutes_c7")) or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        _reject("factorized C7 accounting changed")
    if set(referenced) != set(indexed):
        _reject("factorized C7 retained an extra or missing artifact")
    if any(indexed[artifact_id] != reference
           for artifact_id, reference in referenced.items()):
        _reject("factorized C7 artifact reference changed")
    return {
        "assurance_id": root_id,
        "manifest_id": resolved.manifest_id,
        "source_identity_result_id": identity["result_id"],
        "candidate_record_id": identity["candidate_record_id"],
        "joint_replay_count": 1,
        "based_ring_automorphism_order": order,
        "invariant_candidate_count": 2 * order,
        "independent_sp2_envelope_agreed": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _contains(parent, child):
    try:
        return os.path.commonpath((str(parent), str(child))) == str(parent)
    except ValueError:
        return False


def _require_output(output_directory, discovery_directory, environment):
    output = Path(output_directory).absolute()
    if (
            not output.is_absolute() or output.exists() or output.is_symlink() or
            not output.parent.is_dir() or output.parent.is_symlink()):
        _reject("factorized C7 output must be one fresh directory")
    try:
        target = Path(os.path.realpath(output.parent)) / output.name
        discovery = Path(os.path.realpath(Path(discovery_directory).absolute()))
        protected = [Path(os.path.realpath(_ROOT)), discovery]
        configured = dict(environment)
        project = configured.get("JULIA_VERIFY_PROJECT", "").strip()
        if project:
            protected.append(Path(os.path.realpath(project)))
        for depot in configured.get("JULIA_DEPOT_PATH", "").split(os.pathsep):
            if depot.strip():
                protected.append(Path(os.path.realpath(depot.strip())))
    except (OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(
            "factorized C7 output isolation failed") from exc
    if any(_contains(path, target) or _contains(target, path)
           for path in protected):
        _reject("factorized C7 output overlaps a protected input")
    return target


def run_real(discovery_directory, source_root, output_directory, *,
             repo=DISCOVERY.REPO, environment=None):
    configured = os.environ.copy() if environment is None else dict(environment)
    if configured != dict(os.environ):
        _reject("factorized C7 requires the current exact process environment")
    output = _require_output(
        output_directory, discovery_directory, configured)
    _emit_progress("SOURCE_IDENTITY_REOPEN", "STARTED")
    identity, identity_raw, source = _open_source(
        discovery_directory, source_root, repo)
    _emit_progress("SOURCE_IDENTITY_REOPEN", "RETURNED")
    execution = _execute(identity, identity_raw, source)
    root = _root_document(_body(execution))
    root_raw = CI.canonical_bytes(root)
    root_reference = _root_reference(root)
    assignments = list(execution["artifacts"].values())
    assignments.append((root_reference, root_raw))
    registry = _profile_registry()
    try:
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [root_reference], assignments, registry)
        _emit_progress("DURABLE_ARCHIVE", "STARTED")
        archive = ARCHIVE.open_archive_session(registry)
        archived = archive.archive(resolved, str(output))
        reopened = archive.load(str(output), archived["manifest_id"])
        _emit_progress("DURABLE_ARCHIVE", "RETURNED")
        _emit_progress("DURABLE_REOPEN", "STARTED")
        result = _deep_validate(
            reopened, discovery_directory, source_root, repo)
        _emit_progress("DURABLE_REOPEN", "RETURNED")
        return result
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(
            "factorized C7 archive did not close") from exc


def reopen(discovery_directory, source_root, assurance_directory,
           assurance_manifest_id, *, repo=DISCOVERY.REPO):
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
            CORE.ExactIndependentC7ArchiveCoreRejected,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedIndependentC7ArchiveRejected(
            "factorized C7 archive did not reopen") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--discovery-output")
    parser.add_argument("--source-root")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest")
    parser.add_argument("--repo", default=DISCOVERY.REPO)
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "factorized braided independent C7 archive: UNRUN "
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
