"""Narrow same-campaign resume for the ten natural rank-four ring units.

Only a root-last COMPLETE ring producer closure is reusable.  An incomplete
ring is ignored and recomputed in a fresh output.  After all ten closures are
present, every F/R archive is deeply reopened and C4/C5 are rerun in one new
process-local verifier session before one atomic full-cohort SP2 batch.

This module is intentionally rank4-specific.  It is not a general checkpoint
graph, migration layer, verifier-capability serialization format, or database
resume mechanism.
"""

from __future__ import annotations

import functools
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
from typing import Any, Mapping

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_multi_n_runner_core as COHORT
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation as RUNTIME
import solver_verifier_contract as CONTRACT

RANK4 = COHORT.BoundedCohortRunner(4)


CAMPAIGN_SCHEMA = (
    "causal-discovery-bounded-rank4-ring-campaign@v2-candidate")
RING_COMPLETE_SCHEMA = (
    "causal-discovery-bounded-rank4-ring-complete@v2-candidate")
VALIDITY_SCHEMA = (
    "causal-discovery-bounded-rank4-ring-validity@v2-candidate")
RESULT_SCHEMA = "causal-discovery-bounded-rank4-ring-result@v2-candidate"
ROOT_COMPLETE_SCHEMA = (
    "causal-discovery-bounded-rank4-ring-root-complete@v2-candidate")

CAMPAIGN_DIRECTORY = "CAMPAIGN.archive"
RINGS_DIRECTORY = "rings"
ATTEMPTS_DIRECTORY = "attempts"
RING_COMPLETE_DIRECTORY = "COMPLETE.archive"
VALIDITY_FILE = "bounded-rank4-ring-validity-v2.json"
RESULT_FILE = "bounded-rank4-ring-result-v2.json"
ROOT_COMPLETE_DIRECTORY = "ROOT-COMPLETE.archive"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_SCHEMA_RELATIVE = (
    "prototype/schemas/"
    "causal_discovery_bounded_rank4_ring_resume_v2_candidate.schema.json")
_SCHEMA_PATH = os.path.join(_REPO, _SCHEMA_RELATIVE)
_MODULE_RELATIVE = (
    "prototype/causal_discovery_bounded_rank4_ring_resume_v2.py")
_DOCUMENT_ID_FIELDS = {
    CAMPAIGN_SCHEMA: (
        "campaign_id", "causal-discovery-bounded-rank4-ring-campaign-sha256-",
        "autotqft-rank4-ring-campaign@v2"),
    RING_COMPLETE_SCHEMA: (
        "ring_complete_id",
        "causal-discovery-bounded-rank4-ring-complete-sha256-",
        "autotqft-rank4-ring-complete@v2"),
    VALIDITY_SCHEMA: (
        "validity_id", "causal-discovery-bounded-rank4-ring-validity-sha256-",
        "autotqft-rank4-ring-validity@v2"),
    RESULT_SCHEMA: (
        "result_id", "causal-discovery-bounded-rank4-ring-result-sha256-",
        "autotqft-rank4-ring-result@v2"),
    ROOT_COMPLETE_SCHEMA: (
        "root_complete_id",
        "causal-discovery-bounded-rank4-ring-root-complete-sha256-",
        "autotqft-rank4-ring-root-complete@v2"),
}
_FINAL_NAMES = {
    RESULT_FILE, ROOT_COMPLETE_DIRECTORY, RANK4.validity_file,
    RANK4.result_file,
}


class BoundedRank4RingResumeRejected(ValueError):
    """The checkpoint topology, exact bindings, or replay changed."""


class BoundedRank4RingResumeIncompatible(BoundedRank4RingResumeRejected):
    """A prior directory is outside this exact same-campaign boundary."""


class BoundedRank4RingResumeUnavailable(RuntimeError):
    """An operational filesystem or scientific runtime action is unavailable."""


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value: Any) -> Any:
    return CI.loads_exact_json(CI.canonical_json(value))


@functools.lru_cache(maxsize=1)
def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        raw = Path(_SCHEMA_PATH).read_bytes()
        schema = CI.loads_exact_json(raw.decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise BoundedRank4RingResumeUnavailable(
            "rank4 ring-resume schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _document_id(schema: str, body: Mapping[str, Any]) -> str:
    try:
        _field, prefix, tag = _DOCUMENT_ID_FIELDS[schema]
    except KeyError as exc:
        raise BoundedRank4RingResumeRejected(
            "unsupported rank4 ring-resume document schema") from exc
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _mint(schema: str, body: Mapping[str, Any]) -> dict[str, Any]:
    field = _DOCUMENT_ID_FIELDS[schema][0]
    exact = _copy_exact(body)
    document = {
        "schema": schema,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        field: _document_id(schema, exact),
        "body": exact,
    }
    return _validate_document(document)


def _validate_document(document: Any) -> dict[str, Any]:
    try:
        _schema_validator().validate(document)
        schema = document["schema"]
        field = _DOCUMENT_ID_FIELDS[schema][0]
        if document[field] != _document_id(schema, document["body"]):
            raise ValueError("content identity is stale")
    except (KeyError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise BoundedRank4RingResumeRejected(
            "rank4 ring-resume document is malformed or stale") from exc
    return _copy_exact(document)


def _loads_document(raw: bytes) -> dict[str, Any]:
    if not isinstance(raw, bytes):
        raise BoundedRank4RingResumeRejected(
            "rank4 ring-resume artifact is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise BoundedRank4RingResumeRejected(
            "rank4 ring-resume artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise BoundedRank4RingResumeRejected(
            "rank4 ring-resume artifact is not canonical")
    return _validate_document(document)


def _document_reference(document: Mapping[str, Any]) -> dict[str, Any]:
    exact = _validate_document(document)
    field = _DOCUMENT_ID_FIELDS[exact["schema"]][0]
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact[field], exact["schema"], raw)


def _no_occurrences(_document: Mapping[str, Any]):
    return ()


def _occurrence(role: str, occurrence: str, reference: Mapping[str, Any]):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=_copy_exact(reference))


def _ring_complete_occurrences(document: Mapping[str, Any]):
    return (_occurrence(
        "campaign", "campaign", document["body"]["campaign"]),)


def _validity_occurrences(document: Mapping[str, Any]):
    body = document["body"]
    return (
        _occurrence("campaign", "campaign", body["campaign"]),
        *(
            _occurrence("ring_complete", "ring-%02d" % index, reference)
            for index, reference in enumerate(
                body["ring_complete_references"], 1)
        ),
    )


def _result_occurrences(document: Mapping[str, Any]):
    return (_occurrence("validity", "validity", document["body"]["validity"]),)


def _root_complete_occurrences(document: Mapping[str, Any]):
    body = document["body"]
    return (
        _occurrence("campaign", "campaign", body["campaign"]),
        _occurrence("validity", "validity", body["validity"]),
        _occurrence("result", "result", body["result"]),
        *(
            _occurrence("ring_complete", "ring-%02d" % index, reference)
            for index, reference in enumerate(
                body["ring_complete_references"], 1)
        ),
    )


def _profile(schema, rules, extractor):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank4-ring-resume-content-address@candidate-v2"),
        dependency_extraction_profile=(
            "rank4-ring-resume-closed-dependencies@candidate-v2"
            if rules else "no-dependencies@v1"),
        dependency_rules=rules,
        validator=_loads_document,
        dependency_extractor=extractor)


@functools.lru_cache(maxsize=1)
def _archive_registry():
    return CLOSURE.compile_candidate_profile_registry((
        _profile(CAMPAIGN_SCHEMA, (), _no_occurrences),
        _profile(
            RING_COMPLETE_SCHEMA, (("campaign", (CAMPAIGN_SCHEMA,)),),
            _ring_complete_occurrences),
        _profile(
            VALIDITY_SCHEMA,
            (("campaign", (CAMPAIGN_SCHEMA,)),
             ("ring_complete", (RING_COMPLETE_SCHEMA,))),
            _validity_occurrences),
        _profile(
            RESULT_SCHEMA, (("validity", (VALIDITY_SCHEMA,)),),
            _result_occurrences),
        _profile(
            ROOT_COMPLETE_SCHEMA,
            (("campaign", (CAMPAIGN_SCHEMA,)),
             ("result", (RESULT_SCHEMA,)),
             ("ring_complete", (RING_COMPLETE_SCHEMA,)),
             ("validity", (VALIDITY_SCHEMA,))),
            _root_complete_occurrences),
    ))


def _publish_archive(
        document: Mapping[str, Any], directory: Path,
        dependencies: tuple[Mapping[str, Any], ...] = ()) -> dict[str, Any]:
    root = _validate_document(document)
    rows = (root, *(_validate_document(row) for row in dependencies))
    assignments = []
    for row in rows:
        raw = CI.canonical_bytes(row)
        assignments.append((_document_reference(row), raw))
    registry = _archive_registry()
    resolved, _canonical = CLOSURE.build_and_resolve_closure(
        (_document_reference(root),), assignments, registry)
    try:
        result = ARCHIVE.open_archive_session(registry).archive(
            resolved, os.fspath(directory))
    except (OSError, CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            ARCHIVE.DurableArchiveRejected) as exc:
        raise BoundedRank4RingResumeUnavailable(
            "rank4 ring-resume closed archive could not publish") from exc
    if result["root_publication"] not in {"PUBLISHED", "IDEMPOTENT"}:
        raise BoundedRank4RingResumeRejected(
            "rank4 ring-resume archive did not publish its root last")
    return root


def _strict_archive_manifest(directory: Path) -> tuple[str, bytes]:
    try:
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError("archive is not a real directory")
        if set(os.listdir(directory)) != {"objects", "roots"}:
            raise ValueError("archive layout has extra or missing entries")
        objects = directory / "objects"
        roots = directory / "roots"
        if any(path.is_symlink() or not path.is_dir()
               for path in (objects, roots)):
            raise ValueError("archive denominator is not a real directory")
        names = os.listdir(roots)
        if len(names) != 1:
            raise ValueError("archive does not contain exactly one root")
        root_path = roots / names[0]
        metadata = os.lstat(root_path)
        if not stat.S_ISREG(metadata.st_mode):
            raise ValueError("archive root is not a regular file")
        raw = root_path.read_bytes()
        manifest = CLOSURE.loads_exact_closure_manifest(raw)
        return manifest["manifest_id"], raw
    except (OSError, KeyError, TypeError, ValueError,
            CLOSURE.ArtifactClosureRejected) as exc:
        raise BoundedRank4RingResumeRejected(
            "rank4 ring-resume archive root is malformed") from exc


def _load_archive(directory: Path) -> dict[str, Any]:
    manifest_id, _manifest_raw = _strict_archive_manifest(directory)
    try:
        closure = ARCHIVE.open_archive_session(_archive_registry()).load(
            os.fspath(directory), manifest_id)
        if len(closure.root_ids) != 1:
            raise ValueError("archive root cardinality changed")
        raw = closure.artifact_bytes(closure.root_ids[0])
        document = _loads_document(raw)
        if closure.artifact_reference(
                closure.root_ids[0]) != _document_reference(document):
            raise ValueError("archive root reference changed")
        return document
    except (OSError, TypeError, ValueError,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            ARCHIVE.DurableArchiveRejected) as exc:
        raise BoundedRank4RingResumeRejected(
            "rank4 ring-resume closed archive did not deeply reopen") from exc


def _ring_units(cohort: Mapping[str, Any]) -> list[dict[str, Any]]:
    try:
        rings = cohort["rings"]
        units = [{
            "cohort_ordinal": row["cohort_ordinal"],
            "ring_id": row["ring_id"],
            "input_reference": _copy_exact(row["input_reference"]),
        } for row in rings]
    except (KeyError, TypeError) as exc:
        raise BoundedRank4RingResumeRejected(
            "rank4 resume cohort is malformed") from exc
    if (
            len(units) != 10 or
            [row["ring_id"] for row in units] != list(RANK4.cohort_ids) or
            [row["cohort_ordinal"] for row in units] != list(range(1, 11))):
        raise BoundedRank4RingResumeRejected(
            "rank4 resume did not predeclare the exact ten natural rings")
    return units


def build_campaign(
        cohort: Mapping[str, Any], bindings: Mapping[str, Any]) -> dict[str, Any]:
    _require_production_callpoints()
    body = {
        "authority": (
            "operational_same_campaign_rank4_ring_checkpoint_plan_no_"
            "scientific_or_lifecycle_authority"),
        "cohort": _copy_exact(cohort),
        "ring_units": _ring_units(cohort),
        "bindings": _copy_exact(bindings),
        "resume_scope": (
            "complete_ring_producer_closure_only_incomplete_ring_recomputed_"
            "final_outputs_never_resumed"),
        "scientific_authority": False,
        "execution_authority": False,
        "identity_authority": False,
        "result_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return _mint(CAMPAIGN_SCHEMA, body)


def _ring_complete_document(
        campaign: Mapping[str, Any], ring: Mapping[str, Any],
        proposer_session_binding: Mapping[str, Any],
        ring_run: Mapping[str, Any], attempt_files: list[dict[str, Any]]
        ) -> dict[str, Any]:
    body = {
        "authority": (
            "operational_complete_rank4_ring_producer_archive_checkpoint_no_"
            "identity_or_lifecycle_authority"),
        "campaign": _document_reference(campaign),
        "ring_unit": {
            "cohort_ordinal": ring["cohort_ordinal"],
            "ring_id": ring["ring_id"],
            "input_reference": _copy_exact(ring["input_reference"]),
        },
        "proposer_session_binding": _copy_exact(proposer_session_binding),
        "ring_run": _copy_exact(ring_run),
        "attempt_files": _copy_exact(attempt_files),
        "all_proved_f_parents_opened": True,
        "all_normal_return_batches_locally_verified_in_full": True,
        "producer_closure_complete": True,
        "identity_phase_started": False,
        "scientific_authority": False,
        "execution_authority": False,
        "identity_authority": False,
        "result_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return _mint(RING_COMPLETE_SCHEMA, body)


def _inventory_tree(root: Path) -> list[dict[str, Any]]:
    try:
        if root.is_symlink() or not root.is_dir():
            raise ValueError("attempt tree is not a real directory")
        rows = []
        for current, directories, files in os.walk(root, followlinks=False):
            current_path = Path(current)
            # Operational progress and worker-exit observations are retained
            # in the prior site for diagnosis, but they never enter a reusable
            # producer closure, its identity, or its imported bytes.
            directories[:] = sorted(
                name for name in directories if name != "operational")
            for name in directories:
                path = current_path / name
                if path.is_symlink() or not path.is_dir():
                    raise ValueError("attempt tree contains a linked directory")
            for name in files:
                path = current_path / name
                metadata = os.lstat(path)
                if not stat.S_ISREG(metadata.st_mode):
                    raise ValueError("attempt tree contains a non-regular file")
                raw = path.read_bytes()
                relative = path.relative_to(root).as_posix()
                if relative.startswith("../") or relative.startswith("/"):
                    raise ValueError("attempt file escaped its denominator")
                rows.append({
                    "relative_path": relative,
                    "byte_count": len(raw),
                    "sha256": _sha256(raw),
                })
        rows.sort(key=lambda row: row["relative_path"])
        if not rows or len({row["relative_path"] for row in rows}) != len(rows):
            raise ValueError("attempt tree is empty or repeated")
        return rows
    except (OSError, ValueError) as exc:
        raise BoundedRank4RingResumeRejected(
            "rank4 ring attempt inventory is malformed") from exc


def _read_bound_file(path: Path, expected: Mapping[str, Any]) -> bytes:
    try:
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(path, flags)
        with os.fdopen(descriptor, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise BoundedRank4RingResumeRejected(
            "bound attempt file could not be read") from exc
    if (len(raw) != expected["byte_count"] or
            _sha256(raw) != expected["sha256"]):
        raise BoundedRank4RingResumeRejected(
            "bound attempt file changed during import")
    return raw


def _copy_inventory(source: Path, destination: Path, inventory) -> None:
    try:
        ARCHIVE._ensure_directory(os.fspath(destination))
        for row in inventory:
            relative = row["relative_path"]
            if (not isinstance(relative, str) or not relative or
                    relative.startswith("/") or ".." in Path(relative).parts):
                raise ValueError("unsafe attempt inventory path")
            source_path = source / relative
            destination_path = destination / relative
            ARCHIVE._ensure_directory(os.fspath(destination_path.parent))
            raw = _read_bound_file(source_path, row)
            ARCHIVE._write_new_fsynced(os.fspath(destination_path), raw)
        for current, _directories, _files in os.walk(
                destination, topdown=False, followlinks=False):
            ARCHIVE._fsync_directory(current)
    except (OSError, KeyError, TypeError, ValueError,
            ARCHIVE.DurableArchiveRejected) as exc:
        raise BoundedRank4RingResumeUnavailable(
            "complete rank4 ring could not be imported content-bound") from exc
    if _inventory_tree(destination) != list(inventory):
        raise BoundedRank4RingResumeRejected(
            "imported rank4 ring attempt inventory changed")


def _require_fresh_output(output: Path) -> Path:
    output = Path(os.path.abspath(os.fspath(output)))
    parent = output.parent
    if output.exists() or output.is_symlink():
        raise BoundedRank4RingResumeRejected(
            "rank4 resume output must be a fresh path")
    if parent.is_symlink() or not parent.is_dir():
        raise BoundedRank4RingResumeRejected(
            "rank4 resume output parent is not a real directory")
    try:
        os.mkdir(output)
        ARCHIVE._fsync_directory(os.fspath(parent))
        ARCHIVE._ensure_directory(os.fspath(output / RINGS_DIRECTORY))
    except (OSError, ARCHIVE.DurableArchiveRejected) as exc:
        raise BoundedRank4RingResumeUnavailable(
            "rank4 resume fresh output could not be initialized") from exc
    return output


def _commonpath_contains(parent: Path, child: Path) -> bool:
    try:
        return os.path.commonpath(
            [os.fspath(parent), os.fspath(child)]) == os.fspath(parent)
    except ValueError:
        return False


def _guard_production_paths(output, prior, repo, environment):
    try:
        repo_path = Path(repo).resolve(strict=True)
        direct_output = Path(os.path.abspath(os.fspath(output)))
        output_path = direct_output.parent.resolve(strict=True) / direct_output.name
        depot = Path(environment["JULIA_DEPOT_PATH"]).resolve(strict=True)
        if direct_output != output_path:
            raise ValueError("output traverses a symlink")
        if _commonpath_contains(repo_path, output_path):
            raise ValueError("output enters the scientific source repository")
        if (
                _commonpath_contains(depot, output_path) or
                _commonpath_contains(output_path, depot)):
            raise ValueError("output and Julia depot overlap")
        if prior is not None:
            direct_prior = Path(os.path.abspath(os.fspath(prior)))
            prior_path = direct_prior.resolve(strict=True)
            if (
                    direct_prior != prior_path or prior_path.is_symlink() or
                    not prior_path.is_dir() or
                    _commonpath_contains(repo_path, prior_path) or
                    _commonpath_contains(prior_path, output_path) or
                    _commonpath_contains(output_path, prior_path) or
                    _commonpath_contains(depot, prior_path) or
                    _commonpath_contains(prior_path, depot)):
                raise ValueError("prior/output/repo/depot are not disjoint")
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise BoundedRank4RingResumeRejected(
            "rank4 resume output/prior must be external and disjoint") from exc


def _validate_complete_join(
        complete: Mapping[str, Any], campaign: Mapping[str, Any],
        ring: Mapping[str, Any], ring_path: Path) -> None:
    document = _validate_document(complete)
    body = document["body"]
    unit = body["ring_unit"]
    expected_unit = {
        "cohort_ordinal": ring["cohort_ordinal"],
        "ring_id": ring["ring_id"],
        "input_reference": _copy_exact(ring["input_reference"]),
    }
    if (
            document["schema"] != RING_COMPLETE_SCHEMA or
            body["campaign"] != _document_reference(campaign) or
            unit != expected_unit or
            body["ring_run"].get("ring_id") != ring["ring_id"] or
            body["ring_run"].get("cohort_ordinal") !=
                ring["cohort_ordinal"] or
            body["ring_run"].get("fusion_request_ordinal") != 1 or
            _inventory_tree(ring_path / ATTEMPTS_DIRECTORY) !=
                body["attempt_files"]):
        raise BoundedRank4RingResumeRejected(
            "rank4 COMPLETE ring changed its campaign/ring/archive join")


def _scan_prior(
        prior: Path, campaign: Mapping[str, Any], adapter: Any
        ) -> dict[str, tuple[Path, dict[str, Any]]]:
    prior = Path(os.path.abspath(os.fspath(prior)))
    try:
        if prior.is_symlink() or not prior.is_dir():
            raise ValueError("prior is not a real directory")
        names = set(os.listdir(prior))
    except (OSError, ValueError) as exc:
        raise BoundedRank4RingResumeIncompatible(
            "RESUME_INCOMPATIBLE: prior rank4 campaign is unavailable") from exc
    if names.intersection(_FINAL_NAMES):
        raise BoundedRank4RingResumeIncompatible(
            "RESUME_INCOMPATIBLE: prior campaign entered final publication")
    allowed = {CAMPAIGN_DIRECTORY, RINGS_DIRECTORY, VALIDITY_FILE}
    if (
            not {CAMPAIGN_DIRECTORY, RINGS_DIRECTORY}.issubset(names) or
            not names.issubset(allowed)):
        raise BoundedRank4RingResumeIncompatible(
            "RESUME_INCOMPATIBLE: prior root topology changed")
    try:
        prior_campaign = _load_archive(prior / CAMPAIGN_DIRECTORY)
        if prior_campaign != campaign:
            raise BoundedRank4RingResumeIncompatible(
                "RESUME_INCOMPATIBLE: scientific/source/runtime/schema drift")
        rings_root = prior / RINGS_DIRECTORY
        if rings_root.is_symlink() or not rings_root.is_dir():
            raise ValueError("prior ring denominator is not real")
        ring_names = set(os.listdir(rings_root))
        expected = set(RANK4.cohort_ids)
        if not ring_names.issubset(expected):
            raise ValueError("prior contains an unplanned ring")
        by_id = {row["ring_id"]: row for row in campaign["body"]["cohort"]["rings"]}
        completed = {}
        for ring_id in sorted(ring_names):
            ring_path = rings_root / ring_id
            if ring_path.is_symlink() or not ring_path.is_dir():
                raise ValueError("prior ring is not a real directory")
            complete_path = ring_path / RING_COMPLETE_DIRECTORY
            if not os.path.lexists(complete_path):
                continue
            complete = _load_archive(complete_path)
            _validate_complete_join(
                complete, campaign, by_id[ring_id], ring_path)
            adapter.validate_ring(
                ring_path, complete, campaign, by_id[ring_id])
            completed[ring_id] = (ring_path, complete)
        return completed
    except BoundedRank4RingResumeIncompatible:
        raise
    except Exception as exc:
        raise BoundedRank4RingResumeIncompatible(
            "RESUME_INCOMPATIBLE: prior COMPLETE ring failed deep reopen") from exc


def _validity_document(
        campaign, completes, ring_runs, live_survivors):
    body = {
        "authority": (
            "complete_rank4_ring_closures_freshly_reverified_exact_f_r_"
            "occurrence_validity_no_identity_or_lifecycle_authority"),
        "campaign": _document_reference(campaign),
        "cohort": _copy_exact(campaign["body"]["cohort"]),
        "ring_complete_references": [
            _document_reference(row) for row in completes],
        "ring_runs": _copy_exact(ring_runs),
        "survivor_locators": [
            _copy_exact(row[0]) for row in live_survivors],
        "all_complete_rings_deep_reopened": True,
        "all_c4_c5_reexecuted_after_reopen": True,
        "all_replayed_receipts_equal_gate_receipts": True,
        "identity_phase_started": False,
        "scientific_authority": False,
        "execution_authority": False,
        "identity_authority": False,
        "result_authority": False,
        "standalone_durable_validity_authority": False,
        "own_canon_authority": False,
        "novelty_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return _mint(VALIDITY_SCHEMA, body)


def _result_document(validity, identities):
    locators = validity["body"]["survivor_locators"]
    if len(identities) != len(locators):
        raise BoundedRank4RingResumeRejected(
            "SP2 identity count differs from exact survivor occurrences")
    body = {
        "authority": (
            "rank4_atomic_sp2_occurrence_result_no_own_canon_novelty_"
            "admission_release_or_product_authority"),
        "validity": _document_reference(validity),
        "outcome": (
            "EXACT_IDENTITY_OCCURRENCES_ESTABLISHED" if identities else
            "NO_PROVED_R_OCCURRENCE_RETAINED"),
        "identity_occurrences": [{
            "survivor_locator": _copy_exact(locator),
            "survivor_identity_result": _copy_exact(identity),
            "own_canon_status": "PENDING_NOT_EVALUATED",
        } for locator, identity in zip(locators, identities)],
        "sp2_batch_execution_count": 1,
        "all_occurrences_retained": True,
        "scientific_authority": False,
        "execution_authority": False,
        "identity_authority": False,
        "result_authority": False,
        "standalone_durable_identity_authority": False,
        "own_canon_authority": False,
        "novelty_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return _mint(RESULT_SCHEMA, body)


def _root_complete_document(
        campaign, completes, validity, result, reused_ring_ids):
    body = {
        "authority": (
            "operational_rank4_campaign_completion_marker_no_scientific_or_"
            "lifecycle_authority"),
        "campaign": _document_reference(campaign),
        "ring_complete_references": [
            _document_reference(row) for row in completes],
        "validity": _document_reference(validity),
        "result": _document_reference(result),
        "operational_resume": {
            "mode": (
                "SAME_CAMPAIGN_RESUME" if reused_ring_ids else "FRESH"),
            "reused_ring_ids": list(reused_ring_ids),
        },
        "scientific_authority": False,
        "execution_authority": False,
        "identity_authority": False,
        "result_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return _mint(ROOT_COMPLETE_SCHEMA, body)


def _write_exact_document(path: Path, document: Mapping[str, Any]) -> None:
    raw = CI.canonical_bytes(_validate_document(document))
    try:
        ARCHIVE._write_new_fsynced(os.fspath(path), raw)
        ARCHIVE._fsync_directory(os.fspath(path.parent))
        reopened = path.read_bytes()
    except OSError as exc:
        raise BoundedRank4RingResumeUnavailable(
            "rank4 final document could not be persisted") from exc
    if reopened != raw or _loads_document(reopened) != document:
        raise BoundedRank4RingResumeRejected(
            "rank4 final document changed at persistence")


def _execute_prepublication(
        *, campaign: Mapping[str, Any], environment: Mapping[str, str],
        output: str | Path, prior: str | Path | None,
        adapter: Any) -> dict[str, Any]:
    campaign = _validate_document(campaign)
    if campaign["schema"] != CAMPAIGN_SCHEMA:
        raise BoundedRank4RingResumeRejected(
            "rank4 resume lacks its exact campaign plan")
    rings = campaign["body"]["cohort"]["rings"]
    if campaign["body"]["ring_units"] != _ring_units(
            campaign["body"]["cohort"]):
        raise BoundedRank4RingResumeRejected(
            "rank4 campaign ring plan differs from its exact cohort")
    adapter.guard_paths(output, prior, environment)
    completed = (
        {} if prior is None else
        _scan_prior(Path(prior), campaign, adapter))
    output_path = _require_fresh_output(Path(output))
    _publish_archive(campaign, output_path / CAMPAIGN_DIRECTORY)

    complete_rows = []
    ring_paths = []
    reused = []
    for ring in rings:
        ring_id = ring["ring_id"]
        destination = output_path / RINGS_DIRECTORY / ring_id
        if ring_id in completed:
            source, complete = completed[ring_id]
            ARCHIVE._ensure_directory(os.fspath(destination))
            _copy_inventory(
                source / ATTEMPTS_DIRECTORY,
                destination / ATTEMPTS_DIRECTORY,
                complete["body"]["attempt_files"])
            adapter.validate_ring(destination, complete, campaign, ring)
            _publish_archive(
                complete, destination / RING_COMPLETE_DIRECTORY,
                (campaign,))
            reused.append(ring_id)
        else:
            ARCHIVE._ensure_directory(os.fspath(destination))
            ARCHIVE._ensure_directory(os.fspath(
                destination / ATTEMPTS_DIRECTORY))
            ring_run, session_binding = adapter.run_ring(
                destination, campaign, ring, environment)
            inventory = _inventory_tree(
                destination / ATTEMPTS_DIRECTORY)
            complete = _ring_complete_document(
                campaign, ring, session_binding, ring_run, inventory)
            adapter.validate_ring(destination, complete, campaign, ring)
            # The closed manifest root appears only after all producer
            # objects and the complete checkpoint object are durable.
            _publish_archive(
                complete, destination / RING_COMPLETE_DIRECTORY,
                (campaign,))
        reopened = _load_archive(destination / RING_COMPLETE_DIRECTORY)
        if reopened != complete:
            raise BoundedRank4RingResumeRejected(
                "rank4 COMPLETE ring changed after publication")
        complete_rows.append(complete)
        ring_paths.append(destination)
    adapter.finish_production()
    ring_runs, live_survivors = adapter.reverify_all(
        ring_paths, complete_rows, campaign, environment)
    if ring_runs != [row["body"]["ring_run"] for row in complete_rows]:
        raise BoundedRank4RingResumeRejected(
            "fresh C4/C5 replay changed a COMPLETE ring receipt")
    adapter.check_current(campaign, environment)
    return {
        "campaign": campaign,
        "complete_rows": complete_rows,
        "ring_paths": ring_paths,
        "ring_runs": ring_runs,
        "live_survivors": live_survivors,
        "output_path": output_path,
        "reused_ring_ids": list(reused),
    }


def _run_prepared(
        *, campaign: Mapping[str, Any], environment: Mapping[str, str],
        output: str | Path, prior: str | Path | None,
        adapter: Any) -> dict[str, Any]:
    """Exercise resume, stopping before final validity/result/root publish."""
    if type(adapter) is _ProductionAdapter:
        raise BoundedRank4RingResumeRejected(
            "production adapter is reserved for the sealed public run")
    try:
        state = _execute_prepublication(
            campaign=campaign, environment=environment, output=output,
            prior=prior, adapter=adapter)
        projection = {
            "campaign": _document_reference(state["campaign"]),
            "ring_complete_references": [
                _document_reference(row) for row in state["complete_rows"]],
            "ring_runs": _copy_exact(state["ring_runs"]),
            "survivor_locators": [
                _copy_exact(row[0]) for row in state["live_survivors"]],
        }
        return {
            "schema": (
                "causal-discovery-bounded-rank4-ring-operational-"
                "observation@v2-in-memory"),
            "prepublication_projection_sha256": _sha256(
                CI.canonical_bytes(projection)),
            "reused_ring_ids": state["reused_ring_ids"],
            "ring_count": len(state["ring_runs"]),
            "survivor_count": len(state["live_survivors"]),
            "final_scientific_publication_performed": False,
            "scientific_authority": False,
            "execution_authority": False,
            "identity_authority": False,
            "result_authority": False,
        }
    finally:
        adapter.close()


class _ProductionAdapter:
    """Thin adapter over existing attempts, deep reopen, C4/C5, and SP2."""

    def __init__(self, *, repo, expected_commit):
        self._gate_verifier = None
        self._repo = repo
        self._expected_commit = expected_commit

    def _gate(self, environment):
        if self._gate_verifier is None:
            self._gate_verifier = COHORT._PRODUCTION_VERIFIER_SESSION(
                environment=environment)
        return self._gate_verifier

    def guard_paths(self, output, prior, environment):
        _guard_production_paths(
            output, prior, self._repo, environment)

    def after_validity(self, _output_path, _validity):
        pass

    def run_ring(self, destination, campaign, ring, environment):
        digest = campaign["campaign_id"].rsplit("-", 1)[-1][:16]
        proposer = None
        try:
            proposer = COHORT._PRODUCTION_PROPOSER_SESSION(
                session_nonce=(
                    "rank4-ring-v2-%s-%s" % (digest, ring["ring_id"].lower())),
                environment=environment)
            binding = RANK4._session_binding(proposer)
            rows, _live = RANK4._search_phase(
                {"rings": [_copy_exact(ring)]},
                base_directory=os.fspath(destination / ATTEMPTS_DIRECTORY),
                environment=environment, proposer=proposer,
                verifier=self._gate(environment))
            if len(rows) != 1:
                raise BoundedRank4RingResumeRejected(
                    "one ring execution did not yield one ring closure")
            return rows[0], binding
        finally:
            if proposer is not None:
                proposer.close()

    def validate_ring(self, ring_path, complete, campaign, ring):
        _validate_complete_join(complete, campaign, ring, ring_path)
        body = complete["body"]
        run = body["ring_run"]
        base = os.fspath(ring_path / ATTEMPTS_DIRECTORY)
        session = body["proposer_session_binding"]
        try:
            fusion_rows = COHORT._PRODUCTION_VALIDATE_ATTEMPT_SUMMARY(
                run["fusion_attempt"], "fusion")
            RANK4._validate_archive_state(
                run["fusion_attempt"], "fusion", base, 1, session,
                [ring["input_reference"]])
            proved = [
                index for index, row in enumerate(fusion_rows, 1)
                if row["receipt"]["body"]["outcome"] == "PROVED"]
            if [row["parent_verification_ordinal"]
                    for row in run["braiding_attempts"]] != proved:
                raise ValueError("not every proved F parent was opened")
            expected_ordinal = 2
            for row in run["braiding_attempts"]:
                if row["request_ordinal"] != expected_ordinal:
                    raise ValueError("ring-local request ordinal changed")
                parent = COHORT._PRODUCTION_VALIDATE_PARENT_JOIN(
                    row, run["fusion_attempt"], fusion_rows)
                state = RANK4._validate_archive_state(
                    row["attempt"], "braiding", base, expected_ordinal,
                    session)
                if state["intent"]["body"]["input_artifacts"] != [
                        row["parent_proposal_reference"],
                        CONTRACT.document_reference(parent["receipt"])]:
                    raise ValueError("R request changed its F parent")
                expected_ordinal += 1
        except Exception as exc:
            raise BoundedRank4RingResumeRejected(
                "rank4 COMPLETE ring attempt archives failed deep reopen") from exc

    def finish_production(self):
        if self._gate_verifier is not None:
            verifier = self._gate_verifier
            self._gate_verifier = None
            verifier.close()

    def reverify_all(self, ring_paths, completes, campaign, environment):
        verifier = COHORT._PRODUCTION_VERIFIER_SESSION(
            environment=environment)
        ring_runs = []
        live = []
        try:
            for ring_path, complete, ring in zip(
                    ring_paths, completes, campaign["body"]["cohort"]["rings"]):
                stored = complete["body"]["ring_run"]
                base = os.fspath(ring_path / ATTEMPTS_DIRECTORY)
                fusion = COHORT.ATTEMPT.load_completed_attempt(
                    base, stored["fusion_attempt"]["attempt_id"],
                    stored["fusion_attempt"]["terminal_manifest_id"])
                parents = tuple(fusion.verify_many(
                    environment=environment, verifier_session=verifier))
                _raws, fusion_summary = (
                    COHORT._PRODUCTION_ATTEMPT_SUMMARY(
                        fusion, parents, "fusion"))
                if fusion_summary != stored["fusion_attempt"]:
                    raise BoundedRank4RingResumeRejected(
                        "fresh C4 receipt differs from COMPLETE ring gate")
                child_summaries = []
                for braiding_ordinal, row in enumerate(
                        stored["braiding_attempts"], 1):
                    parent = parents[row["parent_verification_ordinal"] - 1]
                    child_attempt = COHORT.ATTEMPT.load_completed_attempt(
                        base, row["attempt"]["attempt_id"],
                        row["attempt"]["terminal_manifest_id"])
                    children = tuple(child_attempt.verify_many(
                        parent_verification=parent, environment=environment,
                        verifier_session=verifier))
                    _raws, child_summary = (
                        COHORT._PRODUCTION_ATTEMPT_SUMMARY(
                            child_attempt, children, "braiding"))
                    if child_summary != row["attempt"]:
                        raise BoundedRank4RingResumeRejected(
                            "fresh C5 receipt differs from COMPLETE ring gate")
                    exact_row = _copy_exact(row)
                    exact_row["attempt"] = child_summary
                    child_summaries.append(exact_row)
                    for child_ordinal, (child, child_row) in enumerate(
                            zip(children, child_summary["verification_rows"]), 1):
                        if child_row["receipt"]["body"]["outcome"] != "PROVED":
                            continue
                        parent_row = fusion_summary["verification_rows"][
                            row["parent_verification_ordinal"] - 1]
                        locator = RANK4._survivor_locator(
                            ring, row["parent_verification_ordinal"],
                            braiding_ordinal, child_ordinal, parent_row,
                            child_row, len(live) + 1)
                        live.append((locator, parent, child))
                replayed = _copy_exact(stored)
                replayed["fusion_attempt"] = fusion_summary
                replayed["braiding_attempts"] = child_summaries
                if replayed != stored:
                    raise BoundedRank4RingResumeRejected(
                        "fresh verifier replay changed the exact ring run")
                ring_runs.append(replayed)
        finally:
            verifier.close()
        return ring_runs, live

    def run_sp2(self, validity, live_survivors, environment):
        return RANK4._identity_phase(
            validity, live_survivors, environment=environment)

    def check_current(self, campaign, environment):
        _require_clean_exact_commit(self._repo, self._expected_commit)
        if _production_bindings(
                self._repo, environment, self._expected_commit) != (
                campaign["body"]["bindings"]):
            raise BoundedRank4RingResumeIncompatible(
                "RESUME_INCOMPATIBLE: source/runtime binding drifted in-run")

    def close(self):
        self.finish_production()


def _file_bindings(repo: str, relatives) -> list[dict[str, Any]]:
    rows = []
    for relative in sorted(set(relatives)):
        try:
            raw = Path(repo, relative).read_bytes()
        except OSError as exc:
            raise BoundedRank4RingResumeUnavailable(
                "rank4 resume implementation source is unavailable") from exc
        rows.append({
            "relative_path": relative,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return rows


def _runtime_reference(document):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["attestation_id"], RUNTIME.SCHEMA, raw)


def _production_bindings(
        repo: str, environment: Mapping[str, str], expected_commit: str):
    proposer = COHORT.PROPOSER_CAMPAIGN
    verifier = COHORT.LOCAL_CAMPAIGN
    _sources, proposer_rows, proposer_digest = proposer._snapshot_sources()
    (_implementation, _implementation_raw, implementation_reference,
     verifier_components, _verifier_sources) = verifier._implementation_snapshot()
    runtime_contexts = (
        "first_positive_solver_process",
        verifier.LOCAL.PRIMARY_CONTEXT,
        verifier.LOCAL.CHILD_CONTEXT,
    )
    runtimes = []
    for context in runtime_contexts:
        try:
            observed = RUNTIME.observe(
                environment, observation_context=context,
                operational_timeout_seconds=None, repo=repo)
        except (OSError, ValueError) as exc:
            raise BoundedRank4RingResumeUnavailable(
                "rank4 resume exact runtime could not be attested") from exc
        runtimes.append(_runtime_reference(observed))
    implementation_files = _file_bindings(repo, (
        _MODULE_RELATIVE, _SCHEMA_RELATIVE,
        "prototype/causal_discovery_bounded_multi_n_runner_core.py",
        "prototype/schemas/causal_discovery_bounded_rank4_manifest_v1_candidate.schema.json",
        "prototype/category_l0_canon.py",
        "prototype/schemas/causal_discovery_bounded_rank4_runner_v1_candidate.schema.json",
        "prototype/solver_verifier_causal_category_attempt.py",
        "prototype/solver_verifier_causal_survivor_identity.py",
    ))
    return {
        "repository_commit": expected_commit,
        "implementation_files": implementation_files,
        "proposer_snapshot_sha256": proposer_digest,
        "proposer_components": [{
            "relative_path": relative,
            "byte_count": byte_count,
            "sha256": digest,
        } for relative, byte_count, digest in proposer_rows],
        "verifier_implementation": implementation_reference,
        "verifier_components": list(verifier_components),
        "runtime_contracts": runtimes,
        "source_mode": "source_blind_discovery",
    }


def _require_clean_exact_commit(repo: str, expected_commit: str) -> str:
    if (
            not isinstance(expected_commit, str) or
            not re.fullmatch(r"[0-9a-f]{40}", expected_commit)):
        raise BoundedRank4RingResumeRejected(
            "rank4 resume requires one exact lowercase commit")
    try:
        head = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"], cwd=repo,
            check=True, capture_output=True, text=True).stdout.strip()
        symbolic = subprocess.run(
            ["git", "symbolic-ref", "-q", "HEAD"], cwd=repo,
            check=False, capture_output=True, text=True)
        dirty = subprocess.run(
            ["git", "status", "--porcelain=v1", "--untracked-files=all"],
            cwd=repo, check=True, capture_output=True, text=True).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise BoundedRank4RingResumeUnavailable(
            "rank4 resume git identity is unavailable") from exc
    if head != expected_commit or symbolic.returncode == 0 or dirty:
        raise BoundedRank4RingResumeRejected(
            "rank4 resume requires the clean detached expected commit")
    return head


def _source_blind_runtime_environment(environment, repo):
    base = dict(os.environ if environment is None else environment)
    julia_requested = base.get("JULIA_BIN", "").strip()
    depot_requested = base.get("JULIA_DEPOT_PATH", "").strip()
    if (
            not julia_requested or not depot_requested or
            os.pathsep in depot_requested):
        raise BoundedRank4RingResumeRejected(
            "rank4 resume requires JULIA_BIN and one exact Julia depot")
    resolved_julia = shutil.which(julia_requested, path=base.get("PATH"))
    depot_direct = os.path.abspath(depot_requested)
    depot = os.path.realpath(depot_direct)
    project = os.path.realpath(os.path.join(repo, "prototype", "jl"))
    if (
            resolved_julia is None or not os.access(resolved_julia, os.X_OK) or
            depot_direct != depot or os.path.islink(depot_requested) or
            not os.path.isdir(depot) or
            not os.path.isdir(project) or os.path.islink(project)):
        raise BoundedRank4RingResumeRejected(
            "rank4 resume exact Julia runtime/depot/project is unavailable")
    # Scrub the full source/theory surface first.  Only this fixed operational
    # allowlist is then reinstalled; no external DB or scientific-control
    # input can ride back in with a runtime variable.
    clean = RANK4._source_blind_environment(base)
    for key in tuple(clean):
        if key.startswith("JULIA_") or key in {
                "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
                "MKL_NUM_THREADS"}:
            clean.pop(key, None)
    clean.update({
        "JULIA_BIN": os.path.realpath(resolved_julia),
        "JULIA_VERIFY_PROJECT": project,
        "JULIA_PROJECT": project,
        "JULIA_DEPOT_PATH": depot,
        "JULIA_LOAD_PATH": "@:@stdlib",
        "JULIA_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1",
        "OMP_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "JULIA_PKG_OFFLINE": "true",
    })
    forbidden = set(
        COHORT.DISCOVERY_CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {"KB_DIR"}
    if forbidden.intersection(clean):
        raise BoundedRank4RingResumeRejected(
            "rank4 resume source-blind runtime retained a forbidden source")
    return clean


def prepare(*, expected_commit, repo=COHORT.REPO, environment=None):
    _require_production_callpoints()
    root = RANK4._require_repository(repo)
    _require_clean_exact_commit(root, expected_commit)
    clean = _source_blind_runtime_environment(environment, root)
    RANK4._require_julia_project(clean, root)
    cohort = RANK4.load_cohort(root)
    bindings = _production_bindings(root, clean, expected_commit)
    return {
        "campaign": build_campaign(cohort, bindings),
        "environment": clean,
    }


def run(
        *, output_dir, expected_commit, prior_dir=None, repo=COHORT.REPO,
        environment=None):
    raise BoundedRank4RingResumeRejected(
        "unsealed rank4 ring-resume run implementation is not callable")


def _seal_production_routes(build_impl, prepare_impl, run_impl):
    """Freeze public routes and their exact operational/scientific leaves."""
    adapter_methods = (
        _ProductionAdapter.guard_paths, _ProductionAdapter.after_validity,
        _ProductionAdapter.run_ring, _ProductionAdapter.validate_ring,
        _ProductionAdapter.finish_production, _ProductionAdapter.reverify_all,
        _ProductionAdapter.run_sp2, _ProductionAdapter.check_current,
        _ProductionAdapter.close, _ProductionAdapter._gate,
    )
    named_internal = (
        ("_BUILD_IMPL", build_impl), ("_PREPARE_IMPL", prepare_impl),
        ("_RUN_IMPL", run_impl),
        ("_sha256", _sha256), ("_copy_exact", _copy_exact),
        ("_schema_validator", _schema_validator),
        ("_document_id", _document_id), ("_mint", _mint),
        ("_validate_document", _validate_document),
        ("_loads_document", _loads_document),
        ("_document_reference", _document_reference),
        ("_no_occurrences", _no_occurrences),
        ("_occurrence", _occurrence),
        ("_ring_complete_occurrences", _ring_complete_occurrences),
        ("_validity_occurrences", _validity_occurrences),
        ("_result_occurrences", _result_occurrences),
        ("_root_complete_occurrences", _root_complete_occurrences),
        ("_profile", _profile), ("_archive_registry", _archive_registry),
        ("_strict_archive_manifest", _strict_archive_manifest),
        ("_ring_units", _ring_units),
        ("_execute_prepublication", _execute_prepublication),
        ("_run_prepared", _run_prepared),
        ("_publish_archive", _publish_archive),
        ("_load_archive", _load_archive),
        ("_ring_complete_document", _ring_complete_document),
        ("_validity_document", _validity_document),
        ("_result_document", _result_document),
        ("_root_complete_document", _root_complete_document),
        ("_inventory_tree", _inventory_tree),
        ("_read_bound_file", _read_bound_file),
        ("_copy_inventory", _copy_inventory),
        ("_require_fresh_output", _require_fresh_output),
        ("_commonpath_contains", _commonpath_contains),
        ("_guard_production_paths", _guard_production_paths),
        ("_validate_complete_join", _validate_complete_join),
        ("_scan_prior", _scan_prior),
        ("_write_exact_document", _write_exact_document),
        ("_file_bindings", _file_bindings),
        ("_runtime_reference", _runtime_reference),
        ("_production_bindings", _production_bindings),
        ("_require_clean_exact_commit", _require_clean_exact_commit),
        ("_source_blind_runtime_environment",
         _source_blind_runtime_environment),
    )
    internal_functions = tuple(
        expected for _name, expected in named_internal) + adapter_methods

    def function_contract(function):
        wrapped = getattr(function, "__wrapped__", None)
        return (
            function, getattr(function, "__code__", None),
            getattr(function, "__defaults__", None),
            None if getattr(function, "__kwdefaults__", None) is None else
            tuple(sorted(function.__kwdefaults__.items())),
            wrapped, getattr(wrapped, "__code__", None),
            getattr(wrapped, "__defaults__", None),
            None if getattr(wrapped, "__kwdefaults__", None) is None else
            tuple(sorted(wrapped.__kwdefaults__.items())),
        )

    def current_leaves():
        return (
            _ProductionAdapter.guard_paths, _ProductionAdapter.after_validity,
            _ProductionAdapter.run_ring, _ProductionAdapter.validate_ring,
            _ProductionAdapter.finish_production,
            _ProductionAdapter.reverify_all, _ProductionAdapter.run_sp2,
            _ProductionAdapter.check_current, _ProductionAdapter.close,
            _ProductionAdapter._gate,
            RANK4._require_production_callpoints, RANK4._require_repository,
            RANK4.load_cohort, RANK4._search_phase, RANK4._identity_phase,
            RANK4._validate_archive_state, RANK4._session_binding,
            RANK4._survivor_locator,
            COHORT._PRODUCTION_PROPOSER_SESSION,
            COHORT._PRODUCTION_VERIFIER_SESSION,
            COHORT.PROPOSER_CAMPAIGN._snapshot_sources,
            COHORT.LOCAL_CAMPAIGN._implementation_snapshot,
            COHORT.ATTEMPT.load_completed_attempt,
            COHORT._PRODUCTION_ATTEMPT_SUMMARY,
            COHORT._PRODUCTION_VALIDATE_ATTEMPT_SUMMARY,
            COHORT._PRODUCTION_VALIDATE_PARENT_JOIN,
            ARCHIVE.open_archive_session, ARCHIVE._write_new_fsynced,
            ARCHIVE._fsync_directory, ARCHIVE._ensure_directory,
            CLOSURE.build_and_resolve_closure,
            CLOSURE.loads_exact_closure_manifest,
            CLOSURE.compile_candidate_profile_registry,
            CLOSURE.DependencyOccurrence, CLOSURE.ArtifactProfile,
            CI.canonical_bytes, CI.loads_exact_json, RUNTIME.observe,
            CONTRACT.artifact_reference, CONTRACT.document_reference,
            jsonschema.Draft202012Validator, os.open, os.fdopen, os.lstat,
            os.listdir, os.mkdir, os.walk, os.fspath, os.path.abspath,
            os.path.realpath, os.path.commonpath, os.path.islink,
            os.path.isdir, os.access, subprocess.run, shutil.which,
            hashlib.sha256, re.fullmatch, stat.S_ISREG, Path.read_bytes,
            Path.resolve, Path.is_dir, Path.is_symlink, Path.relative_to,
        )

    expected_leaves = current_leaves()
    expected_contracts = tuple(
        function_contract(function) for function in internal_functions)
    canonical = CI.canonical_bytes
    expected_constants = canonical({
        "repo": _REPO, "here": _HERE, "schema_path": _SCHEMA_PATH,
        "schema_relative": _SCHEMA_RELATIVE,
        "module_relative": _MODULE_RELATIVE,
        "document_id_fields": _DOCUMENT_ID_FIELDS,
        "final_names": sorted(_FINAL_NAMES),
        "schemas": [CAMPAIGN_SCHEMA, RING_COMPLETE_SCHEMA, VALIDITY_SCHEMA,
                    RESULT_SCHEMA, ROOT_COMPLETE_SCHEMA],
        "topology": [CAMPAIGN_DIRECTORY, RINGS_DIRECTORY,
                     ATTEMPTS_DIRECTORY, RING_COMPLETE_DIRECTORY,
                     VALIDITY_FILE, RESULT_FILE, ROOT_COMPLETE_DIRECTORY],
    })
    sealed = {}
    rank4_guard = RANK4._require_production_callpoints

    def guard():
        if any(globals().get(name) is not expected
               for name, expected in named_internal):
            raise BoundedRank4RingResumeRejected(
                "rank4 ring-resume named internal binding changed")
        if current_leaves() != expected_leaves:
            raise BoundedRank4RingResumeRejected(
                "rank4 ring-resume external callpoint binding changed")
        current_contracts = tuple(
            function_contract(function) for function in internal_functions)
        if current_contracts != expected_contracts:
            raise BoundedRank4RingResumeRejected(
                "rank4 ring-resume internal/default binding changed")
        current_public_contracts = tuple(
            (function, function.__code__, function.__defaults__,
             None if function.__kwdefaults__ is None else
             tuple(sorted(function.__kwdefaults__.items())))
            for function in public_functions)
        if current_public_contracts != expected_public_contracts:
            raise BoundedRank4RingResumeRejected(
                "rank4 ring-resume public/default binding changed")
        current_constants = canonical({
            "repo": _REPO, "here": _HERE, "schema_path": _SCHEMA_PATH,
            "schema_relative": _SCHEMA_RELATIVE,
            "module_relative": _MODULE_RELATIVE,
            "document_id_fields": _DOCUMENT_ID_FIELDS,
            "final_names": sorted(_FINAL_NAMES),
            "schemas": [CAMPAIGN_SCHEMA, RING_COMPLETE_SCHEMA,
                        VALIDITY_SCHEMA, RESULT_SCHEMA, ROOT_COMPLETE_SCHEMA],
            "topology": [CAMPAIGN_DIRECTORY, RINGS_DIRECTORY,
                         ATTEMPTS_DIRECTORY, RING_COMPLETE_DIRECTORY,
                         VALIDITY_FILE, RESULT_FILE, ROOT_COMPLETE_DIRECTORY],
        })
        if current_constants != expected_constants or any((
                globals().get("_require_production_callpoints") is not guard,
                globals().get("build_campaign") is not sealed["build"],
                globals().get("prepare") is not sealed["prepare"],
                globals().get("run") is not sealed["run"],
                globals().get("_PRODUCTION_BUILD_CAMPAIGN") is not
                    sealed["build"],
                globals().get("_PRODUCTION_PREPARE") is not sealed["prepare"],
                globals().get("_PRODUCTION_RUN") is not sealed["run"],
                globals().get("_PRODUCTION_RUN_PREPARED") is not _run_prepared,
                globals().get("_PRODUCTION_ADAPTER") is not _ProductionAdapter,
                globals().get("_PRODUCTION_ADAPTER_AFTER_VALIDITY") is not
                    adapter_methods[1],
                globals().get("_PRODUCTION_ADAPTER_GATE") is not
                    adapter_methods[-1],
        )):
            raise BoundedRank4RingResumeRejected(
                "rank4 ring-resume public/constant binding changed")
        rank4_guard()

    def public_build(cohort, bindings):
        guard()
        return build_impl(cohort, bindings)

    def public_prepare(*, expected_commit, repo=COHORT.REPO, environment=None):
        guard()
        return prepare_impl(
            expected_commit=expected_commit, repo=repo,
            environment=environment)

    def public_run(
            *, output_dir, expected_commit, prior_dir=None, repo=COHORT.REPO,
            environment=None):
        guard()
        context = prepare_impl(
            expected_commit=expected_commit, repo=repo,
            environment=environment)
        adapter = _ProductionAdapter(
            repo=RANK4._require_repository(repo),
            expected_commit=expected_commit)
        try:
            state = _execute_prepublication(
                campaign=context["campaign"],
                environment=context["environment"], output=output_dir,
                prior=prior_dir, adapter=adapter)
            return publish_state(
                state, adapter, context["environment"],
                publication_capability)
        finally:
            adapter.close()

    publication_capability = object()

    def publish_state(state, adapter, environment, capability):
        if (
                capability is not publication_capability or
                type(adapter) is not _ProductionAdapter):
            raise BoundedRank4RingResumeRejected(
                "rank4 science publication lacks its sealed capability")
        campaign = state["campaign"]
        complete_rows = state["complete_rows"]
        validity = _validity_document(
            campaign, complete_rows, state["ring_runs"],
            state["live_survivors"])
        _write_exact_document(state["output_path"] / VALIDITY_FILE, validity)
        adapter.after_validity(state["output_path"], validity)
        identities = adapter.run_sp2(
            validity, state["live_survivors"], environment)
        adapter.check_current(campaign, environment)
        result = _result_document(validity, identities)
        _write_exact_document(state["output_path"] / RESULT_FILE, result)
        adapter.check_current(campaign, environment)
        root_complete = _root_complete_document(
            campaign, complete_rows, validity, result,
            state["reused_ring_ids"])
        _publish_archive(
            root_complete,
            state["output_path"] / ROOT_COMPLETE_DIRECTORY,
            (campaign, *complete_rows, validity, result))
        return {
            "campaign": campaign,
            "validity": validity,
            "result": result,
            "root_complete": root_complete,
            "reused_ring_ids": state["reused_ring_ids"],
        }

    sealed.update({
        "build": public_build, "prepare": public_prepare, "run": public_run})
    public_functions = (
        public_build, public_prepare, public_run, publish_state)
    expected_public_contracts = tuple(
        (function, function.__code__, function.__defaults__,
         None if function.__kwdefaults__ is None else
         tuple(sorted(function.__kwdefaults__.items())))
        for function in public_functions)
    return guard, public_build, public_prepare, public_run


_BUILD_IMPL = build_campaign
_PREPARE_IMPL = prepare
_RUN_IMPL = run
(_require_production_callpoints, build_campaign, prepare, run) = (
    _seal_production_routes(_BUILD_IMPL, _PREPARE_IMPL, _RUN_IMPL))
_PRODUCTION_BUILD_CAMPAIGN = build_campaign
_PRODUCTION_RUN_PREPARED = _run_prepared
_PRODUCTION_PREPARE = prepare
_PRODUCTION_RUN = run
_PRODUCTION_ADAPTER = _ProductionAdapter
_PRODUCTION_ADAPTER_AFTER_VALIDITY = _ProductionAdapter.after_validity
_PRODUCTION_ADAPTER_GATE = _ProductionAdapter._gate
