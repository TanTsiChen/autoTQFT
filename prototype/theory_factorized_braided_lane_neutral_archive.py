#!/usr/bin/env python3
"""Durably archive one factorized lane-neutral common category member.

The source adapter has already reopened the exact discovery, C6, and C7
roots.  This thin successor resolves their registered common-member closure
against the factorized profile registry and delegates physical persistence to
the shared closed-artifact archive.  It runs no category algebra and grants no
admission, release, writer, product, or standalone scientific authority.
"""

from __future__ import annotations

import argparse
import builtins
import hashlib
import os
from pathlib import Path

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_lane_neutral_factorized_profile_registry as REGISTRY
import solver_verifier_lane_neutral_multi_route_evidence_profile as EVIDENCE
import solver_verifier_lane_neutral_verified_category as COMMON
import theory_factorized_braided_source_reopen as SOURCE
import theory_factorized_braided_verified_category_adapter as ADAPTER


class FactorizedBraidedLaneNeutralArchiveRejected(ValueError):
    """The exact member closure or physical archive failed closed."""


_FALSE_AUTHORITIES = {
    "scientific_authority": False,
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
_SOURCE_PATH = __file__
_PRODUCTION_OPEN = builtins.open
_PRODUCTION_SHA256 = hashlib.sha256
_PRODUCTION_ADAPTER_COMPILE = ADAPTER.compile_factorized_verified_member
_PRODUCTION_REGISTRY_COMPILE = (
    REGISTRY.compile_lane_neutral_factorized_profile_registry_candidate)
_PRODUCTION_CLOSURE_BUILD = CLOSURE.build_and_resolve_closure
_PRODUCTION_ARCHIVE_OPEN = ARCHIVE.open_archive_session
_PRODUCTION_COMMON_VALIDATE = COMMON.validate_member_with_artifacts
_PRODUCTION_ROUTE_NAME = EVIDENCE.route_name
with _PRODUCTION_OPEN(_SOURCE_PATH, "rb") as _handle:
    _SOURCE_RAW = _handle.read()
_SOURCE_SHA256 = _PRODUCTION_SHA256(_SOURCE_RAW).hexdigest()
_PRODUCTION_BINDINGS = (
    (ADAPTER, "compile_factorized_verified_member",
     _PRODUCTION_ADAPTER_COMPILE),
    (REGISTRY, "compile_lane_neutral_factorized_profile_registry_candidate",
     _PRODUCTION_REGISTRY_COMPILE),
    (CLOSURE, "build_and_resolve_closure", _PRODUCTION_CLOSURE_BUILD),
    (ARCHIVE, "open_archive_session", _PRODUCTION_ARCHIVE_OPEN),
    (COMMON, "validate_member_with_artifacts", _PRODUCTION_COMMON_VALIDATE),
    (EVIDENCE, "route_name", _PRODUCTION_ROUTE_NAME),
    (builtins, "open", _PRODUCTION_OPEN),
    (hashlib, "sha256", _PRODUCTION_SHA256),
)


def _reject(message):
    raise FactorizedBraidedLaneNeutralArchiveRejected(message)


def _contains(parent, child):
    try:
        return os.path.commonpath((str(parent), str(child))) == str(parent)
    except ValueError:
        return False


def _require_callpoints():
    if any(getattr(owner, name, None) is not expected
           for owner, name, expected in _PRODUCTION_BINDINGS):
        _reject("factorized lane-neutral archive callpoints changed")
    try:
        with _PRODUCTION_OPEN(_SOURCE_PATH, "rb") as handle:
            current = handle.read()
    except OSError as exc:
        raise FactorizedBraidedLaneNeutralArchiveRejected(
            "factorized lane-neutral archive source is unavailable") from exc
    if (current != _SOURCE_RAW or
            _PRODUCTION_SHA256(current).hexdigest() != _SOURCE_SHA256):
        _reject("factorized lane-neutral archive source changed after import")


def _require_fresh_output(output_directory, protected_directories):
    output = Path(output_directory).absolute()
    if (not output.is_absolute() or output.exists() or output.is_symlink() or
            not output.parent.is_dir() or output.parent.is_symlink()):
        _reject("factorized lane-neutral output must be one fresh directory")
    target = Path(os.path.realpath(output.parent)) / output.name
    try:
        protected = [
            Path(os.path.realpath(Path(path).absolute()))
            for path in protected_directories]
    except (OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedLaneNeutralArchiveRejected(
            "factorized lane-neutral protected path is invalid") from exc
    if any(_contains(path, target) or _contains(target, path)
           for path in protected):
        _reject("factorized lane-neutral output overlaps an input")
    return target


def _validate_resolved(resolved):
    if (not isinstance(resolved, CLOSURE.ResolvedArtifactClosure) or
            len(resolved.root_ids) != 1):
        _reject("factorized lane-neutral closure has the wrong root set")
    root_id = resolved.root_ids[0]
    reference = resolved.artifact_reference(root_id)
    if reference["artifact_schema"] != COMMON.SCHEMA:
        _reject("factorized lane-neutral closure root profile changed")
    artifacts = {
        artifact_id: resolved.artifact_bytes(artifact_id)
        for artifact_id in resolved.artifact_ids}
    try:
        member = EVIDENCE.loads_member(artifacts[root_id])
        if (COMMON.member_reference(member) != reference or
                _PRODUCTION_ROUTE_NAME(member) != "category_factorized_v1" or
                _PRODUCTION_COMMON_VALIDATE(member, artifacts) != member):
            _reject("factorized lane-neutral member closure changed")
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, FactorizedBraidedLaneNeutralArchiveRejected):
            raise
        raise FactorizedBraidedLaneNeutralArchiveRejected(
            "factorized lane-neutral member did not deeply reopen") from exc
    return {
        "manifest_id": resolved.manifest_id,
        "verified_category_member": reference,
        "source_route": "category_factorized_v1",
        "artifact_count": len(resolved.artifact_ids),
        "root_count": 1,
        "registered_factorized_closure_replayed": True,
        "source_primary_receipts_atomically_validated": True,
        "source_primary_receipt_internal_artifacts_rehydrated": False,
        "c6_receipt_dependencies_resolved": True,
        "category_algebra_recomputed": False,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _archive_compiled(compiled, output_directory, registry):
    try:
        member = compiled["verified_category_member"]
        reference = compiled["verified_category_member_reference"]
        assignments = compiled["artifact_assignments"]
        if (_PRODUCTION_COMMON_VALIDATE(
                member, compiled["artifact_bytes_by_id"]) != member or
                COMMON.member_reference(member) != reference):
            _reject("factorized adapter output changed before archival")
        resolved, _canonical = _PRODUCTION_CLOSURE_BUILD(
            [reference], assignments, registry)
        archive = _PRODUCTION_ARCHIVE_OPEN(registry)
        archived = archive.archive(resolved, str(output_directory))
        reopened = archive.load(str(output_directory), archived["manifest_id"])
        summary = _validate_resolved(reopened)
        if (summary["manifest_id"] != archived["manifest_id"] or
                archived["physical_closure_replayed"] is not True or
                archived["category_algebra_recomputed"] is not False):
            _reject("factorized physical archive result changed")
        return summary
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            COMMON.LaneNeutralVerifiedCategoryRejected,
            OSError, TypeError, ValueError) as exc:
        if isinstance(exc, FactorizedBraidedLaneNeutralArchiveRejected):
            raise
        raise FactorizedBraidedLaneNeutralArchiveRejected(
            "factorized lane-neutral archive did not close") from exc


def run_real(
        discovery_directory, source_root, c6_directory, c6_manifest_id,
        c7_directory, c7_manifest_id, output_directory,
        *, repo=SOURCE.DISCOVERY.REPO):
    """Compile and physically archive one exact factorized common member."""
    _require_callpoints()
    output = _require_fresh_output(output_directory, (
        repo, discovery_directory, c6_directory, c7_directory))
    try:
        compiled = _PRODUCTION_ADAPTER_COMPILE(
            discovery_directory, source_root, c6_directory, c6_manifest_id,
            c7_directory, c7_manifest_id, repo=repo)
        registry = _PRODUCTION_REGISTRY_COMPILE()
        return _archive_compiled(compiled, output, registry)
    except (
            ADAPTER.FactorizedBraidedVerifiedCategoryAdapterRejected,
            REGISTRY.LaneNeutralFactorizedProfileRegistryRejected,
            OSError, TypeError, ValueError) as exc:
        if isinstance(exc, FactorizedBraidedLaneNeutralArchiveRejected):
            raise
        raise FactorizedBraidedLaneNeutralArchiveRejected(
            "factorized lane-neutral archive input was rejected") from exc


def reopen(archive_directory, manifest_id):
    """Deep-reopen one common-member closure without its source paths."""
    _require_callpoints()
    try:
        registry = _PRODUCTION_REGISTRY_COMPILE()
        resolved = _PRODUCTION_ARCHIVE_OPEN(registry).load(
            str(Path(archive_directory).absolute()), manifest_id)
        return _validate_resolved(resolved)
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            REGISTRY.LaneNeutralFactorizedProfileRegistryRejected,
            OSError, TypeError, ValueError) as exc:
        if isinstance(exc, FactorizedBraidedLaneNeutralArchiveRejected):
            raise
        raise FactorizedBraidedLaneNeutralArchiveRejected(
            "factorized lane-neutral durable reopen failed") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--discovery-directory")
    parser.add_argument("--source-root")
    parser.add_argument("--c6-directory")
    parser.add_argument("--c6-manifest-id")
    parser.add_argument("--c7-directory")
    parser.add_argument("--c7-manifest-id")
    parser.add_argument("--output-directory")
    parser.add_argument("--repo", default=SOURCE.DISCOVERY.REPO)
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "theory factorized braided lane-neutral archive: UNRUN "
            "(explicit --run-real required)")
        return 0
    required = (
        arguments.discovery_directory, arguments.source_root,
        arguments.c6_directory, arguments.c6_manifest_id,
        arguments.c7_directory, arguments.c7_manifest_id,
        arguments.output_directory)
    if not all(required):
        parser.error("--run-real requires every exact input and output")
    summary = run_real(
        arguments.discovery_directory, arguments.source_root,
        arguments.c6_directory, arguments.c6_manifest_id,
        arguments.c7_directory, arguments.c7_manifest_id,
        arguments.output_directory, repo=arguments.repo)
    print(CI.canonical_json(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
