"""Complete bounded scalar cohorts with conservative whole-ring recovery.

The three existing released input selections remain unchanged. All returned
F candidates are verified; every proved F parent opens a complete R return.
One persistent proposer and verifier serve newly computed rings. Recovered
rings are reverified in the new verifier; no partial algebra or verifier state
is restored. One atomic SP2 batch retains every positive occurrence.

This is a claim-scoped enumeration consumer, not a category census. Obsolete
cohort-v1 and rank-four-resume-v2 experiments use their producing revisions.
"""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
import uuid
from typing import Any

import jsonschema

from autotqft.completion import contract as COMPLETION, scalar as PROPOSAL_ADAPTER
from autotqft.evidence import exact_json as CI, files as EVIDENCE_FILES, reference as REFERENCE
from autotqft.verification import environment as VERIFY_ENVIRONMENT, receipt as RECEIPT
from autotqft.verification import local_batch as LOCAL_CAMPAIGN
from autotqft.backends import exact_runtime as RUNTIME
from autotqft.search import rings as L0_CANON
from autotqft.evidence import category_contract as DBS
from autotqft.search import scalar_attempt as ATTEMPT
from autotqft.identity import complete_scalar as IDENTITY

REPO = os.fspath(Path(__file__).resolve().parents[3])
_HERE = os.path.join(REPO, "prototype")
_MODULE_RELATIVE = "prototype/autotqft/search/bounded_scalar.py"
PLAN_FILE, RING_FILE, RESULT_FILE = "cohort.json", "COMPLETE.json", "result.json"
ATTEMPT_DIRECTORY = "attempts"
PLAN_SCHEMA = "bounded-scalar-cohort-plan@v1"
RING_SCHEMA = "bounded-scalar-ring-complete@v1"
RESULT_SCHEMA = "bounded-scalar-cohort-result@v1"

def verification_invocation_profile(
        ring_runs: list[dict[str, Any]]) -> dict[str, int]:
    """Count every verify invocation separately from worker transports."""
    try:
        fusion_summaries = [run["fusion_attempt"] for run in ring_runs]
        braided_summaries = [
            row["attempt"]
            for run in ring_runs for row in run["braiding_attempts"]]
        for summary in fusion_summaries + braided_summaries:
            proposal_ids = summary["proposal_ids"]
            verification_rows = summary["verification_rows"]
            if (
                    type(proposal_ids) is not list or
                    type(verification_rows) is not list or
                    len(proposal_ids) != len(verification_rows) or
                    summary["all_archived_proposals_locally_verified"]
                    is not True):
                raise BoundedCohortUnavailable(
                    "verification invocation summary is incomplete")
    except BoundedCohortUnavailable:
        raise
    except (KeyError, TypeError) as exc:
        raise BoundedCohortUnavailable(
            "verification invocation summary is incomplete") from exc
    return {
        "primary_verification_invocation_count": len(fusion_summaries),
        "braided_child_verification_invocation_count": len(braided_summaries),
        "primary_empty_verification_invocation_count": sum(
            not summary["proposal_ids"] for summary in fusion_summaries),
        "braided_child_empty_verification_invocation_count": sum(
            not summary["proposal_ids"] for summary in braided_summaries),
    }


def identity_occurrence_ids(
        locators: list[dict[str, Any]], *,
        occurrence_id_prefix: str) -> list[str]:
    if type(occurrence_id_prefix) is not str or not occurrence_id_prefix:
        raise BoundedCohortRejected(
            "survivor occurrence-ID prefix is absent")
    try:
        ordinals = [row["survivor_ordinal"] for row in locators]
    except (KeyError, TypeError) as exc:
        raise BoundedCohortRejected(
            "frozen survivor locators are malformed") from exc
    if ordinals != list(range(1, len(locators) + 1)):
        raise BoundedCohortRejected(
            "frozen survivor occurrence order or multiplicity changed")
    return [
        "%s%04d" % (occurrence_id_prefix, ordinal) for ordinal in ordinals]


_FALSE_AUTHORITIES = (
    "solution_family_exhaustion_authority",
    "candidate_search_completeness_authority",
    "global_equivalence_quotient_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "current_view_authority", "writer_authority", "product_authority",
    "census_authority", "genesis_authority",
)

class BoundedCohortRejected(ValueError):
    """The frozen cohort, execution, join, or authority is malformed."""


class BoundedCohortUnavailable(RuntimeError):
    """A required exact producer, verifier, archive, or identity is absent."""


class BoundedCohortDisagreement(RuntimeError):
    """Completed exact identity components disagree."""


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()

def _copy_exact(value: Any) -> Any:
    try:
        return CI.copy_exact(value)
    except (TypeError, ValueError) as exc:
        raise BoundedCohortRejected(
            "bounded cohort value is not exact JSON") from exc

def _canonical_bytes(value: Any) -> bytes:
    return CI.canonical_bytes(value)


def _expected_archive_binding(summary, row):
    return {
        "attempt_id": summary["attempt_id"],
        "attempt_record": _copy_exact(summary["attempt_record_reference"]),
        "proposal_bundle": _copy_exact(summary["proposal_bundle"]),
        "presentation": _copy_exact(row["proposal_reference"]),
        "receipt": RECEIPT.document_reference(row["receipt"], primary_only=False),
    }


class BoundedCohort:
    """Select only the existing complete low-rank, rank-three or rank-four input."""

    def __init__(self, rank):
        if type(rank) is not int or rank not in (2, 3, 4):
            raise BoundedCohortRejected("only the three frozen cohorts are supported")
        self.rank = rank
        if rank == 2:
            self.cohort_ids = ("R1_001", "R2_001", "R2_002")
            return
        self.record_count, self.n_row_count, digest = {
            3: (4, 44, "26b0d2d9b99d3586fc93259fe6b480547bd25fa8f297b8d831249d8a19d72b03"),
            4: (10, 214, "7b8b685e402f64052d47c025fe2b6a222e84681cf8df124b0824ee1b57d3d2b2"),
        }[rank]
        self.cohort_ids = tuple(f"R{rank}_{i:03d}" for i in range(1, self.record_count + 1))
        self.manifest_schema = f"causal-discovery-bounded-rank{rank}-manifest@v1-candidate"
        self.manifest_prefix = f"causal-discovery-bounded-rank{rank}-manifest-sha256:"
        self.frozen_manifest_id = self.manifest_prefix + digest
        self.manifest_path = Path(_HERE, "campaigns",
            f"causal_discovery_bounded_rank{rank}_manifest_v1.json")
        self.manifest_schema_path = Path(_HERE, "schemas",
            f"causal_discovery_bounded_rank{rank}_manifest_v1_candidate.schema.json")

    def _require_repository(self, repo=REPO):
        if os.path.realpath(os.fspath(repo)) != REPO:
            raise BoundedCohortRejected("bounded inputs and imported source must share a repository")
        return REPO

    def _require_julia_project(self, environment, repo: str) -> str:
        """Bind the Julia executable/project before creating an output root."""
        root = self._require_repository(repo)
        expected = os.path.realpath(os.path.join(root, "prototype", "jl"))
        try:
            configured_julia = environment["JULIA_BIN"].strip()
            configured = environment["JULIA_VERIFY_PROJECT"]
            actual = os.path.realpath(os.fspath(configured))
            resolved_julia = shutil.which(
                configured_julia, path=environment.get("PATH"))
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} Julia runtime is absent or malformed") from exc
        if (
                not configured_julia or resolved_julia is None or
                not os.access(resolved_julia, os.X_OK) or
                actual != expected or not os.path.isdir(expected)):
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} Julia runtime is not executable or does not use "
                "the repository project")
        return expected

    def _artifact_file_reference(self, repo: str, relative: str, schema: str):
        root = self._require_repository(repo)
        path = os.path.realpath(os.path.join(root, *relative.split("/")))
        if os.path.commonpath([root, path]) != root:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} source path escapes the repository")
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise BoundedCohortUnavailable(
                f"bounded rank-{self.rank} source binding is unavailable") from exc
        prefix = "bounded-rank2-pilot-source-sha256-" if self.rank == 2 else (
            f"bounded-rank{self.rank}-source-sha256-")
        return REFERENCE.build(prefix + _sha256(raw), schema, raw), raw

    def _ring_spec(self, ring_id, record, categorical_rank=None):
        categorical_rank = self.rank if categorical_rank is None else categorical_rank
        rows = [
            [str(left), str(right), str(output), int(multiplicity)]
            for left, right, output, multiplicity in record["N"]
        ]
        labels = sorted({label for row in rows for label in row[:3]}, key=int)
        document = {
            "schema": DBS.SPEC_V3,
            "indexing": "scalar@v1",
            "ring": ring_id,
            "cat": "",
            "labels": labels,
            "unit": "1",
            "N": rows,
            "F": {},
            "R": {},
            "unrecognised": [],
            "multiplicity_free": all(row[3] <= 1 for row in rows),
        }
        try:
            DBS.validate_scalar_spec(document)
        except jsonschema.ValidationError as exc:
            raise BoundedCohortRejected(
                "released L0 record does not form a scalar N input") from exc
        if len(labels) != categorical_rank or not document["multiplicity_free"]:
            raise BoundedCohortRejected(
                "released L0 pilot record changed its declared scope")
        return document

    def _manifest_identity(self, body):
        return self.manifest_prefix + _sha256(_canonical_bytes(body))

    def _manifest_json(self, path):
        try:
            return CI.loads_exact_json(Path(path).read_bytes().decode("utf-8"))
        except (OSError, UnicodeError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected("frozen manifest input is not exact JSON") from exc

    def _manifest_source_binding(self, repo, relative, schema):
        path = repo.joinpath(*relative.split("/")).resolve()
        if not path.is_relative_to(repo):
            raise BoundedCohortRejected("frozen manifest source escapes the repository")
        document = self._manifest_json(path)
        raw = path.read_bytes()
        if _canonical_bytes(document) != raw or document.get("schema") != schema:
            raise BoundedCohortRejected("frozen manifest source bytes or schema changed")
        return dict(file=relative, schema=schema, sha256=_sha256(raw), byte_count=len(raw))

    def _load_manifest_records(self, path=None, *, repo=REPO):
        """Reopen one unchanged frozen contract against every released N row.

        The two existing immutable manifests own their different execution
        contracts. Do not regenerate those literals in per-rank Python owners.
        This reader still derives every selected source record, ordinal, total
        and source binding; a frozen document alone cannot authorize a cohort.
        """
        frozen = self._manifest_json(self.manifest_path)
        document = frozen if path is None else self._manifest_json(path)
        try:
            schema = self._manifest_json(self.manifest_schema_path)
            jsonschema.Draft202012Validator.check_schema(schema)
            jsonschema.Draft202012Validator(schema).validate(document)
            if (document["schema"] != self.manifest_schema or
                    document["manifest_id"] != self._manifest_identity(document["body"]) or
                    document["manifest_id"] != self.frozen_manifest_id or
                    document != frozen):
                raise BoundedCohortRejected("manifest is not the complete frozen selection")
            root = Path(repo).resolve()
            canon, documents = L0_CANON.load_canon(str(root))
            rank_file = L0_CANON.RANK_FILE_TEMPLATE % self.rank
            rank_rows = [row for row in canon["rank_files"]
                         if row["categorical_rank"] == self.rank]
            rank_document = documents[self.rank]
            records = rank_document["replay"]["rings"]
            if (len(rank_rows) != 1 or rank_rows[0]["file"] != rank_file or
                    rank_document["schema"] != L0_CANON.RANK_SCHEMA or
                    rank_document["rank"] != self.rank or
                    rank_document["count"] != self.record_count or
                    rank_document["fusion_multiplicity_window_max"] != 1 or
                    not isinstance(records, list) or len(records) != self.record_count):
                raise BoundedCohortRejected("released source denominator changed")
            expected_rows = []
            for ordinal, record in enumerate(records, 1):
                if (record["schema"] != "l0-accepted-ring@v1" or
                        record["rank"] != self.rank or not isinstance(record["N"], list) or
                        not record["N"] or any(
                            not isinstance(row, list) or len(row) != 4 or
                            type(row[3]) is not int or row[3] < 1 for row in record["N"])):
                    raise BoundedCohortRejected("released source record shape changed")
                expected_rows.append(dict(
                    cohort_ordinal=ordinal, ring_id=self.cohort_ids[ordinal - 1],
                    categorical_rank=self.rank, canon_position=ordinal,
                    source_record_schema="l0-accepted-ring@v1",
                    source_record_sha256=_sha256(_canonical_bytes(record)),
                    nonzero_n_row_count=len(record["N"]),
                    n_multiplicity_sum=sum(row[3] for row in record["N"]),
                    maximum_fusion_multiplicity=max(row[3] for row in record["N"])))
            expected_totals = dict(record_count=len(records),
                nonzero_n_row_count=sum(row["nonzero_n_row_count"] for row in expected_rows),
                n_multiplicity_sum=sum(row["n_multiplicity_sum"] for row in expected_rows),
                maximum_fusion_multiplicity=max(
                    row["maximum_fusion_multiplicity"] for row in expected_rows))
            if (expected_totals != dict(record_count=self.record_count,
                    nonzero_n_row_count=self.n_row_count, n_multiplicity_sum=self.n_row_count,
                    maximum_fusion_multiplicity=1) or
                    document["body"]["cohort"]["records"] != expected_rows or
                    document["body"]["cohort"]["totals"] != expected_totals or
                    len({row["source_record_sha256"] for row in expected_rows}) != self.record_count):
                raise BoundedCohortRejected("complete source-record accounting changed")
            release = rank_document["release_binding"]
            source_binding = dict(
                coordinate_system="category_coordinates", categorical_rank=self.rank,
                fusion_multiplicity_window_max=1,
                release_claim_grade=release.get("claim_grade"),
                release_plan_id=release.get("plan_id"),
                release_plan_sha256=release.get("plan_sha256"),
                accepted_ring_list_sha256=release.get("accepted_ring_list_sha256"),
                based_ring_identity_list_sha256=release.get("based_ring_identity_list_sha256"))
            for key, relative, selected_schema in (
                    ("released_window", L0_CANON.RELEASE_RELATIVE,
                     "category-coordinate-window-release@v1"),
                    ("canon_manifest", L0_CANON.MANIFEST_RELATIVE, L0_CANON.CANON_SCHEMA),
                    ("rank_file", rank_file, L0_CANON.RANK_SCHEMA)):
                source_binding[key] = self._manifest_source_binding(root, relative, selected_schema)
            if document["body"]["source_binding"] != source_binding:
                raise BoundedCohortRejected("complete released-source binding changed")
        except (KeyError, OSError, TypeError, jsonschema.SchemaError,
                jsonschema.ValidationError) as exc:
            raise BoundedCohortRejected("frozen manifest or released sources rejected") from exc
        return {"manifest": _copy_exact(document), "records": [
            dict(cohort_ordinal=index, ring_id=self.cohort_ids[index - 1],
                 source_record=_copy_exact(record)) for index, record in enumerate(records, 1)]}

    def load_manifest(self, path=None, *, repo=REPO):
        """Return the complete frozen input contract, without a subset API."""
        if self.rank == 2:
            raise BoundedCohortRejected("the low-rank cohort is derived directly from released L0")
        return self._load_manifest_records(path, repo=repo)["manifest"]

    def _load_low_rank_cohort(self, repo=REPO):
        """Load the exact released rank<=2 L0 cohort without prior-product data."""
        repo = os.path.realpath(repo)
        try:
            manifest, documents = L0_CANON.load_canon(repo)
        except (KeyError, OSError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected(
                "released L0 canonical cohort did not validate") from exc
        rows_by_rank = {
            row["categorical_rank"]: row for row in manifest["rank_files"]}
        if set(documents) != set(rows_by_rank):
            raise BoundedCohortRejected(
                "released L0 manifest and rank documents differ")

        release_reference, _release_raw = self._artifact_file_reference(
            repo, L0_CANON.RELEASE_RELATIVE, L0_CANON.RELEASE_SCHEMA)
        manifest_reference, _manifest_raw = self._artifact_file_reference(
            repo, L0_CANON.MANIFEST_RELATIVE, L0_CANON.CANON_SCHEMA)
        rings = []
        expected = []
        for categorical_rank in (1, 2):
            canon = documents.get(categorical_rank)
            canon_row = rows_by_rank.get(categorical_rank)
            if canon is None or canon_row is None:
                raise BoundedCohortRejected(
                    "released L0 rank-one/two cohort is incomplete")
            relative = L0_CANON.RANK_FILE_TEMPLATE % categorical_rank
            rank_reference, rank_raw = self._artifact_file_reference(
                repo, relative, L0_CANON.RANK_SCHEMA)
            if (
                    rank_reference["sha256"] != canon_row["sha256"] or
                    _canonical_bytes(canon) != rank_raw or
                    canon["count"] != len(canon["replay"]["rings"])):
                raise BoundedCohortRejected(
                    "released L0 rank binding changed")
            for position, record in enumerate(canon["replay"]["rings"], 1):
                ring_id = "R%d_%03d" % (categorical_rank, position)
                expected.append(ring_id)
                spec = self._ring_spec(ring_id, record, categorical_rank)
                spec_raw = _canonical_bytes(spec)
                record_raw = _canonical_bytes(record)
                rings.append({
                    "cohort_ordinal": len(rings) + 1,
                    "ring_id": ring_id,
                    "categorical_rank": categorical_rank,
                    "canon_position": position,
                    "rank_file": relative,
                    "rank_file_reference": _copy_exact(rank_reference),
                    "source_record_reference": REFERENCE.build(
                        "bounded-rank2-pilot-l0-record-sha256-" +
                        _sha256(record_raw), "l0-accepted-ring@v1", record_raw),
                    "input_spec": spec,
                    "input_reference": REFERENCE.build(
                        "bounded-rank2-pilot-input-sha256-" + _sha256(spec_raw),
                        "complete-exact-n-presentation@v1", spec_raw),
                })
        if tuple(expected) != self.cohort_ids:
            raise BoundedCohortRejected(
                "released L0 rank-one/two cohort identity changed")
        return {
            "profile": "complete-released-l0-canonical-ranks-1-and-2@v1",
            "selection_semantics": (
                "all_released_l0_canonical_records_at_categorical_rank_1_or_2"),
            "release_reference": release_reference,
            "canon_manifest_reference": manifest_reference,
            "ring_count": len(rings),
            "rings": rings,
        }

    def load_cohort(self, repo: str = REPO) -> dict[str, Any]:
        """Load the complete source-derived cohort in frozen order."""
        root = self._require_repository(repo)
        if self.rank == 2:
            return self._load_low_rank_cohort(root)
        try:
            loaded = self._load_manifest_records(repo=root)
        except ValueError as exc:
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} input manifest did not replay") from exc
        manifest = loaded["manifest"]
        manifest_reference, _manifest_raw = self._artifact_file_reference(
            root,
            f"prototype/campaigns/causal_discovery_bounded_rank{self.rank}_manifest_v1.json",
            self.manifest_schema)
        release_reference, _release_raw = self._artifact_file_reference(
            root, manifest["body"]["source_binding"]["released_window"]["file"],
            "category-coordinate-window-release@v1")
        canon_reference, _canon_raw = self._artifact_file_reference(
            root, manifest["body"]["source_binding"]["canon_manifest"]["file"],
            L0_CANON.CANON_SCHEMA)
        rank_relative = manifest["body"]["source_binding"]["rank_file"]["file"]
        rank_reference, _rank_raw = self._artifact_file_reference(
            root, rank_relative, L0_CANON.RANK_SCHEMA)
        manifest_rows = manifest["body"]["cohort"]["records"]
        rings = []
        for row, source in zip(manifest_rows, loaded["records"]):
            if (
                    source["cohort_ordinal"] != row["cohort_ordinal"] or
                    source["ring_id"] != row["ring_id"]):
                raise BoundedCohortRejected(
                    f"rank-{self.rank} manifest/source record join changed")
            record = source["source_record"]
            record_raw = _canonical_bytes(record)
            if _sha256(record_raw) != row["source_record_sha256"]:
                raise BoundedCohortRejected(
                    f"rank-{self.rank} source record digest changed")
            spec = self._ring_spec(row["ring_id"], record)
            spec_raw = _canonical_bytes(spec)
            rings.append({
                "cohort_ordinal": row["cohort_ordinal"],
                "ring_id": row["ring_id"],
                "categorical_rank": self.rank,
                "canon_position": row["canon_position"],
                "rank_file": rank_relative,
                "rank_file_reference": _copy_exact(rank_reference),
                "source_record_reference": REFERENCE.build(
                    f"bounded-rank{self.rank}-l0-record-sha256-" + _sha256(record_raw),
                    row["source_record_schema"], record_raw),
                "input_spec": spec,
                "input_reference": REFERENCE.build(
                    f"bounded-rank{self.rank}-input-sha256-" + _sha256(spec_raw),
                    "complete-exact-n-presentation@v1", spec_raw),
            })
        if (
                tuple(row["ring_id"] for row in rings) != self.cohort_ids or
                [row["cohort_ordinal"] for row in rings] != list(range(1, len(self.cohort_ids) + 1))):
            raise BoundedCohortRejected(
                f"bounded rank-{self.rank} cohort is incomplete or reordered")
        return {
            "profile": f"complete-released-l0-canonical-rank-{self.rank}@v1",
            "selection_semantics": (
                f"all_released_l0_canonical_records_at_categorical_rank_{self.rank}"),
            f"rank{self.rank}_manifest_reference": manifest_reference,
            f"rank{self.rank}_manifest_id": manifest["manifest_id"],
            "release_reference": release_reference,
            "canon_manifest_reference": canon_reference,
            "ring_count": len(rings),
            "rings": rings,
        }

    def _source_blind_environment(self, environment=None):
        base = os.environ if environment is None else environment
        clean = VERIFY_ENVIRONMENT.scrub_source_blind(base)
        forbidden = set(VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT) | {
            "KB_DIR"}
        present = sorted(key for key in forbidden if key in clean)
        if present:
            raise BoundedCohortRejected(
                "source-blind pilot retained forbidden source inputs")
        return clean

    def _session_binding(self, proposer):
        try:
            return REFERENCE.build(
                proposer.session_id, PROPOSAL_ADAPTER.SNAPSHOT_SCHEMA,
                proposer.snapshot_manifest_raw)
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected(
                "persistent proposer lacks an exact session binding") from exc

    def verify_ring_attempts(self, ring, *, base_directory, environment,
            verifier, proposer=None, recorded_run=None, survivor_start=1):
        """Verify complete F/all dependent R returns, preserving every occurrence.

        A proposer creates fresh attempts; a recorded run selects completed
        archives for fresh verification, never partial verifier state. The
        caller owns campaign compatibility, the ring/source archive join and
        session lifetime. This shared mathematical flow changes no topology.
        """
        if (proposer is None) == (recorded_run is None):
            raise BoundedCohortRejected("select fresh proposal or recorded ring verification")
        attempt_namespace = (
            "rank2-pilot" if self.rank == 2 else f"rank{self.rank}-bounded")
        try:
            if recorded_run is None:
                input_raw = _canonical_bytes(ring["input_spec"])
                ordinal = proposer.next_request_ordinal
                nonce_root = _sha256(input_raw)[:20]
                fusion = ATTEMPT.supervise_scalar_fusion(
                    ring["input_reference"], input_raw,
                    base_directory=base_directory,
                    attempt_nonce=("%s-%s-f-%s" %
                                   (attempt_namespace, ring["ring_id"].lower(),
                                    nonce_root)),
                    invocation_ordinal=ordinal, environment=environment,
                    source_mode="source_blind_discovery",
                    proposal_session=proposer)
            else:
                ordinal = recorded_run["fusion_request_ordinal"]
                stored = recorded_run["fusion_attempt"]
                fusion = ATTEMPT.load_completed_attempt(
                    base_directory, stored["attempt_id"], stored["batch_manifest_id"])
            fusion_verifications = tuple(fusion.verify_many(
                environment=environment, verifier_session=verifier))
            _fusion_raws, fusion_summary = ATTEMPT.summarize_verified_attempt(
                fusion, fusion_verifications, "fusion")
            if recorded_run is not None and fusion_summary != recorded_run["fusion_attempt"]:
                raise BoundedCohortRejected("fresh C4 receipt differs from COMPLETE ring gate")
            braiding_attempts = []
            live_survivors = []
            for parent_ordinal, parent in enumerate(fusion_verifications, 1):
                parent_row = fusion_summary["verification_rows"][parent_ordinal - 1]
                outcome = parent.receipt["body"]["outcome"]
                if outcome != "PROVED":
                    continue
                if recorded_run is None:
                    request_ordinal = proposer.next_request_ordinal
                    braided = ATTEMPT.supervise_scalar_braiding(
                        parent, base_directory=base_directory,
                        attempt_nonce=("%s-%s-r-%06d-%s" %
                                       (attempt_namespace, ring["ring_id"].lower(),
                                        parent_ordinal, nonce_root)),
                        invocation_ordinal=request_ordinal,
                        environment=environment,
                        source_mode="source_blind_discovery",
                        proposal_session=proposer)
                else:
                    stored = recorded_run["braiding_attempts"][len(braiding_attempts)]
                    request_ordinal = stored["request_ordinal"]
                    braided = ATTEMPT.load_completed_attempt(base_directory,
                        stored["attempt"]["attempt_id"], stored["attempt"]["batch_manifest_id"])
                braided_verifications = tuple(braided.verify_many(
                    parent_verification=parent, environment=environment,
                    verifier_session=verifier))
                _child_raws, child_summary = ATTEMPT.summarize_verified_attempt(
                    braided, braided_verifications, "braiding")
                row = {
                    "request_ordinal": request_ordinal,
                    "parent_verification_ordinal": parent_ordinal,
                    "parent_proposal_reference": _copy_exact(parent_row["proposal_reference"]),
                    "parent_receipt_id": parent_row["receipt"]["receipt_id"],
                    "status": "COMPLETED",
                    "attempt": child_summary,
                    "nonterminal_attempt": None,
                }
                if recorded_run is not None and row != stored:
                    raise BoundedCohortRejected("fresh C5 receipt or parent differs from COMPLETE ring gate")
                braiding_attempts.append(row)
                braiding_ordinal = len(braiding_attempts)
                child_rows = child_summary["verification_rows"]
                if len(child_rows) != len(braided_verifications):
                    raise BoundedCohortRejected(
                        "bounded search R verification accounting changed")
                for child_ordinal, (child, child_row) in enumerate(zip(
                        braided_verifications, child_rows), 1):
                    child_outcome = child_row["receipt"]["body"]["outcome"]
                    if child_outcome != "PROVED":
                        continue
                    locator = self._survivor_locator(
                        ring, parent_ordinal, braiding_ordinal, child_ordinal,
                        parent_row, child_row, survivor_start + len(live_survivors))
                    live_survivors.append((locator, parent, child))
            run = {
                "cohort_ordinal": ring["cohort_ordinal"],
                "ring_id": ring["ring_id"],
                "fusion_request_ordinal": ordinal,
                "fusion_attempt": fusion_summary,
                "braiding_attempts": braiding_attempts,
            }
            if recorded_run is not None and run != recorded_run:
                raise BoundedCohortRejected("fresh verifier replay changed the exact ring run")
            return run, live_survivors
        except ATTEMPT.ScalarAttemptNonterminal as exc:
            raise BoundedCohortUnavailable("F/R producer did not complete a normal-return archive") from exc
        except (AttributeError, KeyError, IndexError, TypeError) as exc:
            raise BoundedCohortRejected("bounded ring F/R verification accounting is malformed") from exc

    def _survivor_locator(self,
            ring, parent_ordinal, braiding_ordinal, child_ordinal,
            parent_row, child_row, survivor_ordinal):
        return {
            "survivor_ordinal": survivor_ordinal,
            "cohort_ordinal": ring["cohort_ordinal"],
            "ring_id": ring["ring_id"],
            "parent_verification_ordinal": parent_ordinal,
            "braiding_attempt_ordinal": braiding_ordinal,
            "child_verification_ordinal": child_ordinal,
            "parent_receipt_id": parent_row["receipt"]["receipt_id"],
            "child_receipt_id": child_row["receipt"]["receipt_id"],
        }

    def validate_ring_run(self, ring, run, *, base_directory, session_binding,
            full_archive_reopen=True):
        """Check one complete ordered F/all-proved-parent R archive join.

        The containing cohort or resume campaign owns the initial ordinal,
        cross-ring denominator and session topology. No algebra or comparison
        with current producing source is performed by this recorded reader.
        """
        presentations = {}
        def checked_rows(summary, role, ordinal, inputs, parent_binding=None):
            if not full_archive_reopen:
                return ATTEMPT.validate_verification_summary(summary, role)
            state, raws = ATTEMPT.reopen_recorded_verifications(
                summary, base_directory, role)
            for key, raw in raws.items():
                if key in presentations and presentations[key] != raw:
                    raise ValueError("one proposal identity names different bytes")
                presentations[key] = raw
            record = state["record"]
            body = record["body"]["request"]["body"]
            if (record["body"]["invocation_ordinal"] != ordinal or
                    body["source_mode"] != "source_blind_discovery" or
                    ATTEMPT.session_reference(record) != session_binding or
                    body["operational_controls"] != COMPLETION.default_operational_controls() or
                    body["input_artifacts"] != inputs):
                raise ValueError("reopened attempt changed its complete cohort request")
            if parent_binding is not None and record["body"]["parent"]["binding"] != parent_binding:
                raise ValueError("R return substituted another original F attempt")
            # The archive owner checked the entire summary in this read.
            return summary["verification_rows"]

        try:
            if (run["cohort_ordinal"] != ring["cohort_ordinal"] or
                    run["ring_id"] != ring["ring_id"]):
                raise ValueError("ring run changed its exact cohort join")
            ordinal = run["fusion_request_ordinal"]
            fusion_rows = checked_rows(run["fusion_attempt"], "fusion", ordinal,
                                       [ring["input_reference"]])
            proved = [index for index, row in enumerate(fusion_rows, 1)
                      if row["receipt"]["body"]["outcome"] == "PROVED"]
            if [row["parent_verification_ordinal"] for row in run["braiding_attempts"]] != proved:
                raise ValueError("ring run did not open every proved F parent")
            children = []
            for row in run["braiding_attempts"]:
                ordinal += 1
                if (set(row) != {"request_ordinal", "parent_verification_ordinal",
                                "parent_proposal_reference", "parent_receipt_id",
                                "status", "attempt", "nonterminal_attempt"} or
                        type(row["request_ordinal"]) is not int or row["request_ordinal"] != ordinal):
                    raise ValueError("ring request ordinals are not consecutive")
                parent_ordinal = row["parent_verification_ordinal"]
                if (row["status"] != "COMPLETED" or row["nonterminal_attempt"] is not None or
                        type(parent_ordinal) is not int or
                        not 1 <= parent_ordinal <= len(fusion_rows)):
                    raise ValueError("R return or F parent ordinal is invalid")
                parent = fusion_rows[parent_ordinal - 1]
                parent_receipt = parent["receipt"]
                child_rows = checked_rows(row["attempt"], "braiding", ordinal, [
                    parent["proposal_reference"], REFERENCE.build(
                        parent_receipt["receipt_id"], RECEIPT.SCHEMA,
                        _canonical_bytes(parent_receipt))], parent_binding={
                            "parent_attempt_id": run["fusion_attempt"]["attempt_id"],
                            "parent_attempt_record": run["fusion_attempt"]["attempt_record_reference"],
                            "parent_proposal_bundle": run["fusion_attempt"]["proposal_bundle"],
                            "parent_presentation": parent["proposal_reference"],
                            "positive_parent_receipt": RECEIPT.document_reference(parent_receipt)})
                if (parent_receipt["body"]["outcome"] != "PROVED" or
                        row["parent_proposal_reference"] != parent["proposal_reference"] or
                        row["parent_receipt_id"] != parent_receipt["receipt_id"] or
                        any(child["receipt"]["body"]["parent_receipt_ids"] !=
                            [row["parent_receipt_id"]] for child in child_rows)):
                    raise ValueError("dependent R changed its exact proved F parent")
                children.append((parent, child_rows))
            return fusion_rows, children, presentations
        except (KeyError, TypeError, ValueError) as exc:
            raise BoundedCohortRejected("ring F/R summaries or archive joins are invalid") from exc

    def _identity_archive_join(self, identity, locator, ring_runs):
        run = ring_runs[locator["cohort_ordinal"] - 1]
        fusion_summary = run["fusion_attempt"]
        parent_row = fusion_summary["verification_rows"][
            locator["parent_verification_ordinal"] - 1]
        braided_summary = run["braiding_attempts"][
            locator["braiding_attempt_ordinal"] - 1]["attempt"]
        child_row = braided_summary["verification_rows"][
            locator["child_verification_ordinal"] - 1]
        if (type(identity) is not dict or set(identity) != {
                "fusion_archive_binding", "braided_archive_binding", "kernel"} or
                run["ring_id"] != locator["ring_id"] or
                parent_row["receipt"]["receipt_id"] != locator["parent_receipt_id"] or
                child_row["receipt"]["receipt_id"] != locator["child_receipt_id"] or
                identity["fusion_archive_binding"] != _expected_archive_binding(fusion_summary, parent_row) or
                identity["braided_archive_binding"] != _expected_archive_binding(braided_summary, child_row)):
            raise BoundedCohortRejected("identity crossed its frozen archive occurrence")

    def _identity_phase(self, frozen_validity, live_survivors, *, environment):
        """One exact kernel per positive occurrence, without a second N/F/R copy."""
        locators = frozen_validity["body"]["survivor_locators"]
        if [row[0] for row in live_survivors] != locators:
            raise BoundedCohortRejected("live survivors differ from the frozen occurrences")
        occurrence_ids = identity_occurrence_ids(
            locators, occurrence_id_prefix=f"bounded-rank{self.rank}-survivor-")
        occurrences = [{"occurrence_id": name, "fusion_verification": fusion,
                        "braided_verification": braided}
                       for name, (_locator, fusion, braided) in zip(occurrence_ids, live_survivors)]
        try:
            prepared = ATTEMPT.reopen_braided_occurrences(occurrences)
            kernels = IDENTITY.compute_complete_scalar_identity_batch(
                [row["braided_raw"] for row in prepared], environment,
                progress=lambda i, phase, state: _identity_progress(
                    occurrence_ids[i], i + 1, len(prepared), phase, state))
        except (OSError, IDENTITY.CompleteScalarIdentityUnavailable) as exc:
            raise BoundedCohortUnavailable("complete identity inputs or runtime are unavailable") from exc
        except IDENTITY.CompleteScalarIdentityDisagreement as exc:
            raise BoundedCohortDisagreement("exact identity components disagree") from exc
        except (TypeError, ValueError) as exc:
            raise BoundedCohortRejected("survivors cannot enter the exact identity batch") from exc
        if (type(kernels) is not list or len(kernels) != len(occurrence_ids) or
                [row["occurrence_id"] for row in prepared] != occurrence_ids):
            raise BoundedCohortRejected("identity batch lost complete occurrence order or multiplicity")
        identities = []
        for locator, row, kernel in zip(locators, prepared, kernels):
            identity = {"fusion_archive_binding": row["fusion_archive_binding"],
                        "braided_archive_binding": row["braided_archive_binding"], "kernel": kernel}
            self._identity_archive_join(identity, locator, frozen_validity["body"]["ring_runs"])
            identities.append(identity)
        return identities

    def _close_sessions(self, verifier, proposer):
        first_error = None
        for session in (verifier, proposer):
            if session is None:
                continue
            try:
                session.close()
            except (LOCAL_CAMPAIGN.LocalVerificationCampaignUnavailable,
                    PROPOSAL_ADAPTER.CausalProposalCampaignUnavailable,
                    OSError) as exc:
                if first_error is None:
                    first_error = exc
        return first_error

    def _read_ring(self, path, plan, ring, complete=None):
        """Read one complete producer unit; neither solve nor reverify it."""
        complete = _read_document(path / RING_FILE) if complete is None else complete
        if (set(complete) != {"schema", "plan", "proposer_session_binding", "run", "attempt_files"}
                or complete["schema"] != RING_SCHEMA or complete["plan"] != _reference(plan)
                or path.is_symlink() or not path.is_dir()):
            raise BoundedCohortRejected("complete ring has a different plan or shape")
        REFERENCE.validate(complete["proposer_session_binding"])
        run = complete["run"]
        if (set(run) != {"cohort_ordinal", "ring_id", "fusion_request_ordinal",
                         "fusion_attempt", "braiding_attempts"}
                or type(run["cohort_ordinal"]) is not int
                or type(run["fusion_request_ordinal"]) is not int
                or run["fusion_request_ordinal"] < 1):
            raise BoundedCohortRejected("complete ring has malformed invocation ordinals")
        base = path / ATTEMPT_DIRECTORY
        if _inventory_tree(base) != complete["attempt_files"]:
            raise BoundedCohortRejected("complete ring bytes changed")
        summaries = [run["fusion_attempt"], *(r["attempt"] for r in run["braiding_attempts"])]
        names = {"attempt-" + _sha256(s["attempt_id"].encode("ascii")) for s in summaries}
        if len(names) != len(summaries) or set(os.listdir(base)) != names:
            raise BoundedCohortRejected("complete ring omitted, repeated or added an attempt")
        parents, children, presentations = self.validate_ring_run(ring, run,
            base_directory=os.fspath(base), session_binding=complete["proposer_session_binding"])
        return complete, children, presentations

    def _scan_prior(self, prior, plan):
        if prior is None:
            return {}
        if (prior.is_symlink() or not prior.is_dir() or
                os.path.lexists(prior / RESULT_FILE) or
                _canonical_bytes(_read_document(prior / PLAN_FILE)) != _canonical_bytes(plan)):
            raise BoundedCohortRejected("resume requires an unfinished identical cohort and implementation")
        if _entries(prior) != {PLAN_FILE, "rings"}:
            raise BoundedCohortRejected("prior run contains unknown or final output")
        root = prior / "rings"
        if root.is_symlink() or not root.is_dir() or not _entries(root) <= set(self.cohort_ids):
            raise BoundedCohortRejected("prior ring selection changed")
        reusable = {}
        for ring in plan["cohort"]["rings"]:
            path = root / ring["ring_id"]
            if path.is_symlink():
                raise BoundedCohortRejected("prior ring may not be a symlink")
            if not os.path.lexists(path / RING_FILE):
                continue  # Incomplete producer work is never imported.
            complete, _children, _raws = self._read_ring(path, plan, ring)
            reusable[ring["ring_id"]] = (path, complete)
        return reusable

    def _recorded_survivors(self, ring, complete, children, raws, start):
        rows = []
        for ordinal, (braiding, (parent, child_rows)) in enumerate(
                zip(complete["run"]["braiding_attempts"], children), 1):
            for child_ordinal, child in enumerate(child_rows, 1):
                if child["receipt"]["body"]["outcome"] != "PROVED":
                    continue
                locator = self._survivor_locator(ring,
                    braiding["parent_verification_ordinal"], ordinal, child_ordinal,
                    parent, child, start + len(rows))
                rows.append((locator, raws[parent["proposal_reference"]["artifact_id"]],
                             raws[child["proposal_reference"]["artifact_id"]]))
        return rows

    def _result_document(self, plan, completes, locators, identities, implementation):
        if len(locators) != len(identities):
            raise BoundedCohortRejected("identity batch changed the complete survivor denominator")
        return {
            "schema": RESULT_SCHEMA,
            "plan": _reference(plan),
            "ring_completions": [_reference(row) for row in completes],
            "identity_implementation": implementation,
            "identity_occurrences": [{"survivor_locator": locator,
                "survivor_identity_result": identity} for locator, identity in zip(locators, identities)],
            "verification_invocations": verification_invocation_profile([r["run"] for r in completes]),
            "outcome": ("EXACT_IDENTITY_OCCURRENCES_ESTABLISHED" if locators else
                        "NO_PROVED_R_OCCURRENCE_RETAINED"),
            "own_canon_status": "PENDING_NOT_EVALUATED",
            "external_comparison_status": "NOT_EVALUATED",
            **{field: False for field in _FALSE_AUTHORITIES},
        }

    def validate_result(self, document, *, result_root, repo=REPO):
        """Read completed evidence without source equality, a solver or a verifier."""
        self._require_repository(repo)
        root = Path(result_root)
        plan = _read_document(root / PLAN_FILE)
        if (set(plan) != {"schema", "cohort", "resume_bindings"} or
                plan["schema"] != PLAN_SCHEMA or
                _canonical_bytes(plan["cohort"]) != _canonical_bytes(self.load_cohort(repo)) or
                type(plan["resume_bindings"]) is not dict or
                root.is_symlink() or (root / "rings").is_symlink() or
                _entries(root) != {PLAN_FILE, "rings", RESULT_FILE} or
                _entries(root / "rings") != set(self.cohort_ids)):
            raise BoundedCohortRejected("completed result changed its input denominator or layout")
        completes, survivors = [], []
        for ring in plan["cohort"]["rings"]:
            complete, children, raws = self._read_ring(root / "rings" / ring["ring_id"], plan, ring)
            completes.append(complete)
            survivors.extend(self._recorded_survivors(
                ring, complete, children, raws, len(survivors) + 1))
        identities = [row["survivor_identity_result"] for row in document["identity_occurrences"]]
        implementation = document["identity_implementation"]
        if identities:
            _validate_identity_implementation(implementation)
        elif implementation is not None:
            raise BoundedCohortRejected("empty identity result acquired a producing implementation")
        expected = self._result_document(plan, completes, [r[0] for r in survivors], identities, implementation)
        if (_canonical_bytes(document) != _canonical_bytes(expected) or
                _read_document(root / RESULT_FILE) != document):
            raise BoundedCohortRejected("completed result changed full accounting or authority")
        for (locator, _fusion_raw, braided_raw), identity in zip(survivors, identities):
            self._identity_archive_join(identity, locator, [r["run"] for r in completes])
            # Original archive joins bind the complete input; this structural
            # SP2/lattice read does not independently reevaluate invariants.
            try:
                IDENTITY.validate_complete_scalar_braided_identity_kernel(braided_raw, identity["kernel"])
            except (KeyError, TypeError, ValueError, IDENTITY.CompleteScalarIdentityDisagreement) as exc:
                raise BoundedCohortRejected("stored complete identity kernel is invalid") from exc
        return document

    def run(self, *, output_dir, prior_dir=None, repo=REPO, environment=None):
        """Complete the selected cohort; reuse only closed same-plan producer rings."""
        root = self._require_repository(repo)
        if vars(self) != vars(BoundedCohort(self.rank)):
            raise BoundedCohortRejected("bounded cohort configuration changed")
        clean = self._source_blind_environment(environment)
        self._require_julia_project(clean, root)
        output, prior = Path(output_dir).absolute(), None if prior_dir is None else Path(prior_dir).absolute()
        _guard_paths(output, prior, root, clean)
        plan = {"schema": PLAN_SCHEMA, "cohort": self.load_cohort(root),
                "resume_bindings": _resume_bindings(root, clean)}
        reusable = self._scan_prior(prior, plan)
        output.mkdir()  # A current result or previous attempt is never overwritten.
        EVIDENCE_FILES.fsync_directory(output.parent)
        (output / "rings").mkdir()
        _publish_document(output / PLAN_FILE, plan)
        proposer = verifier = None
        completes, live = [], []
        try:
            verifier = LOCAL_CAMPAIGN.LocalVerificationCampaignSession(environment=clean)
            for ring in plan["cohort"]["rings"]:
                ring_id = ring["ring_id"]
                path = output / "rings" / ring_id
                path.mkdir()
                EVIDENCE_FILES.fsync_directory(path.parent)
                base = path / ATTEMPT_DIRECTORY
                print(f"bounded rank={self.rank} ring={ring_id} state=" +
                      ("REVERIFY_COMPLETE_RING" if ring_id in reusable else "COMPUTE"),
                      file=sys.stderr, flush=True)
                if ring_id in reusable:
                    previous, complete = reusable[ring_id]
                    _copy_inventory(previous / ATTEMPT_DIRECTORY, base, complete["attempt_files"])
                    run, survivors = self.verify_ring_attempts(ring,
                        base_directory=os.fspath(base), environment=clean, verifier=verifier,
                        recorded_run=complete["run"], survivor_start=len(live) + 1)
                else:
                    if proposer is None:
                        proposer = PROPOSAL_ADAPTER.CausalProposalCampaignSession(
                            session_nonce="bounded-cohort-" + uuid.uuid4().hex, environment=clean)
                    run, survivors = self.verify_ring_attempts(ring,
                        base_directory=os.fspath(base), environment=clean, proposer=proposer,
                        verifier=verifier, survivor_start=len(live) + 1)
                    complete = {"schema": RING_SCHEMA, "plan": _reference(plan),
                        "proposer_session_binding": self._session_binding(proposer),
                        "run": run, "attempt_files": _inventory_tree(base)}
                self._read_ring(path, plan, ring, complete=complete)
                _publish_document(path / RING_FILE, complete)
                completes.append(complete)
                live.extend(survivors)
                print(f"bounded rank={self.rank} ring={ring_id} state=COMPLETE "
                      f"F={len(run['fusion_attempt']['proposal_ids'])} "
                      f"R_batches={len(run['braiding_attempts'])} "
                      f"positive_NFR={len(survivors)}", file=sys.stderr, flush=True)
        finally:
            active_error = sys.exc_info()[0] is not None
            close_error = self._close_sessions(verifier, proposer)
            if close_error is not None and not active_error:
                raise BoundedCohortUnavailable("bounded persistent worker failed to close") from close_error
        frozen = {"body": {"cohort": plan["cohort"], "ring_runs": [r["run"] for r in completes],
                           "survivor_locators": [r[0] for r in live]}}
        identities = self._identity_phase(frozen, live, environment=clean)
        result = self._result_document(plan, completes, [r[0] for r in live], identities,
                                       _identity_implementation() if identities else None)
        _publish_document(output / RESULT_FILE, result)
        return result


def _identity_implementation():
    """Record selected producing components once, not as a current-reader lock."""
    relatives = (_MODULE_RELATIVE, "prototype/autotqft/search/scalar_attempt.py",
        "prototype/autotqft/identity/complete_scalar.py", "prototype/autotqft/identity/lattice.py",
        "prototype/autotqft/identity/spine.py", "prototype/autotqft/backends/exact_algebraic.py",
        "prototype/autotqft/backends/julia_process.py",
        "prototype/autotqft/evidence/exact_json.py", "prototype/autotqft/verification/scalar_spec.py",
        "prototype/autotqft/evidence/category_contract.py",
        "prototype/autotqft/verification/environment.py", "prototype/jl/scalar_identity_driver.jl",
        "prototype/jl/src/ScalarIdentity.jl", "prototype/jl/src/SpecIO.jl",
        "prototype/jl/src/CanonicalGaugeLattice.jl")
    rows = []
    for relative in relatives:
        raw = Path(REPO, relative).read_bytes()
        rows.append({"file": relative, "byte_length": len(raw), "sha256": _sha256(raw)})
    return {"profile": "complete-scalar-sp2", "files": rows,
            "complete_transitive_component_closure_claimed": False}


def _validate_identity_implementation(binding):
    # Shape-check original provenance only. No current files are opened.
    if (type(binding) is not dict or set(binding) != {
            "profile", "files", "complete_transitive_component_closure_claimed"} or
            binding["profile"] != "complete-scalar-sp2" or
            binding["complete_transitive_component_closure_claimed"] is not False or
            type(binding["files"]) is not list or not binding["files"]):
        raise BoundedCohortRejected("recorded identity implementation is malformed")
    seen = set()
    for row in binding["files"]:
        if (type(row) is not dict or set(row) != {"file", "byte_length", "sha256"} or
                type(row["file"]) is not str or row["file"] in seen or "\\" in row["file"] or
                any(part in ("", ".", "..") for part in row["file"].split("/")) or
                type(row["byte_length"]) is not int or row["byte_length"] < 0 or
                type(row["sha256"]) is not str or len(row["sha256"]) != 64 or
                any(char not in "0123456789abcdef" for char in row["sha256"])):
            raise BoundedCohortRejected("recorded identity component is malformed")
        seen.add(row["file"])


def _identity_progress(occurrence_id, ordinal, total, phase, state):
    try:
        event = dict(schema="scientific-operational-progress-event@v1-candidate",
            lane="sp2_identity_batch", context="COMPLETE_KERNEL",
            phase=phase, state=state, unit_kind="SP2_OCCURRENCE",
            unit_id=occurrence_id, unit_ordinal=ordinal, unit_count=total,
            scientific_authority=False, execution_authority=False,
            resume_authority=False, standalone_authority=False)
        sys.stderr.write("AUTOTQFT_PROGRESS " + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        pass


def _reference(document):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build("bounded-scalar-sha256-" + _sha256(raw), document["schema"], raw)


def _read_document(path):
    return CI.loads_canonical_document(EVIDENCE_FILES.read_regular(path), "bounded cohort record")


def _publish_document(path, document):
    """One complete marker, atomically visible only after all its bytes are durable."""
    raw = CI.canonical_bytes(document)
    descriptor, staged = tempfile.mkstemp(prefix=".pending-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(staged, path)  # No overwrite, including another completed run.
        EVIDENCE_FILES.fsync_directory(path.parent)
    finally:
        os.unlink(staged)


def _entries(path):
    # A killed atomic marker write may leave its uncommitted staging file.
    return {name for name in os.listdir(path) if not name.startswith(".pending-")}


def _guard_paths(output, prior, repo, environment):
    paths = [Path(repo).resolve()]
    if environment.get("JULIA_DEPOT_PATH"):
        depots = environment["JULIA_DEPOT_PATH"].split(os.pathsep)
        if len(depots) != 1 or not depots[0]:
            raise BoundedCohortRejected("bounded execution requires one configured Julia depot")
        paths.append(Path(depots[0]).resolve(strict=True))
    if output.exists() or output.is_symlink() or output.parent.resolve(strict=True) != output.parent:
        raise BoundedCohortRejected("output must be a fresh external path without symlinks")
    paths.append(output)
    if prior is not None:
        if prior.resolve(strict=True) != prior or not prior.is_dir():
            raise BoundedCohortRejected("prior output is not a real directory")
        paths.append(prior)
    for index, first in enumerate(paths):
        if any(first.is_relative_to(second) or second.is_relative_to(first)
               for second in paths[index + 1:]):
            raise BoundedCohortRejected("source, depot, prior and output must be disjoint")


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
        raise BoundedCohortRejected(
            "bounded ring attempt inventory is malformed") from exc


def _read_bound_file(path: Path, expected: dict[str, Any]) -> bytes:
    try:
        flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(path, flags)
        with os.fdopen(descriptor, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise BoundedCohortRejected(
            "bound attempt file could not be read") from exc
    if (len(raw) != expected["byte_count"] or
            _sha256(raw) != expected["sha256"]):
        raise BoundedCohortRejected(
            "bound attempt file changed during import")
    return raw


def _copy_inventory(source: Path, destination: Path, inventory) -> None:
    try:
        destination.mkdir(parents=True, exist_ok=True)
        for row in inventory:
            relative = row["relative_path"]
            if (not isinstance(relative, str) or not relative or
                    relative.startswith("/") or ".." in Path(relative).parts):
                raise ValueError("unsafe attempt inventory path")
            source_path = source / relative
            destination_path = destination / relative
            destination_path.parent.mkdir(parents=True, exist_ok=True)
            raw = _read_bound_file(source_path, row)
            EVIDENCE_FILES.write_bytes_new(os.fspath(destination_path), raw)
        for current, _directories, _files in os.walk(
                destination, topdown=False, followlinks=False):
            EVIDENCE_FILES.fsync_directory(current)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise BoundedCohortUnavailable(
            "complete bounded ring could not be imported content-bound") from exc
    if _inventory_tree(destination) != list(inventory):
        raise BoundedCohortRejected(
            "imported bounded ring attempt inventory changed")


def _resume_bindings(repo, environment):
    """Conservative producer-reuse boundary, never a completed-result read gate."""
    _sources, proposer_rows, proposer_digest = PROPOSAL_ADAPTER.snapshot_proposer_sources()
    (_implementation, _raw, implementation, components,
     _verifier_sources) = LOCAL_CAMPAIGN.snapshot_implementation()
    observed = RUNTIME.observe(environment, observation_context="first_positive_solver_process",
                               operational_timeout_seconds=None, repo=repo)
    runtimes = [RUNTIME.bind_observation(observed["body"], context) for context in (
        "first_positive_solver_process", LOCAL_CAMPAIGN.PRIMARY_CONTEXT, LOCAL_CAMPAIGN.CHILD_CONTEXT)]
    # These are the current control/archive owners in addition to the native
    # proposer and verifier component closures. No repository commit or tests,
    # unrelated documentation, branch name or clean-tree condition is involved.
    relatives = (_MODULE_RELATIVE, "prototype/autotqft/search/rings.py",
        "prototype/autotqft/search/scalar_attempt.py",
        "prototype/autotqft/completion/contract.py",
        "prototype/autotqft/evidence/scalar_batch.py",
        "prototype/autotqft/evidence/files.py")
    controls = []
    for relative in relatives:
        raw = Path(repo, relative).read_bytes()
        controls.append([relative, len(raw), _sha256(raw)])
    return {"proposer_snapshot": proposer_digest, "proposer_components": proposer_rows,
            "verifier_implementation": implementation, "verifier_components": list(components),
            "runtime_contracts": [REFERENCE.build(row["attestation_id"], RUNTIME.SCHEMA,
                _canonical_bytes(row)) for row in runtimes], "control_sources": controls}



def main(argv=None):
    parser = argparse.ArgumentParser(description="complete or read one frozen bounded cohort")
    parser.add_argument("--rank", required=True, type=int, choices=(2, 3, 4))
    commands = parser.add_subparsers(dest="command", required=True)
    run_parser = commands.add_parser("run")
    run_parser.add_argument("--output-dir", required=True)
    run_parser.add_argument("--prior-dir")
    reader = commands.add_parser("validate")
    reader.add_argument("result")
    args = parser.parse_args(argv)
    cohort = BoundedCohort(args.rank)
    if args.command == "run":
        result = cohort.run(output_dir=args.output_dir, prior_dir=args.prior_dir)
    else:
        path = Path(args.result).absolute()
        result = cohort.validate_result(_read_document(path), result_root=path.parent)
    print(f"bounded rank={args.rank} outcome={result['outcome']} "
          f"positive_NFR={len(result['identity_occurrences'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
