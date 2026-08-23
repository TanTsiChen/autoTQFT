#!/usr/bin/env python3
"""Durable evidence bundle and local capability for Kac rank-15 records.

The builder executes the frozen eleven-record source/profile, exact-N,
N-validity, and proposal-only canonicalization route once.  It persists every
subject, native-profile closure byte, N-validity projection, canonical
certificate, and four physical proof blobs.  A cross-process reopen repeats
the live source join, exact-N validity replay, and complete canonical
certificate validator, but it never invokes the canonical proposer.

Serialized bytes have no prepared-cohort or downstream authority.  Only a
successful build or full reopen returns the nonserializable process-local
``PreparedRecordCohort`` consumed by the fibre-only successor.  That local
capability says only that the exact eleven record inputs are prepared; it says
nothing about source truth, category equivalence, complete fibres, benchmark
completion, or any lifecycle decision.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import sys
import tempfile
from typing import Any, Mapping

import jsonschema

import based_ring_canonical_sat as CANONICAL
import canonical_identity as CI
import external_record_native_claim_profile as NATIVE
import external_record_native_claim_profile_kac as SOURCE_PRIMARY
import external_record_native_claim_profile_kac_independent as SOURCE_INDEPENDENT
import kac_rank15_external_feedback as FEEDBACK


SCHEMA = "kac-rank15-prepared-record-bundle@v2-candidate"
BUNDLE_PREFIX = "kac-rank15-prepared-record-bundle-sha256:"
ARTIFACT_PREFIX = "kac-rank15-prepared-artifact-sha256:"
BUNDLE_FILE = "kac_rank15_prepared_record_bundle_v2.json"
RECORD_COUNT = 11
PHYSICAL_BLOB_NAMES = (
    "lex-minimality.cnf",
    "lex-minimality.drup",
    "minimizer-completeness.cnf",
    "minimizer-completeness.drup",
)

HERE = Path(__file__).resolve().parent
REPO = str(HERE.parent)
SCHEMA_PATH = HERE / "schemas" / (
    "kac_rank15_prepared_record_bundle_v2_candidate.schema.json")
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)

SERIALIZED_AUTHORITY = (
    "serialized_exact_record_evidence_only_requires_full_replay_to_mint_"
    "one_process_local_prepared_cohort_no_fibre_or_downstream_authority")
_FALSE_AUTHORITIES = (
    "serialized_prepared_cohort_authority",
    "durable_replay_authority",
    "execution_provenance_authority",
    "source_truth_authority",
    "source_correctness_authority",
    "reproduction_authority",
    "complete_fibre_authority",
    "full_benchmark_completion_authority",
    "category_equivalence_authority",
    "external_mapping_authority",
    "record_disposition_authority",
    "external_error_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "novelty_authority",
    "scientific_authority",
)
_PRODUCTION_SEAL_TOKEN = object()
_SYNTHETIC_SEAL_TOKEN = object()
_PRODUCTION_MINT_TOKEN = object()
_NONPRODUCTION_TEST_TOKEN = object()

_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_PROGRESS_LANE = "kac_rank15_prepared_record_bundle_v2"
_PROGRESS_CONTEXTS = frozenset({"BUILD", "REOPEN"})
_PROGRESS_PHASES = frozenset({
    "RECORD_EVIDENCE",
    "CANONICAL_PROPOSER",
    "CANONICAL_VALIDATOR",
})
_PROGRESS_STATES = frozenset({"STARTED", "RETURNED"})


class KacRank15PreparedRecordRejected(ValueError):
    """A bundle, route, path, or process-local capability is malformed."""


class KacRank15PreparedRecordUnavailable(RuntimeError):
    """Required exact bytes, live sessions, or fresh output are unavailable."""


class KacRank15PreparedRecordDisagreement(RuntimeError):
    """Two exact completed components disagree."""


def _reject(message: str) -> None:
    raise KacRank15PreparedRecordRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record value is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    return CI.canonical_bytes(value)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _emit_operational_progress(
        *, context: str, phase: str, record_id: str, record_ordinal: int,
        state: str) -> None:
    """Best-effort stderr observation with no scientific control role."""
    try:
        if (
                context not in _PROGRESS_CONTEXTS or
                phase not in _PROGRESS_PHASES or
                state not in _PROGRESS_STATES or
                type(record_id) is not str or not record_id or
                type(record_ordinal) is not int or
                not 1 <= record_ordinal <= RECORD_COUNT):
            return
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": _PROGRESS_LANE,
            "context": context,
            "phase": phase,
            "unit_kind": "KAC_RECORD",
            "unit_id": record_id,
            "unit_ordinal": record_ordinal,
            "unit_count": RECORD_COUNT,
            "state": state,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(
            _PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        # Progress is intentionally unable to change a scientific execution.
        return


def _domain_id(prefix: str, domain: bytes, value: Any) -> str:
    return prefix + _PRODUCTION_SHA256(
        b"autoTQFT\0" + domain + b"\0" +
        _PRODUCTION_CANONICAL_BYTES(value))


def _bundle_id(body: dict[str, Any]) -> str:
    return _PRODUCTION_DOMAIN_ID(
        BUNDLE_PREFIX, b"kac-rank15-prepared-record-bundle@v2-candidate",
        body)


def _artifact_reference(
        artifact_schema: str, raw: bytes, *, media_type: str) -> dict[str, Any]:
    if (
            type(artifact_schema) is not str or not artifact_schema or
            type(raw) is not bytes or not raw or
            media_type not in {"application/json", "application/octet-stream"}):
        _reject("Kac prepared-record artifact metadata is malformed")
    digest = _PRODUCTION_SHA256(raw)
    identity = _PRODUCTION_DOMAIN_ID(
        ARTIFACT_PREFIX, b"kac-rank15-prepared-artifact@v2",
        {
            "artifact_schema": artifact_schema,
            "media_type": media_type,
            "byte_count": len(raw),
            "sha256": digest,
        })
    return {
        "artifact_id": identity,
        "artifact_schema": artifact_schema,
        "media_type": media_type,
        "relative_path": "artifacts/%s.blob" % identity.rsplit(":", 1)[1],
        "byte_count": len(raw),
        "sha256": digest,
    }


def _require_repository(repo: str = REPO) -> str:
    try:
        caller = os.path.realpath(os.fspath(repo))
        modules = (
            (__file__, "prototype/kac_rank15_prepared_record_bundle_v2.py"),
            (FEEDBACK.__file__, "prototype/kac_rank15_external_feedback.py"),
            (CANONICAL.__file__, "prototype/based_ring_canonical_sat.py"),
            (CI.__file__, "prototype/canonical_identity.py"),
            (NATIVE.__file__, "prototype/external_record_native_claim_profile.py"),
            (SOURCE_PRIMARY.__file__,
             "prototype/external_record_native_claim_profile_kac.py"),
            (SOURCE_INDEPENDENT.__file__,
             "prototype/external_record_native_claim_profile_kac_independent.py"),
        )
    except (AttributeError, TypeError, ValueError) as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record repository binding is malformed") from exc
    if caller != _FROZEN_REPOSITORY_ROOT:
        _reject("Kac prepared-record caller repository changed")
    for observed, relative in modules:
        if os.path.realpath(observed) != os.path.realpath(
                os.path.join(caller, *relative.split("/"))):
            _reject("Kac prepared-record module escaped the repository")
    expected_paths = (
        (SCHEMA_PATH, "prototype/schemas/"
         "kac_rank15_prepared_record_bundle_v2_candidate.schema.json"),
        (FEEDBACK.MANIFEST_PATH,
         "prototype/campaigns/kac_rank15_external_feedback_v1.json"),
        (FEEDBACK.SOURCE_REGISTRY_PATH, "sources/manifest.json"),
    )
    for observed, relative in expected_paths:
        if os.path.realpath(observed) != os.path.realpath(
                os.path.join(caller, *relative.split("/"))):
            _reject("Kac prepared-record fixed path escaped the repository")
    return caller


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        schema = CI.loads_exact_json(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record schema is unavailable or malformed") from exc
    return jsonschema.Draft202012Validator(schema)


def _safe_relative(root: str, relative: str) -> str:
    if (
            type(relative) is not str or not relative or
            os.path.isabs(relative) or "\\" in relative or
            any(part in ("", ".", "..") for part in relative.split("/"))):
        _reject("Kac prepared-record artifact locator is nonportable")
    direct = os.path.abspath(os.path.join(root, *relative.split("/")))
    resolved = os.path.realpath(direct)
    if (
            direct != resolved or os.path.commonpath([root, resolved]) != root or
            os.path.islink(direct) or not os.path.isfile(resolved)):
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record artifact is unavailable")
    return resolved


def _load_exact_bundle(path: str | Path) -> tuple[dict[str, Any], bytes, str]:
    try:
        direct = os.path.abspath(os.fspath(path))
        resolved = os.path.realpath(direct)
    except (TypeError, ValueError) as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record bundle path is malformed") from exc
    if (
            direct != resolved or os.path.islink(direct) or
            not os.path.isfile(resolved) or os.path.basename(direct) !=
                BUNDLE_FILE):
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record bundle is unavailable")
    try:
        raw = Path(resolved).read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record bundle could not be read") from exc
    except (UnicodeError, TypeError, ValueError) as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record bundle is not strict exact JSON") from exc
    if raw != _PRODUCTION_CANONICAL_BYTES(document):
        _reject("Kac prepared-record bundle is not canonical JSON")
    return document, raw, os.path.realpath(os.path.dirname(resolved))


def _load_artifact(root: str, reference: Mapping[str, Any]) -> bytes:
    if not isinstance(reference, dict):
        _reject("Kac prepared-record artifact reference is not an object")
    path = _PRODUCTION_SAFE_RELATIVE(root, reference.get("relative_path"))
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record artifact could not be read") from exc
    expected = _PRODUCTION_ARTIFACT_REFERENCE(
        reference.get("artifact_schema"), raw,
        media_type=reference.get("media_type"))
    if expected != reference:
        raise KacRank15PreparedRecordDisagreement(
            "Kac prepared-record artifact differs from its exact reference")
    if reference["media_type"] == "application/json":
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise KacRank15PreparedRecordRejected(
                "Kac prepared-record JSON artifact is malformed") from exc
        if raw != _PRODUCTION_CANONICAL_BYTES(document):
            _reject("Kac prepared-record JSON artifact is not canonical")
    return raw


def _artifact_document(root: str, reference: Mapping[str, Any]) -> Any:
    raw = _PRODUCTION_LOAD_ARTIFACT(root, reference)
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record artifact is not exact JSON") from exc


def _validate_serialized_bundle(
        document: Any, *, artifact_root: str, repo: str = REPO
        ) -> dict[str, Any]:
    root = _require_repository(repo)
    exact = _PRODUCTION_COPY_EXACT(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record schema rejected the bundle") from exc
    if exact["bundle_id"] != _PRODUCTION_BUNDLE_ID(exact["body"]):
        _reject("Kac prepared-record bundle ID does not bind its body")
    body = exact["body"]
    manifest = FEEDBACK.load_manifest()
    expected_records = manifest["body"]["cohort"]["records"]
    expected_ids = [row["record_id"] for row in expected_records]
    if (
            body["authority"] != SERIALIZED_AUTHORITY or
            body["record_count"] != RECORD_COUNT or
            body["ordered_record_ids"] != expected_ids or
            [row["record_id"] for row in body["records"]] != expected_ids or
            [row["record_ordinal"] for row in body["records"]] !=
                list(range(1, RECORD_COUNT + 1)) or
            body["authority_boundaries"] != {
                field: False for field in _FALSE_AUTHORITIES}):
        _reject("Kac prepared-record denominator or authority changed")
    artifact_root = os.path.realpath(os.fspath(artifact_root))
    if not os.path.isdir(artifact_root) or os.path.commonpath(
            [root, artifact_root]) == root:
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record artifact root is absent or inside the repo")
    manifest_raw = _PRODUCTION_LOAD_ARTIFACT(
        artifact_root, body["manifest"])
    registry_raw = _PRODUCTION_LOAD_ARTIFACT(
        artifact_root, body["source_registry"])
    try:
        live_manifest_raw = FEEDBACK.MANIFEST_PATH.read_bytes()
        live_registry_raw = FEEDBACK.SOURCE_REGISTRY_PATH.read_bytes()
    except OSError as exc:
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record live source pins are unavailable") from exc
    if (
            manifest_raw != live_manifest_raw or
            registry_raw != live_registry_raw or
            CI.loads_exact_json(manifest_raw.decode("utf-8")) != manifest):
        raise KacRank15PreparedRecordDisagreement(
            "Kac prepared-record manifest or source registry drifted")
    seen_source_ids = set()
    for stored, frozen in zip(body["records"], expected_records):
        if any(stored[field] != frozen[field] for field in (
                "record_id", "source_record_sha256",
                "source_fusion_field_sha256", "exact_subject_sha256")):
            raise KacRank15PreparedRecordDisagreement(
                "Kac prepared-record row differs from the frozen manifest")
        _PRODUCTION_LOAD_ARTIFACT(artifact_root, stored["source_profile"])
        _PRODUCTION_LOAD_ARTIFACT(
            artifact_root, stored["independent_replay"])
        subject = _PRODUCTION_ARTIFACT_DOCUMENT(
            artifact_root, stored["exact_subject"])
        logical = _PRODUCTION_ARTIFACT_DOCUMENT(
            artifact_root, stored["logical_n"])
        certificate = _PRODUCTION_ARTIFACT_DOCUMENT(
            artifact_root, stored["canonical_certificate"])
        if (
                _PRODUCTION_SHA256(_PRODUCTION_CANONICAL_BYTES(subject)) !=
                    stored["exact_subject_sha256"] or
                logical.get("id") != stored["n_validity"]["logical_n_id"] or
                certificate.get("canonical_payload") is None):
            _reject("Kac prepared-record mathematical artifact join changed")
        closure_ids = []
        for item in stored["source_artifact_closure"]:
            source_id = item["source_artifact_id"]
            if source_id in closure_ids:
                _reject("Kac prepared-record source closure repeats an ID")
            closure_ids.append(source_id)
            _PRODUCTION_LOAD_ARTIFACT(
                artifact_root, item["stored_artifact"])
            seen_source_ids.add((stored["record_id"], source_id))
        if closure_ids != sorted(closure_ids):
            _reject("Kac prepared-record source closure is not ordered")
        if set(stored["canonical_blobs"]) != set(PHYSICAL_BLOB_NAMES):
            _reject("Kac prepared-record canonical blob set changed")
        for name in PHYSICAL_BLOB_NAMES:
            _PRODUCTION_LOAD_ARTIFACT(
                artifact_root, stored["canonical_blobs"][name])
    if len(seen_source_ids) < RECORD_COUNT:
        _reject("Kac prepared-record source closure accounting is empty")
    return exact


def _independent_replay(candidate, independent, record_id: str) -> Any:
    replay = _PRODUCTION_INDEPENDENT_REPLAY(
        independent, candidate.profile_raw, candidate.artifact_closure())
    if (
            replay.get("source_record_id") != record_id or
            replay.get("capture_depth") != "FULL_S_AND_FUSION_REQUESTED" or
            replay.get("all_source_field_occurrences_accounted_once") is not
                True or
            replay.get("all_present_raw_occurrences_assigned_once") is not
                True or
            any(value is not False for key, value in replay.items()
                if key.endswith("authority_granted"))):
        _reject("Kac prepared-record independent source replay changed")
    return replay


def _canonical_summary(certificate: Mapping[str, Any]) -> dict[str, Any]:
    try:
        payload = certificate["canonical_payload"]
        automorphism_order = payload["automorphism_order"]
    except (KeyError, TypeError) as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record canonical certificate is malformed") from exc
    if type(automorphism_order) is not int or automorphism_order < 1:
        _reject("Kac prepared-record canonical automorphism order changed")
    return {
        "canonicalization_route": FEEDBACK.CANONICAL_ROUTE,
        "canonical_payload_sha256": _PRODUCTION_SHA256(
            _PRODUCTION_CANONICAL_BYTES(payload)),
        "canonical_automorphism_order": automorphism_order,
        "canonicalization_proposal_only": True,
        "category_equivalence_authority": False,
    }


def _record_evidence(
        record: Mapping[str, Any], primary, independent, *, propose: bool,
        record_ordinal: int,
        stored: Mapping[str, Any] | None = None,
        artifact_root: str | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    context = "BUILD" if propose else "REOPEN"
    record_id = record["record_id"]
    _PRODUCTION_EMIT_PROGRESS(
        context=context, phase="RECORD_EVIDENCE", record_id=record_id,
        record_ordinal=record_ordinal, state="STARTED")
    candidate = _PRODUCTION_PRIMARY_BUILD(primary, record_id)
    replay = _PRODUCTION_VALIDATE_INDEPENDENT_REPLAY(
        candidate, independent, record_id)
    subject = _PRODUCTION_SOURCE_SUBJECT(candidate, record)
    subject_raw = _PRODUCTION_CANONICAL_BYTES(subject)
    if _PRODUCTION_SHA256(subject_raw) != record["exact_subject_sha256"]:
        raise KacRank15PreparedRecordDisagreement(
            "Kac prepared-record exact subject differs from the manifest")
    validity = _PRODUCTION_N_VALIDITY(subject)
    logical = _PRODUCTION_LOGICAL_N(subject)
    if (
            validity != {
                "n_validity_outcome": "PROVED_VALID",
                "logical_n_id": logical["id"]}):
        _reject("Kac prepared-record N-validity projection changed")
    if propose:
        _PRODUCTION_EMIT_PROGRESS(
            context=context, phase="CANONICAL_PROPOSER", record_id=record_id,
            record_ordinal=record_ordinal, state="STARTED")
        certificate, blobs = _PRODUCTION_CANONICAL_PROPOSE(
            subject["labels"], subject["unit"], subject["N"])
        _PRODUCTION_EMIT_PROGRESS(
            context=context, phase="CANONICAL_PROPOSER", record_id=record_id,
            record_ordinal=record_ordinal, state="RETURNED")
    else:
        if stored is None or artifact_root is None:
            _reject("Kac prepared-record reopen omitted stored artifacts")
        certificate = _PRODUCTION_ARTIFACT_DOCUMENT(
            artifact_root, stored["canonical_certificate"])
        blobs = {
            name: _PRODUCTION_LOAD_ARTIFACT(
                artifact_root, stored["canonical_blobs"][name])
            for name in PHYSICAL_BLOB_NAMES
        }
    _PRODUCTION_EMIT_PROGRESS(
        context=context, phase="CANONICAL_VALIDATOR", record_id=record_id,
        record_ordinal=record_ordinal, state="STARTED")
    validated = _PRODUCTION_CANONICAL_VALIDATE(certificate, blobs)
    if _PRODUCTION_CANONICAL_BYTES(
            validated) != _PRODUCTION_CANONICAL_BYTES(certificate):
        raise KacRank15PreparedRecordDisagreement(
            "Kac prepared-record canonical validator changed its certificate")
    _PRODUCTION_EMIT_PROGRESS(
        context=context, phase="CANONICAL_VALIDATOR", record_id=record_id,
        record_ordinal=record_ordinal, state="RETURNED")
    evidence = {
        "candidate": candidate,
        "replay": replay,
        "subject": subject,
        "logical": logical,
        "validity": validity,
        "certificate": certificate,
        "blobs": blobs,
        "canonical_summary": _PRODUCTION_CANONICAL_SUMMARY(certificate),
    }
    prepared = {
        "record_id": record["record_id"],
        "source_record_sha256": record["source_record_sha256"],
        "source_fusion_field_sha256": record["source_fusion_field_sha256"],
        "exact_subject_sha256": record["exact_subject_sha256"],
        "subject": _PRODUCTION_COPY_EXACT(subject),
        "n_validity": _PRODUCTION_COPY_EXACT(validity),
        "canonical_summary": _PRODUCTION_COPY_EXACT(
            evidence["canonical_summary"]),
    }
    _PRODUCTION_EMIT_PROGRESS(
        context=context, phase="RECORD_EVIDENCE", record_id=record_id,
        record_ordinal=record_ordinal, state="RETURNED")
    return evidence, prepared


def _prepare_output_root(output_root: str, repo: str) -> str:
    if type(output_root) is not str or not output_root:
        _reject("Kac prepared-record output root is absent")
    direct = os.path.abspath(output_root)
    parent = os.path.realpath(os.path.dirname(direct))
    resolved = os.path.join(parent, os.path.basename(direct))
    if (
            direct != resolved or not os.path.isdir(parent) or
            os.path.lexists(direct) or
            os.path.commonpath([repo, resolved]) == repo):
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record output root must be fresh and outside repo")
    try:
        os.mkdir(resolved, 0o700)
        os.mkdir(os.path.join(resolved, "artifacts"), 0o700)
    except OSError as exc:
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record output root could not be created") from exc
    return resolved


def _write_new(path: str, raw: bytes) -> None:
    descriptor = None
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            descriptor = None
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    except FileExistsError as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record output appeared during publication") from exc
    except OSError as exc:
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record output could not be written") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)


def _write_artifact(
        root: str, artifact_schema: str, raw: bytes, *, media_type: str,
        written: dict[str, bytes]) -> dict[str, Any]:
    reference = _PRODUCTION_ARTIFACT_REFERENCE(
        artifact_schema, raw, media_type=media_type)
    prior = written.get(reference["artifact_id"])
    if prior is not None:
        if prior != raw:
            _reject("Kac prepared-record artifact address collision")
        return reference
    path = os.path.join(root, *reference["relative_path"].split("/"))
    _PRODUCTION_WRITE_NEW(path, raw)
    written[reference["artifact_id"]] = raw
    return reference


def _publish_bundle(root: str, document: dict[str, Any]) -> None:
    raw = _PRODUCTION_CANONICAL_BYTES(document)
    descriptor = None
    temporary = None
    try:
        descriptor, temporary = tempfile.mkstemp(
            prefix=".kac-rank15-prepared-v2-", dir=root)
        with os.fdopen(descriptor, "wb") as handle:
            descriptor = None
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        if Path(temporary).read_bytes() != raw:
            _reject("Kac prepared-record temporary bundle changed")
        os.link(temporary, os.path.join(root, BUNDLE_FILE))
    except FileExistsError as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record final bundle already exists") from exc
    except OSError as exc:
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record final bundle could not be published") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
        if temporary is not None:
            try:
                os.unlink(temporary)
            except OSError:
                pass


def _record_row(
        ordinal: int, record: Mapping[str, Any], evidence: Mapping[str, Any],
        root: str, written: dict[str, bytes]) -> dict[str, Any]:
    candidate = evidence["candidate"]
    profile = candidate.profile
    profile_raw = bytes(candidate.profile_raw)
    closure = candidate.artifact_closure()
    _PRODUCTION_VALIDATE_ARTIFACT_CLOSURE(profile, closure)
    source_closure = []
    for source_id in sorted(closure):
        source_closure.append({
            "source_artifact_id": source_id,
            "stored_artifact": _write_artifact(
                root, "kac-native-source-closure-byte@v2",
                closure[source_id], media_type="application/octet-stream",
                written=written),
        })
    certificate_raw = _PRODUCTION_CANONICAL_BYTES(evidence["certificate"])
    return {
        "record_ordinal": ordinal,
        "record_id": record["record_id"],
        "source_record_sha256": record["source_record_sha256"],
        "source_fusion_field_sha256": record["source_fusion_field_sha256"],
        "exact_subject_sha256": record["exact_subject_sha256"],
        "source_profile": _write_artifact(
            root, profile.get("schema", "kac-native-profile@opaque"),
            profile_raw, media_type="application/json", written=written),
        "source_artifact_closure": source_closure,
        "independent_replay": _write_artifact(
            root, "kac-independent-native-profile-replay@v2",
            _PRODUCTION_CANONICAL_BYTES(evidence["replay"]),
            media_type="application/json", written=written),
        "exact_subject": _write_artifact(
            root, "kac-rank15-exact-n-subject@v2",
            _PRODUCTION_CANONICAL_BYTES(evidence["subject"]),
            media_type="application/json", written=written),
        "logical_n": _write_artifact(
            root, evidence["logical"].get("schema", "logical-n@opaque"),
            _PRODUCTION_CANONICAL_BYTES(evidence["logical"]),
            media_type="application/json", written=written),
        "n_validity": _PRODUCTION_COPY_EXACT(evidence["validity"]),
        "canonical_certificate": _write_artifact(
            root, evidence["certificate"].get(
                "schema", "based-ring-canonical-certificate@opaque"),
            certificate_raw, media_type="application/json", written=written),
        "canonical_blobs": {
            name: _write_artifact(
                root, "based-ring-canonical-physical-blob:%s" % name,
                evidence["blobs"][name],
                media_type="application/octet-stream", written=written)
            for name in PHYSICAL_BLOB_NAMES
        },
        "canonical_summary": _PRODUCTION_COPY_EXACT(
            evidence["canonical_summary"]),
    }


def _bundle_document(
        manifest_reference, registry_reference, rows) -> dict[str, Any]:
    body = {
        "authority": SERIALIZED_AUTHORITY,
        "manifest": manifest_reference,
        "source_registry": registry_reference,
        "record_count": RECORD_COUNT,
        "ordered_record_ids": [row["record_id"] for row in rows],
        "records": rows,
        "counters": {
            "source_profile_build_count": RECORD_COUNT,
            "independent_source_replay_count": RECORD_COUNT,
            "exact_n_derivation_count": RECORD_COUNT,
            "n_validity_replay_count": RECORD_COUNT,
            "canonical_proposal_count": RECORD_COUNT,
            "canonical_validator_count": RECORD_COUNT,
            "canonical_physical_blob_count": RECORD_COUNT * 4,
            "complete_fibre_call_count": 0,
        },
        "execution_scope": {
            "complete_frozen_eleven_record_denominator": True,
            "source_order_and_occurrence_retained": True,
            "cross_process_reopen_replays_source_n_and_canonical_validator":
                True,
            "cross_process_reopen_calls_canonical_proposer": False,
            "sealed_process_local_capability_required": True,
            "prepared_subject_cache_profile": "UNACTIVATED_INTERFACE_ONLY",
        },
        "authority_boundaries": {
            field: False for field in _FALSE_AUTHORITIES},
    }
    return {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "bundle_id": _PRODUCTION_BUNDLE_ID(body),
        "body": body,
    }


class PreparedRecordCohort:
    """Nonserializable exact eleven-record input capability."""

    __slots__ = (
        "_prepared_raw", "_prepared_sha256", "_provenance", "_seal")

    def __init__(self, prepared, *, _token=None):
        if _token is _PRODUCTION_SEAL_TOKEN:
            provenance = "PRODUCTION_BUILD_OR_FULL_REOPEN"
            seal = _PRODUCTION_SEAL_TOKEN
        elif _token is _SYNTHETIC_SEAL_TOKEN:
            provenance = "NONPRODUCTION_SYNTHETIC_TEST_ONLY"
            seal = _SYNTHETIC_SEAL_TOKEN
        else:
            _reject("Kac prepared-record capability cannot be minted directly")
        raw = _PRODUCTION_CANONICAL_BYTES(_PRODUCTION_COPY_EXACT(prepared))
        object.__setattr__(self, "_prepared_raw", raw)
        object.__setattr__(self, "_prepared_sha256", _PRODUCTION_SHA256(raw))
        object.__setattr__(self, "_provenance", provenance)
        object.__setattr__(self, "_seal", seal)

    def __setattr__(self, _name, _value):
        raise TypeError("Kac prepared-record capability is immutable")

    def __reduce__(self):
        raise TypeError("Kac prepared-record capability is process-local")

    def __copy__(self):
        raise TypeError("Kac prepared-record capability is process-local")

    def __deepcopy__(self, _memo):
        raise TypeError("Kac prepared-record capability is process-local")

    @property
    def bundle_id(self) -> str:
        return _PRODUCTION_DECODE_PREPARED(self)["bundle_id"]

    @property
    def record_count(self) -> int:
        return len(_PRODUCTION_DECODE_PREPARED(self)["records"])

    @property
    def exact_prepared_cohort_local_authority(self) -> bool:
        _PRODUCTION_DECODE_PREPARED(self)
        return self._provenance == "PRODUCTION_BUILD_OR_FULL_REOPEN"


def _decode_prepared_capability(
        capability: PreparedRecordCohort, *,
        expected_provenance: str | None = None) -> dict[str, Any]:
    if type(capability) is not PreparedRecordCohort:
        _reject("Kac prepared-record capability is absent or malformed")
    try:
        raw = capability._prepared_raw
        digest = capability._prepared_sha256
        provenance = capability._provenance
        seal = capability._seal
    except AttributeError as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record capability is absent or malformed") from exc
    if (
            (provenance, seal) not in {
                ("PRODUCTION_BUILD_OR_FULL_REOPEN", _PRODUCTION_SEAL_TOKEN),
                ("NONPRODUCTION_SYNTHETIC_TEST_ONLY", _SYNTHETIC_SEAL_TOKEN),
            } or
            expected_provenance is not None and
                provenance != expected_provenance or
            type(raw) is not bytes or not raw or type(digest) is not str or
            digest != _PRODUCTION_SHA256(raw)):
        _reject("Kac prepared-record capability integrity changed")
    try:
        prepared = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise KacRank15PreparedRecordRejected(
            "Kac prepared-record capability bytes are malformed") from exc
    if (
            raw != _PRODUCTION_CANONICAL_BYTES(prepared) or
            not isinstance(prepared, dict) or
            set(prepared) != {"bundle_id", "records"} or
            len(prepared["records"]) != RECORD_COUNT or
            any(not isinstance(row, dict) or set(row) != {
                "record_id", "source_record_sha256",
                "source_fusion_field_sha256", "exact_subject_sha256",
                "subject", "n_validity", "canonical_summary"}
                for row in prepared["records"])):
        _reject("Kac prepared-record capability is absent or malformed")
    return prepared


def require_prepared_cohort(capability: PreparedRecordCohort) -> dict[str, Any]:
    """Accept only a capability minted by production build/full reopen."""
    return _PRODUCTION_DECODE_PREPARED(
        capability, expected_provenance="PRODUCTION_BUILD_OR_FULL_REOPEN")


def _require_synthetic_prepared_cohort(
        capability: PreparedRecordCohort, *, _token=None) -> dict[str, Any]:
    if _token is not _NONPRODUCTION_TEST_TOKEN:
        _reject("synthetic Kac prepared cohort lacks its private token")
    return _PRODUCTION_DECODE_PREPARED(
        capability, expected_provenance="NONPRODUCTION_SYNTHETIC_TEST_ONLY")


def _seal(
        bundle_id: str, records: list[dict[str, Any]], *, _token=None
        ) -> PreparedRecordCohort:
    if _token is not _PRODUCTION_MINT_TOKEN:
        _reject("Kac production prepared cohort lacks its internal mint token")
    return PreparedRecordCohort(
        {"bundle_id": bundle_id,
         "records": _PRODUCTION_COPY_EXACT(records)},
        _token=_PRODUCTION_SEAL_TOKEN)


def _seal_synthetic(
        bundle_id: str, records: list[dict[str, Any]], *, _token=None
        ) -> PreparedRecordCohort:
    if _token is not _NONPRODUCTION_TEST_TOKEN:
        _reject("synthetic Kac prepared cohort lacks its private mint token")
    return PreparedRecordCohort(
        {"bundle_id": bundle_id,
         "records": _PRODUCTION_COPY_EXACT(records)},
        _token=_SYNTHETIC_SEAL_TOKEN)


def _build_prepared_record_bundle_core(
        *, primary_session, independent_session, output_root: str, repo: str):
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    _PRODUCTION_SCHEMA_VALIDATOR()
    manifest = _PRODUCTION_LOAD_MANIFEST()
    _PRODUCTION_LIVE_SELECTION(primary_session, independent_session, manifest)
    output = _PRODUCTION_PREPARE_OUTPUT_ROOT(output_root, root)
    written: dict[str, bytes] = {}
    try:
        manifest_raw = FEEDBACK.MANIFEST_PATH.read_bytes()
        registry_raw = FEEDBACK.SOURCE_REGISTRY_PATH.read_bytes()
    except OSError as exc:
        raise KacRank15PreparedRecordUnavailable(
            "Kac prepared-record live pins could not be read") from exc
    manifest_reference = _PRODUCTION_WRITE_ARTIFACT(
        output, FEEDBACK.MANIFEST_SCHEMA, manifest_raw,
        media_type="application/octet-stream", written=written)
    registry_reference = _PRODUCTION_WRITE_ARTIFACT(
        output, "source-registry-exact-bytes@v2", registry_raw,
        media_type="application/octet-stream", written=written)
    rows = []
    prepared = []
    for ordinal, record in enumerate(
            manifest["body"]["cohort"]["records"], start=1):
        evidence, prepared_row = _PRODUCTION_RECORD_EVIDENCE(
            record, primary_session, independent_session, propose=True,
            record_ordinal=ordinal)
        rows.append(_PRODUCTION_RECORD_ROW(
            ordinal, record, evidence, output, written))
        prepared.append(prepared_row)
    document = _PRODUCTION_BUNDLE_DOCUMENT(
        manifest_reference, registry_reference, rows)
    _PRODUCTION_VALIDATE_SERIALIZED(
        document, artifact_root=output, repo=root)
    _PRODUCTION_PUBLISH_BUNDLE(output, document)
    reopened, raw, reopened_root = _PRODUCTION_LOAD_EXACT_BUNDLE(
        os.path.join(output, BUNDLE_FILE))
    if (
            reopened_root != output or reopened != document or
            raw != _PRODUCTION_CANONICAL_BYTES(document)):
        raise KacRank15PreparedRecordDisagreement(
            "Kac prepared-record published bundle changed")
    return document, _PRODUCTION_SEAL(
        document["bundle_id"], prepared, _token=_PRODUCTION_MINT_TOKEN)


def _reopen_prepared_record_bundle_core(
        *, bundle_path: str, artifact_root: str, primary_session,
        independent_session, repo: str):
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    _PRODUCTION_SCHEMA_VALIDATOR()
    document, _raw, observed_root = _PRODUCTION_LOAD_EXACT_BUNDLE(bundle_path)
    expected_root = os.path.realpath(os.fspath(artifact_root))
    if observed_root != expected_root:
        _reject("Kac prepared-record bundle and artifact roots disagree")
    exact = _PRODUCTION_VALIDATE_SERIALIZED(
        document, artifact_root=expected_root, repo=root)
    manifest = _PRODUCTION_LOAD_MANIFEST()
    _PRODUCTION_LIVE_SELECTION(primary_session, independent_session, manifest)
    prepared = []
    for ordinal, (stored, record) in enumerate(zip(
            exact["body"]["records"],
            manifest["body"]["cohort"]["records"]), start=1):
        evidence, prepared_row = _PRODUCTION_RECORD_EVIDENCE(
            record, primary_session, independent_session, propose=False,
            record_ordinal=ordinal, stored=stored,
            artifact_root=expected_root)
        candidate = evidence["candidate"]
        if bytes(candidate.profile_raw) != _PRODUCTION_LOAD_ARTIFACT(
                expected_root, stored["source_profile"]):
            raise KacRank15PreparedRecordDisagreement(
                "Kac prepared-record source profile changed on reopen")
        stored_closure = {
            item["source_artifact_id"]: _PRODUCTION_LOAD_ARTIFACT(
                expected_root, item["stored_artifact"])
            for item in stored["source_artifact_closure"]
        }
        if candidate.artifact_closure() != stored_closure:
            raise KacRank15PreparedRecordDisagreement(
                "Kac prepared-record source closure changed on reopen")
        exact_pairs = (
            (evidence["replay"], stored["independent_replay"]),
            (evidence["subject"], stored["exact_subject"]),
            (evidence["logical"], stored["logical_n"]),
            (evidence["certificate"], stored["canonical_certificate"]),
        )
        if any(
                _PRODUCTION_CANONICAL_BYTES(value) !=
                    _PRODUCTION_LOAD_ARTIFACT(expected_root, ref)
                for value, ref in exact_pairs):
            raise KacRank15PreparedRecordDisagreement(
                "Kac prepared-record replayed artifact changed")
        if (
                evidence["validity"] != stored["n_validity"] or
                evidence["canonical_summary"] != stored["canonical_summary"]):
            raise KacRank15PreparedRecordDisagreement(
                "Kac prepared-record replayed projection changed")
        prepared.append(prepared_row)
    return _PRODUCTION_SEAL(
        exact["bundle_id"], prepared, _token=_PRODUCTION_MINT_TOKEN)


# Freeze every scientific and persistence callpoint before exposing public APIs.
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_CANONICAL_BYTES = _canonical_bytes
_PRODUCTION_SHA256 = _sha256
_PRODUCTION_EMIT_PROGRESS = _emit_operational_progress
_PRODUCTION_DOMAIN_ID = _domain_id
_PRODUCTION_BUNDLE_ID = _bundle_id
_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_LOAD_MANIFEST = FEEDBACK.load_manifest
_PRODUCTION_LIVE_SELECTION = FEEDBACK._validate_live_selection
_PRODUCTION_PRIMARY_BUILD = SOURCE_PRIMARY.KacNativeClaimSession.build
_PRODUCTION_INDEPENDENT_REPLAY = (
    SOURCE_INDEPENDENT.KacNativeClaimReplaySession.replay)
_PRODUCTION_SOURCE_SUBJECT = FEEDBACK._source_subject
_PRODUCTION_N_VALIDITY = FEEDBACK._run_n_validity
_PRODUCTION_LOGICAL_N = FEEDBACK._logical_n
_PRODUCTION_CANONICAL_PROPOSE = CANONICAL.propose_certificate_bundle_untrusted
_PRODUCTION_CANONICAL_VALIDATE = CANONICAL.validate_certificate_bundle
_PRODUCTION_VALIDATE_INDEPENDENT_REPLAY = _independent_replay
_PRODUCTION_CANONICAL_SUMMARY = _canonical_summary
_PRODUCTION_ARTIFACT_REFERENCE = _artifact_reference
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_SAFE_RELATIVE = _safe_relative
_PRODUCTION_LOAD_ARTIFACT = _load_artifact
_PRODUCTION_ARTIFACT_DOCUMENT = _artifact_document
_PRODUCTION_VALIDATE_ARTIFACT_CLOSURE = NATIVE.validate_artifact_closure
_PRODUCTION_WRITE_NEW = _write_new
_PRODUCTION_DECODE_PREPARED = _decode_prepared_capability
_PRODUCTION_SEAL = _seal
_PRODUCTION_RECORD_EVIDENCE = _record_evidence
_PRODUCTION_PREPARE_OUTPUT_ROOT = _prepare_output_root
_PRODUCTION_WRITE_ARTIFACT = _write_artifact
_PRODUCTION_RECORD_ROW = _record_row
_PRODUCTION_BUNDLE_DOCUMENT = _bundle_document
_PRODUCTION_VALIDATE_SERIALIZED = _validate_serialized_bundle
_PRODUCTION_PUBLISH_BUNDLE = _publish_bundle
_PRODUCTION_LOAD_EXACT_BUNDLE = _load_exact_bundle
_PRODUCTION_BUILD_CORE = _build_prepared_record_bundle_core
_PRODUCTION_REOPEN_CORE = _reopen_prepared_record_bundle_core
_FROZEN_CALLPOINTS = (
    _copy_exact,
    _canonical_bytes,
    _sha256,
    _emit_operational_progress,
    _domain_id,
    _bundle_id,
    FEEDBACK.load_manifest,
    FEEDBACK._validate_live_selection,
    SOURCE_PRIMARY.KacNativeClaimSession.build,
    SOURCE_INDEPENDENT.KacNativeClaimReplaySession.replay,
    FEEDBACK._source_subject,
    FEEDBACK._run_n_validity,
    FEEDBACK._logical_n,
    CANONICAL.propose_certificate_bundle_untrusted,
    CANONICAL.validate_certificate_bundle,
    _independent_replay,
    _canonical_summary,
    FEEDBACK.N_ARTIFACT.decode_n_blob,
    FEEDBACK.CANONICAL_INTEGRATION.build_n_validity_admission,
    FEEDBACK.CANONICAL_INTEGRATION.replay_n_validity_admission,
    FEEDBACK._logical_n,
    _artifact_reference,
    _schema_validator,
    _safe_relative,
    _load_artifact,
    _artifact_document,
    NATIVE.validate_artifact_closure,
    _write_new,
    _decode_prepared_capability,
    _seal,
    _require_repository,
    _record_evidence,
    _prepare_output_root,
    _write_artifact,
    _record_row,
    _bundle_document,
    _validate_serialized_bundle,
    _publish_bundle,
    _load_exact_bundle,
    _build_prepared_record_bundle_core,
    _reopen_prepared_record_bundle_core,
)


def _require_callpoints_core(_expected=_FROZEN_CALLPOINTS) -> None:
    definitions = (
        _copy_exact,
        _canonical_bytes,
        _sha256,
        _emit_operational_progress,
        _domain_id,
        _bundle_id,
        FEEDBACK.load_manifest,
        FEEDBACK._validate_live_selection,
        SOURCE_PRIMARY.KacNativeClaimSession.build,
        SOURCE_INDEPENDENT.KacNativeClaimReplaySession.replay,
        FEEDBACK._source_subject,
        FEEDBACK._run_n_validity,
        FEEDBACK._logical_n,
        CANONICAL.propose_certificate_bundle_untrusted,
        CANONICAL.validate_certificate_bundle,
        _independent_replay,
        _canonical_summary,
        FEEDBACK.N_ARTIFACT.decode_n_blob,
        FEEDBACK.CANONICAL_INTEGRATION.build_n_validity_admission,
        FEEDBACK.CANONICAL_INTEGRATION.replay_n_validity_admission,
        FEEDBACK._logical_n,
        _artifact_reference,
        _schema_validator,
        _safe_relative,
        _load_artifact,
        _artifact_document,
        NATIVE.validate_artifact_closure,
        _write_new,
        _decode_prepared_capability,
        _seal,
        _require_repository,
        _record_evidence,
        _prepare_output_root,
        _write_artifact,
        _record_row,
        _bundle_document,
        _validate_serialized_bundle,
        _publish_bundle,
        _load_exact_bundle,
        _build_prepared_record_bundle_core,
        _reopen_prepared_record_bundle_core,
    )
    aliases = (
        _PRODUCTION_COPY_EXACT,
        _PRODUCTION_CANONICAL_BYTES,
        _PRODUCTION_SHA256,
        _PRODUCTION_EMIT_PROGRESS,
        _PRODUCTION_DOMAIN_ID,
        _PRODUCTION_BUNDLE_ID,
        _PRODUCTION_LOAD_MANIFEST,
        _PRODUCTION_LIVE_SELECTION,
        _PRODUCTION_PRIMARY_BUILD,
        _PRODUCTION_INDEPENDENT_REPLAY,
        _PRODUCTION_SOURCE_SUBJECT,
        _PRODUCTION_N_VALIDITY,
        _PRODUCTION_LOGICAL_N,
        _PRODUCTION_CANONICAL_PROPOSE,
        _PRODUCTION_CANONICAL_VALIDATE,
        _PRODUCTION_VALIDATE_INDEPENDENT_REPLAY,
        _PRODUCTION_CANONICAL_SUMMARY,
        FEEDBACK._PRODUCTION_N_DECODE,
        FEEDBACK._PRODUCTION_N_BUILD_ADMISSION,
        FEEDBACK._PRODUCTION_N_REPLAY_ADMISSION,
        FEEDBACK._PRODUCTION_LOGICAL_N,
        _PRODUCTION_ARTIFACT_REFERENCE,
        _PRODUCTION_SCHEMA_VALIDATOR,
        _PRODUCTION_SAFE_RELATIVE,
        _PRODUCTION_LOAD_ARTIFACT,
        _PRODUCTION_ARTIFACT_DOCUMENT,
        _PRODUCTION_VALIDATE_ARTIFACT_CLOSURE,
        _PRODUCTION_WRITE_NEW,
        _PRODUCTION_DECODE_PREPARED,
        _PRODUCTION_SEAL,
        _PRODUCTION_REQUIRE_REPOSITORY,
        _PRODUCTION_RECORD_EVIDENCE,
        _PRODUCTION_PREPARE_OUTPUT_ROOT,
        _PRODUCTION_WRITE_ARTIFACT,
        _PRODUCTION_RECORD_ROW,
        _PRODUCTION_BUNDLE_DOCUMENT,
        _PRODUCTION_VALIDATE_SERIALIZED,
        _PRODUCTION_PUBLISH_BUNDLE,
        _PRODUCTION_LOAD_EXACT_BUNDLE,
        _PRODUCTION_BUILD_CORE,
        _PRODUCTION_REOPEN_CORE,
    )
    if (
            len(definitions) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                definitions, _expected)) or
            any(actual is not expected for actual, expected in zip(
                aliases, _expected))):
        _reject("Kac prepared-record production callpoint binding changed")


def _seal_guard(core):
    def guard() -> None:
        if (
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            _reject("Kac prepared-record guard binding changed")
        core()
    return guard


_require_production_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_production_callpoints


def _make_public_build(core, guard):
    def public(
            *, primary_session: SOURCE_PRIMARY.KacNativeClaimSession,
            independent_session: SOURCE_INDEPENDENT.KacNativeClaimReplaySession,
            output_root: str, repo: str = REPO):
        """Build all eleven records once and return a local capability."""
        if (
                build_prepared_record_bundle is not public or
                _PRODUCTION_PUBLIC_BUILD is not public):
            _reject("Kac prepared-record public build binding changed")
        guard()
        return core(
            primary_session=primary_session,
            independent_session=independent_session,
            output_root=output_root, repo=repo)
    return public


build_prepared_record_bundle = _make_public_build(
    _PRODUCTION_BUILD_CORE, _PRODUCTION_GUARD)
_PRODUCTION_PUBLIC_BUILD = build_prepared_record_bundle


def _make_public_reopen(core, guard):
    def public(
            *, bundle_path: str, artifact_root: str,
            primary_session: SOURCE_PRIMARY.KacNativeClaimSession,
            independent_session: SOURCE_INDEPENDENT.KacNativeClaimReplaySession,
            repo: str = REPO) -> PreparedRecordCohort:
        """Replay source/N/validator without invoking the proposer."""
        if (
                reopen_prepared_record_bundle is not public or
                _PRODUCTION_PUBLIC_REOPEN is not public):
            _reject("Kac prepared-record public reopen binding changed")
        guard()
        return core(
            bundle_path=bundle_path, artifact_root=artifact_root,
            primary_session=primary_session,
            independent_session=independent_session, repo=repo)
    return public


reopen_prepared_record_bundle = _make_public_reopen(
    _PRODUCTION_REOPEN_CORE, _PRODUCTION_GUARD)
_PRODUCTION_PUBLIC_REOPEN = reopen_prepared_record_bundle


def _nonproduction_seal_prepared(records, *, _token=None):
    """Private synthetic seam; it grants no production provenance."""
    if _token is not _NONPRODUCTION_TEST_TOKEN:
        _reject("synthetic Kac prepared cohort lacks its private token")
    exact = _PRODUCTION_COPY_EXACT(records)
    if not isinstance(exact, list) or len(exact) != RECORD_COUNT:
        _reject("synthetic Kac prepared cohort changed denominator")
    return _seal_synthetic(
        "synthetic-kac-rank15-prepared-bundle", exact,
        _token=_NONPRODUCTION_TEST_TOKEN)
