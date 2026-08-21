#!/usr/bin/env python3
"""Rank-three three-database actions over a sealed historical replay batch.

This versioned successor leaves the original generic batch, action executor,
action schema, and the rank-four inactive registration byte-for-byte intact.
It reuses the reviewed rank-three planning, receipt, fibre, coverage, atomic
publication, and replay primitives.  The only new claim-bearing input is the
sealed ``1508504`` historical-replay capability.
"""

from __future__ import annotations

import hashlib
import os
from typing import Any, Callable

import jsonschema

import canonical_identity as CI
import solver_verifier_bounded_rank3_historical_replay as HISTORICAL
import solver_verifier_bounded_three_database_action_executor as BASE


SCHEMA = (
    "bounded-rank3-historical-three-database-action-dossier@v1-candidate")
DOSSIER_FILE = (
    "bounded_rank3_historical_three_database_action_dossier.json")
AUTHORITY = BASE.AUTHORITY

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "bounded_rank3_historical_three_database_action_dossier_v1_candidate."
    "schema.json")
_IMPLEMENTATION_FILES = (
    "prototype/"
    "solver_verifier_bounded_rank3_historical_three_database_action_executor.py",
    "prototype/schemas/"
    "bounded_rank3_historical_three_database_action_dossier_v1_candidate."
    "schema.json",
    "prototype/solver_verifier_bounded_rank3_historical_replay.py",
    "prototype/solver_verifier_bounded_rank3_historical_replay_child.py",
    "prototype/schemas/"
    "bounded_rank3_1508504_historical_replay_receipt_v1_candidate.schema.json",
    "prototype/solver_verifier_bounded_candidate_batch.py",
    "prototype/causal_discovery_bounded_rank3_runner.py",
    "prototype/causal_discovery_bounded_scientific_projection.py",
    "prototype/solver_verifier_bounded_three_database_action_executor.py",
    "prototype/schemas/"
    "bounded_three_database_action_dossier_v1_candidate.schema.json",
    "prototype/solver_verifier_rank2_three_database_action_executor.py",
    "prototype/solver_verifier_three_database_reference_scope.py",
    "prototype/solver_verifier_complete_based_ring_isomorphism.py",
    "prototype/"
    "solver_verifier_complete_based_ring_isomorphism_independent.py",
    "prototype/source_universe.py",
)
_NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN = object()


class HistoricalRank3ActionRejected(ValueError):
    """A sealed batch, action document, join, or output is malformed."""


class HistoricalRank3ActionUnavailable(RuntimeError):
    """A replay runtime, reference artifact, fibre, or output is unavailable."""


class HistoricalRank3ActionDisagreement(RuntimeError):
    """Individually valid historical/action components disagree."""


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise HistoricalRank3ActionRejected(
            "historical rank-three action is not exact JSON") from exc


def _canonical_bytes(value: Any) -> bytes:
    return CI.canonical_bytes(value)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _dossier_id(body: dict[str, Any]) -> str:
    return "bounded-rank3-historical-three-db-action-sha256-" + _sha256(
        b"autoTQFT\0bounded-rank3-historical-three-db-action@v1\0" +
        _canonical_bytes(body))


def _require_repository(repo: str) -> str:
    try:
        root = os.path.realpath(os.fspath(repo))
        roots = (
            os.path.realpath(REPO), os.path.realpath(HISTORICAL.REPO),
            os.path.realpath(BASE.REPO),
            os.path.dirname(os.path.dirname(os.path.realpath(__file__))),
            os.path.dirname(os.path.dirname(
                os.path.realpath(HISTORICAL.__file__))),
            os.path.dirname(os.path.dirname(os.path.realpath(BASE.__file__))),
        )
    except (AttributeError, TypeError, ValueError) as exc:
        raise HistoricalRank3ActionRejected(
            "historical action repository is malformed") from exc
    if root != roots[0] or any(item != roots[0] for item in roots):
        raise HistoricalRank3ActionRejected(
            "historical action modules do not share the caller repository")
    return root


def _implementation_binding(repo: str):
    try:
        files = _PRODUCTION_BASE_FILE_BINDINGS(repo, _IMPLEMENTATION_FILES)
    except BASE.BoundedThreeDatabaseActionUnavailable as exc:
        raise HistoricalRank3ActionUnavailable(str(exc)) from exc
    return {
        "profile": (
            "bounded-rank3-historical-three-database-action-executor@"
            "candidate-v1"),
        "files": files,
        "complete_transitive_component_closure_claimed": False,
    }


def _schema_validator():
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            schema = CI.loads_exact_json(handle.read().decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise HistoricalRank3ActionUnavailable(
            "historical action schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _from_base(base_document, candidate, repo):
    body = _copy_exact(base_document["body"])
    body["implementation"] = _PRODUCTION_IMPLEMENTATION_BINDING(repo)
    body["candidate_validation_profile"] = HISTORICAL.LEGACY_PROFILE
    body["candidate_historical_replay"] = _copy_exact(
        candidate["historical_replay_receipt"])
    body["candidate_historical_replay_implementation"] = _copy_exact(
        candidate["historical_replay_implementation"])
    return {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "dossier_id": _dossier_id(body),
        "body": body,
    }


def _base_action_projection_core(document, *, repo: str = REPO):
    exact = _copy_exact(document)
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(exact)
    except jsonschema.ValidationError as exc:
        raise HistoricalRank3ActionRejected(
            "historical action schema rejected the document") from exc
    body = _copy_exact(exact["body"])
    body.pop("candidate_validation_profile")
    body.pop("candidate_historical_replay")
    body.pop("candidate_historical_replay_implementation")
    body["implementation"] = _PRODUCTION_BASE_IMPLEMENTATION_BINDING(root)
    return {
        "schema": BASE.SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "dossier_id": _PRODUCTION_BASE_DOSSIER_ID(body),
        "body": body,
    }


def _translate_historical(exc: Exception):
    if isinstance(exc, HISTORICAL.HistoricalRank3ReplayUnavailable):
        return HistoricalRank3ActionUnavailable(str(exc))
    if isinstance(exc, HISTORICAL.HistoricalRank3ReplayDisagreement):
        return HistoricalRank3ActionDisagreement(str(exc))
    return HistoricalRank3ActionRejected(str(exc))


def _translate_base(exc: Exception):
    if isinstance(exc, (
            BASE.BoundedThreeDatabaseActionUnavailable,
            BASE.LEGACY.Rank2ThreeDatabaseActionUnavailable)):
        return HistoricalRank3ActionUnavailable(str(exc))
    if isinstance(exc, (
            BASE.BoundedThreeDatabaseActionDisagreement,
            BASE.LEGACY.Rank2ThreeDatabaseActionDisagreement)):
        return HistoricalRank3ActionDisagreement(str(exc))
    return HistoricalRank3ActionRejected(str(exc))


def _require_candidate_snapshot(candidate, repo):
    try:
        current = _PRODUCTION_HISTORICAL_IMPLEMENTATION_BINDING(repo)
    except (HISTORICAL.HistoricalRank3ReplayRejected,
            HISTORICAL.HistoricalRank3ReplayUnavailable,
            HISTORICAL.HistoricalRank3ReplayDisagreement) as exc:
        raise _translate_historical(exc) from exc
    if (
            candidate.get("historical_replay_implementation") != current or
            len(current) != len(HISTORICAL._BRIDGE_IMPLEMENTATION_FILES)):
        raise HistoricalRank3ActionDisagreement(
            "historical candidate capability implementation bytes drifted")
    return _copy_exact(current)


def _require_candidate(capability, repo):
    try:
        candidate = _PRODUCTION_HISTORICAL_REQUIRE(capability)
    except (HISTORICAL.HistoricalRank3ReplayRejected,
            HISTORICAL.HistoricalRank3ReplayUnavailable,
            HISTORICAL.HistoricalRank3ReplayDisagreement) as exc:
        raise _translate_historical(exc) from exc
    _PRODUCTION_REQUIRE_CANDIDATE_SNAPSHOT(candidate, repo)
    return candidate


def _prepare_reference(candidate, reference_scope_path, artifact_roots, repo):
    try:
        return _PRODUCTION_REFERENCE_PREPARE(
            reference_scope_path, artifact_roots,
            [row["exact_rank"] for row in candidate["groups"]], repo)
    except (BASE.LEGACY.Rank2ThreeDatabaseActionRejected,
            BASE.LEGACY.Rank2ThreeDatabaseActionUnavailable,
            BASE.LEGACY.Rank2ThreeDatabaseActionDisagreement) as exc:
        raise _translate_base(exc) from exc


def _validate_prepared_document(
        document, candidate, reference, *, repo, replay,
        validate_fibre: Callable | None = None,
        replay_fibre: Callable | None = None):
    snapshot = _PRODUCTION_REQUIRE_CANDIDATE_SNAPSHOT(candidate, repo)
    exact = _copy_exact(document)
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(exact)
    except jsonschema.ValidationError as exc:
        raise HistoricalRank3ActionRejected(
            "historical action schema rejected the document") from exc
    try:
        receipt = _PRODUCTION_HISTORICAL_VALIDATE_RECEIPT(
            exact["body"]["candidate_historical_replay"])
    except (HISTORICAL.HistoricalRank3ReplayRejected,
            HISTORICAL.HistoricalRank3ReplayUnavailable,
            HISTORICAL.HistoricalRank3ReplayDisagreement) as exc:
        raise _translate_historical(exc) from exc
    if (
            exact["dossier_id"] != _dossier_id(exact["body"]) or
            exact["body"]["implementation"] !=
                _PRODUCTION_IMPLEMENTATION_BINDING(repo) or
            exact["body"]["candidate_validation_profile"] !=
                HISTORICAL.LEGACY_PROFILE or
            exact["body"]["candidate_historical_replay_implementation"] !=
                snapshot or
            receipt != candidate["historical_replay_receipt"] or
            receipt["body"]["result"] != candidate["reference"] or
            exact["body"]["execution_topology"][
                "candidate_result_full_reopen_count"] != 1):
        raise HistoricalRank3ActionRejected(
            "historical action lost its replay/candidate causal join")
    base_document = _PRODUCTION_BASE_PROJECTION_CORE(exact, repo=repo)
    try:
        validated_base = _PRODUCTION_BASE_VALIDATE_PREPARED(
            base_document, candidate, reference, repo=repo, replay=replay,
            validate_fibre=validate_fibre, replay_fibre=replay_fibre)
    except (BASE.BoundedThreeDatabaseActionRejected,
            BASE.BoundedThreeDatabaseActionUnavailable,
            BASE.BoundedThreeDatabaseActionDisagreement) as exc:
        raise _translate_base(exc) from exc
    expected = _from_base(validated_base, candidate, repo)
    if exact != expected:
        raise HistoricalRank3ActionRejected(
            "historical action differs from its exact base projection")
    if _PRODUCTION_REQUIRE_CANDIDATE_SNAPSHOT(candidate, repo) != snapshot:
        raise HistoricalRank3ActionDisagreement(
            "historical candidate implementation drifted during validation")
    return exact


def _make_execution_authority(validate_document):
    reference_token = object()
    witness_token = object()
    execution_token = object()
    reference_seal = object()
    witness_seal = object()
    execution_seal = object()

    def freeze_state(value):
        if value is None or type(value) in (bool, int, str):
            return {"type": "atom", "value": value}
        if type(value) is bytes:
            return {"type": "bytes", "hex": value.hex()}
        if type(value) in (list, tuple):
            return {
                "type": "list" if type(value) is list else "tuple",
                "items": [freeze_state(item) for item in value],
            }
        if type(value) is dict:
            items = [
                [freeze_state(key), freeze_state(item)]
                for key, item in value.items()]
            items.sort(key=lambda row: _canonical_bytes(row[0]))
            return {"type": "dict", "items": items}
        raise HistoricalRank3ActionRejected(
            "historical action evidence contains an unsupported value")

    def thaw_state(value):
        kind = value["type"]
        if kind == "atom":
            return value["value"]
        if kind == "bytes":
            try:
                return bytes.fromhex(value["hex"])
            except (TypeError, ValueError) as exc:
                raise HistoricalRank3ActionRejected(
                    "historical action evidence bytes are malformed") from exc
        if kind in ("list", "tuple"):
            items = [thaw_state(item) for item in value["items"]]
            return items if kind == "list" else tuple(items)
        if kind == "dict":
            result = {}
            for key, item in value["items"]:
                thawed_key = thaw_state(key)
                if thawed_key in result:
                    raise HistoricalRank3ActionRejected(
                        "historical action evidence repeats a mapping key")
                result[thawed_key] = thaw_state(item)
            return result
        raise HistoricalRank3ActionRejected(
            "historical action evidence has an unknown exact type")

    def state_bytes(value):
        return _canonical_bytes(freeze_state(value))

    def parse_state(raw):
        if type(raw) is not bytes:
            raise HistoricalRank3ActionRejected(
                "historical action evidence is not immutable bytes")
        try:
            frozen = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise HistoricalRank3ActionRejected(
                "historical action evidence is malformed") from exc
        if _canonical_bytes(frozen) != raw:
            raise HistoricalRank3ActionRejected(
                "historical action evidence is noncanonical")
        return thaw_state(frozen)

    def parse_document(raw):
        if type(raw) is not bytes:
            raise HistoricalRank3ActionRejected(
                "historical action document is not immutable bytes")
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise HistoricalRank3ActionRejected(
                "historical action document bytes are malformed") from exc
        if _canonical_bytes(document) != raw:
            raise HistoricalRank3ActionRejected(
                "historical action document bytes are noncanonical")
        return document

    class ReferenceEvidence:
        __slots__ = (
            "_candidate_capability", "_candidate_state_bytes",
            "_reference_state_bytes", "_scope_capability", "_seal")

        def __init__(
                self, candidate_capability, candidate, reference, *,
                _token=None):
            if _token is not reference_token:
                raise HistoricalRank3ActionRejected(
                    "reference evidence cannot be minted directly")
            scope = reference.get("scope")
            if type(scope) is not _PRODUCTION_REFERENCE_SCOPE_TYPE:
                raise HistoricalRank3ActionRejected(
                    "production reference evidence lacks its scope capability")
            reference_state = dict(reference)
            reference_state.pop("scope")
            object.__setattr__(
                self, "_candidate_capability", candidate_capability)
            object.__setattr__(
                self, "_candidate_state_bytes", state_bytes(candidate))
            object.__setattr__(
                self, "_reference_state_bytes", state_bytes(reference_state))
            object.__setattr__(self, "_scope_capability", scope)
            object.__setattr__(self, "_seal", reference_seal)

        def __setattr__(self, _name, _value):
            raise AttributeError("reference evidence is immutable")

        def __delattr__(self, _name):
            raise AttributeError("reference evidence is immutable")

        def __reduce__(self):
            raise TypeError("reference evidence is process-local")

    class ValidationWitness:
        __slots__ = (
            "_candidate_capability", "_reference_evidence",
            "_document_bytes", "_base_document_bytes", "_seal")

        def __init__(
                self, candidate_capability, reference_evidence,
                document, base_document, *, _token=None):
            if _token is not witness_token:
                raise HistoricalRank3ActionRejected(
                    "validation witness cannot be minted directly")
            object.__setattr__(
                self, "_candidate_capability", candidate_capability)
            object.__setattr__(
                self, "_reference_evidence", reference_evidence)
            object.__setattr__(
                self, "_document_bytes", _canonical_bytes(document))
            object.__setattr__(
                self, "_base_document_bytes", _canonical_bytes(base_document))
            object.__setattr__(self, "_seal", witness_seal)

        def __setattr__(self, _name, _value):
            raise AttributeError("validation witnesses are immutable")

        def __delattr__(self, _name):
            raise AttributeError("validation witnesses are immutable")

        def __reduce__(self):
            raise TypeError("validation witnesses are process-local")

    class HistoricalRank3ActionExecution:
        """Sealed process-local result of one causal action validation."""

        __slots__ = ("_witness", "_document_bytes", "_seal")

        def __init__(self, witness, document, *, _token=None):
            if _token is not execution_token:
                raise HistoricalRank3ActionRejected(
                    "historical action execution cannot be minted directly")
            object.__setattr__(self, "_witness", witness)
            object.__setattr__(
                self, "_document_bytes", _canonical_bytes(document))
            object.__setattr__(self, "_seal", execution_seal)

        def __setattr__(self, _name, _value):
            raise AttributeError(
                "historical action execution is immutable after construction")

        def __delattr__(self, _name):
            raise AttributeError(
                "historical action execution is immutable after construction")

        def __reduce__(self):
            raise TypeError("historical action execution is process-local")

    def prepare_reference_capability(
            candidate_capability, reference_scope_path, artifact_roots, repo):
        candidate = _PRODUCTION_REQUIRE_CANDIDATE(candidate_capability, repo)
        reference = _PRODUCTION_PREPARE_REFERENCE(
            candidate, reference_scope_path, artifact_roots, repo)
        return ReferenceEvidence(
            candidate_capability, candidate, reference,
            _token=reference_token)

    def require_reference_capability(
            capability, candidate_capability, repo):
        if (
                type(capability) is not ReferenceEvidence or
                capability._seal is not reference_seal or
                capability._candidate_capability is not candidate_capability or
                type(capability._scope_capability) is not
                    _PRODUCTION_REFERENCE_SCOPE_TYPE):
            raise HistoricalRank3ActionRejected(
                "production reference evidence is absent")
        candidate = _PRODUCTION_REQUIRE_CANDIDATE(candidate_capability, repo)
        if state_bytes(candidate) != capability._candidate_state_bytes:
            raise HistoricalRank3ActionDisagreement(
                "historical candidate changed after reference preparation")
        reference_state = parse_state(capability._reference_state_bytes)
        scope = capability._scope_capability
        try:
            if (
                    scope.document != reference_state["document"] or
                    scope.raw_bytes != reference_state["raw"]):
                raise HistoricalRank3ActionDisagreement(
                    "reference scope capability changed after preparation")
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            raise HistoricalRank3ActionRejected(
                "reference scope capability is malformed") from exc
        reference_state["scope"] = scope
        return candidate, reference_state

    def validate_prepared(
            document, candidate_capability, reference_evidence, *, repo,
            replay, validate_fibre=None, replay_fibre=None):
        candidate, reference = require_reference_capability(
            reference_evidence, candidate_capability, repo)
        exact = validate_document(
            document, candidate, reference, repo=repo, replay=replay,
            validate_fibre=validate_fibre, replay_fibre=replay_fibre)
        base_document = _PRODUCTION_BASE_PROJECTION_CORE(exact, repo=repo)
        return ValidationWitness(
            candidate_capability, reference_evidence, exact, base_document,
            _token=witness_token)

    def require_witness(witness):
        if (
                type(witness) is not ValidationWitness or
                witness._seal is not witness_seal):
            raise HistoricalRank3ActionRejected(
                "production validation witness is absent")
        candidate, reference = require_reference_capability(
            witness._reference_evidence,
            witness._candidate_capability, REPO)
        document = parse_document(witness._document_bytes)
        base_document = parse_document(witness._base_document_bytes)
        try:
            _PRODUCTION_SCHEMA_VALIDATOR().validate(document)
            _PRODUCTION_BASE_SCHEMA_VALIDATOR().validate(base_document)
            receipt = _PRODUCTION_HISTORICAL_VALIDATE_RECEIPT(
                candidate["historical_replay_receipt"])
        except jsonschema.ValidationError as exc:
            raise HistoricalRank3ActionRejected(
                "historical action witness schema validation failed") from exc
        except (HISTORICAL.HistoricalRank3ReplayRejected,
                HISTORICAL.HistoricalRank3ReplayUnavailable,
                HISTORICAL.HistoricalRank3ReplayDisagreement) as exc:
            raise _translate_historical(exc) from exc
        projected = _PRODUCTION_BASE_PROJECTION_CORE(document, repo=REPO)
        reconstructed = _PRODUCTION_FROM_BASE(base_document, candidate, REPO)
        snapshot = _PRODUCTION_REQUIRE_CANDIDATE_SNAPSHOT(candidate, REPO)
        if (
                receipt != candidate["historical_replay_receipt"] or
                receipt["body"]["result"] != candidate["reference"] or
                document["body"]["candidate_historical_replay"] != receipt or
                document["body"][
                    "candidate_historical_replay_implementation"] != snapshot or
                document["body"]["candidate_result"] !=
                    candidate["reference"] or
                document["body"]["reference_scope"] !=
                    reference["reference"] or
                document["body"]["implementation"] !=
                    _PRODUCTION_IMPLEMENTATION_BINDING(REPO) or
                document["dossier_id"] != _dossier_id(document["body"]) or
                projected != base_document or reconstructed != document):
            raise HistoricalRank3ActionRejected(
                "historical action witness lost its exact causal joins")
        return document

    def seal_execution(witness):
        document = require_witness(witness)
        return HistoricalRank3ActionExecution(
            witness, document, _token=execution_token)

    def require_execution(capability):
        if (
                type(capability) is not HistoricalRank3ActionExecution or
                capability._seal is not execution_seal):
            raise HistoricalRank3ActionRejected(
                "production historical action execution is absent")
        document = require_witness(capability._witness)
        if _canonical_bytes(document) != capability._document_bytes:
            raise HistoricalRank3ActionRejected(
                "historical action execution differs from its witness")
        return _copy_exact(document)

    return (
        HistoricalRank3ActionExecution, prepare_reference_capability,
        require_reference_capability, validate_prepared, seal_execution,
        require_execution)


(HistoricalRank3ActionExecution, _prepare_reference_execution,
 _require_reference_execution, _validate_prepared, _seal_execution,
 _require_execution_core) = _make_execution_authority(
     _validate_prepared_document)

_PRODUCTION_EXECUTION_TYPE = HistoricalRank3ActionExecution


_PRODUCTION_HISTORICAL_REQUIRE = HISTORICAL.require_candidate_batch
_PRODUCTION_HISTORICAL_VALIDATE_RECEIPT = HISTORICAL.validate_receipt
_PRODUCTION_HISTORICAL_IMPLEMENTATION_BINDING = (
    HISTORICAL._bridge_implementation_binding)
_PRODUCTION_HISTORICAL_GUARD = HISTORICAL._require_production_callpoints
_PRODUCTION_BASE_GUARD = BASE._require_production_callpoints
_PRODUCTION_BASE_REQUIRE_REPOSITORY = BASE._require_repository
_PRODUCTION_BASE_FILE_BINDINGS = BASE._file_bindings
_PRODUCTION_BASE_IMPLEMENTATION_BINDING = BASE._implementation_binding
_PRODUCTION_BASE_DOSSIER_ID = BASE._dossier_id
_PRODUCTION_REFERENCE_PREPARE = BASE._PRODUCTION_REFERENCE_PREPARE
_PRODUCTION_BASE_PLAN = BASE._plan
_PRODUCTION_BASE_EXECUTE = BASE._execute_pairs
_PRODUCTION_BASE_DOCUMENT = BASE._document
_PRODUCTION_BASE_VALIDATE_PREPARED = BASE._validate_prepared_dossier
_PRODUCTION_BASE_GUARD_OUTPUT = BASE._guard_output
_PRODUCTION_BASE_PUBLISH = BASE._publish_atomic
_PRODUCTION_BASE_LOAD_EXACT = BASE._load_exact
_PRODUCTION_BASE_SCHEMA_VALIDATOR = BASE._schema_validator
_PRODUCTION_REFERENCE_SCOPE_TYPE = (
    BASE.LEGACY.SCOPE.FrozenThreeDatabaseReferenceScope)
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_HISTORICAL_REQUIRE,
    _PRODUCTION_HISTORICAL_VALIDATE_RECEIPT,
    _PRODUCTION_HISTORICAL_IMPLEMENTATION_BINDING,
    _PRODUCTION_HISTORICAL_GUARD,
    _PRODUCTION_BASE_GUARD,
    _PRODUCTION_BASE_REQUIRE_REPOSITORY,
    _PRODUCTION_BASE_FILE_BINDINGS,
    _PRODUCTION_BASE_IMPLEMENTATION_BINDING,
    _PRODUCTION_BASE_DOSSIER_ID,
    _PRODUCTION_REFERENCE_PREPARE,
    _PRODUCTION_BASE_PLAN,
    _PRODUCTION_BASE_EXECUTE,
    _PRODUCTION_BASE_DOCUMENT,
    _PRODUCTION_BASE_VALIDATE_PREPARED,
    _PRODUCTION_BASE_GUARD_OUTPUT,
    _PRODUCTION_BASE_PUBLISH,
    _PRODUCTION_BASE_LOAD_EXACT,
    _PRODUCTION_BASE_SCHEMA_VALIDATOR,
    _PRODUCTION_REFERENCE_SCOPE_TYPE,
)
_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_IMPLEMENTATION_BINDING = _implementation_binding
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_REQUIRE_CANDIDATE_SNAPSHOT = _require_candidate_snapshot
_PRODUCTION_REQUIRE_CANDIDATE = _require_candidate
_PRODUCTION_PREPARE_REFERENCE = _prepare_reference
_PRODUCTION_FROM_BASE = _from_base
_PRODUCTION_BASE_PROJECTION_CORE = _base_action_projection_core
_PRODUCTION_VALIDATE_PREPARED_DOCUMENT = _validate_prepared_document
_PRODUCTION_PREPARE_REFERENCE_EXECUTION = _prepare_reference_execution
_PRODUCTION_REQUIRE_REFERENCE_EXECUTION = _require_reference_execution
_PRODUCTION_VALIDATE_PREPARED = _validate_prepared
_PRODUCTION_SEAL_EXECUTION = _seal_execution
_PRODUCTION_REQUIRE_EXECUTION_CORE = _require_execution_core
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_REQUIRE_REPOSITORY,
    _PRODUCTION_IMPLEMENTATION_BINDING,
    _PRODUCTION_SCHEMA_VALIDATOR,
    _PRODUCTION_REQUIRE_CANDIDATE_SNAPSHOT,
    _PRODUCTION_REQUIRE_CANDIDATE,
    _PRODUCTION_PREPARE_REFERENCE,
    _PRODUCTION_FROM_BASE,
    _PRODUCTION_BASE_PROJECTION_CORE,
    _PRODUCTION_VALIDATE_PREPARED_DOCUMENT,
    _PRODUCTION_PREPARE_REFERENCE_EXECUTION,
    _PRODUCTION_REQUIRE_REFERENCE_EXECUTION,
    _PRODUCTION_VALIDATE_PREPARED,
    _PRODUCTION_SEAL_EXECUTION,
    _PRODUCTION_REQUIRE_EXECUTION_CORE,
)


def _require_callpoints_core(
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS,
        _execution_type_expected=HistoricalRank3ActionExecution):
    external_current = (
        HISTORICAL.require_candidate_batch,
        HISTORICAL.validate_receipt,
        HISTORICAL._bridge_implementation_binding,
        HISTORICAL._require_production_callpoints,
        BASE._require_production_callpoints,
        BASE._require_repository,
        BASE._file_bindings,
        BASE._implementation_binding,
        BASE._dossier_id,
        BASE._PRODUCTION_REFERENCE_PREPARE,
        BASE._plan,
        BASE._execute_pairs,
        BASE._document,
        BASE._validate_prepared_dossier,
        BASE._guard_output,
        BASE._publish_atomic,
        BASE._load_exact,
        BASE._schema_validator,
        BASE.LEGACY.SCOPE.FrozenThreeDatabaseReferenceScope,
    )
    external_aliases = (
        _PRODUCTION_HISTORICAL_REQUIRE,
        _PRODUCTION_HISTORICAL_VALIDATE_RECEIPT,
        _PRODUCTION_HISTORICAL_IMPLEMENTATION_BINDING,
        _PRODUCTION_HISTORICAL_GUARD,
        _PRODUCTION_BASE_GUARD,
        _PRODUCTION_BASE_REQUIRE_REPOSITORY,
        _PRODUCTION_BASE_FILE_BINDINGS,
        _PRODUCTION_BASE_IMPLEMENTATION_BINDING,
        _PRODUCTION_BASE_DOSSIER_ID,
        _PRODUCTION_REFERENCE_PREPARE,
        _PRODUCTION_BASE_PLAN,
        _PRODUCTION_BASE_EXECUTE,
        _PRODUCTION_BASE_DOCUMENT,
        _PRODUCTION_BASE_VALIDATE_PREPARED,
        _PRODUCTION_BASE_GUARD_OUTPUT,
        _PRODUCTION_BASE_PUBLISH,
        _PRODUCTION_BASE_LOAD_EXACT,
        _PRODUCTION_BASE_SCHEMA_VALIDATOR,
        _PRODUCTION_REFERENCE_SCOPE_TYPE,
    )
    internal_current = (
        _require_repository, _implementation_binding, _schema_validator,
        _require_candidate_snapshot, _require_candidate, _prepare_reference,
        _from_base, _base_action_projection_core,
        _validate_prepared_document, _prepare_reference_execution,
        _require_reference_execution, _validate_prepared, _seal_execution,
        _require_execution_core)
    internal_aliases = (
        _PRODUCTION_REQUIRE_REPOSITORY, _PRODUCTION_IMPLEMENTATION_BINDING,
        _PRODUCTION_SCHEMA_VALIDATOR,
        _PRODUCTION_REQUIRE_CANDIDATE_SNAPSHOT,
        _PRODUCTION_REQUIRE_CANDIDATE,
        _PRODUCTION_PREPARE_REFERENCE, _PRODUCTION_FROM_BASE,
        _PRODUCTION_BASE_PROJECTION_CORE,
        _PRODUCTION_VALIDATE_PREPARED_DOCUMENT,
        _PRODUCTION_PREPARE_REFERENCE_EXECUTION,
        _PRODUCTION_REQUIRE_REFERENCE_EXECUTION,
        _PRODUCTION_VALIDATE_PREPARED,
        _PRODUCTION_SEAL_EXECUTION, _PRODUCTION_REQUIRE_EXECUTION_CORE)
    if (
            HistoricalRank3ActionExecution is not _execution_type_expected or
            _PRODUCTION_EXECUTION_TYPE is not _execution_type_expected or
            len(external_current) != len(_external_expected) or
            len(external_aliases) != len(_external_expected) or
            len(internal_current) != len(_internal_expected) or
            len(internal_aliases) != len(_internal_expected) or
            any(actual is not expected for actual, expected in zip(
                external_current, _external_expected)) or
            any(alias is not expected for alias, expected in zip(
                external_aliases, _external_expected)) or
            any(actual is not expected for actual, expected in zip(
                internal_current, _internal_expected)) or
            any(alias is not expected for alias, expected in zip(
                internal_aliases, _internal_expected))):
        raise HistoricalRank3ActionRejected(
            "historical action production callpoint binding changed")
    try:
        _PRODUCTION_HISTORICAL_GUARD()
        _PRODUCTION_BASE_GUARD()
    except (HISTORICAL.HistoricalRank3ReplayRejected,
            HISTORICAL.HistoricalRank3ReplayUnavailable,
            HISTORICAL.HistoricalRank3ReplayDisagreement,
            BASE.BoundedThreeDatabaseActionRejected,
            BASE.BoundedThreeDatabaseActionUnavailable,
            BASE.BoundedThreeDatabaseActionDisagreement) as exc:
        if isinstance(exc, (
                HISTORICAL.HistoricalRank3ReplayRejected,
                HISTORICAL.HistoricalRank3ReplayUnavailable,
                HISTORICAL.HistoricalRank3ReplayDisagreement)):
            raise _translate_historical(exc) from exc
        raise _translate_base(exc) from exc


def _seal_guard(core):
    def guard():
        if (
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            raise HistoricalRank3ActionRejected(
                "historical action guard binding changed")
        core()
    return guard


_require_production_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_production_callpoints


def _make_public_projection(core, guard):
    def public(execution, *, repo: str = REPO):
        """Project one sealed validated execution to the base action."""
        if (
                base_action_projection is not public or
                _PRODUCTION_PUBLIC_BASE_PROJECTION is not public or
                _base_action_projection_core is not core or
                _PRODUCTION_BASE_PROJECTION_CORE is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise HistoricalRank3ActionRejected(
                "historical action projection binding changed")
        guard()
        document = _PRODUCTION_REQUIRE_EXECUTION_CORE(execution)
        return core(document, repo=repo)
    return public


base_action_projection = _make_public_projection(
    _PRODUCTION_BASE_PROJECTION_CORE, _PRODUCTION_GUARD)
_PRODUCTION_PUBLIC_BASE_PROJECTION = base_action_projection


def _make_public_execution_document(core, guard):
    def public(execution):
        """Return a detached exact document from a sealed execution."""
        if (
                execution_document is not public or
                _PRODUCTION_PUBLIC_EXECUTION_DOCUMENT is not public or
                _require_execution_core is not core or
                _PRODUCTION_REQUIRE_EXECUTION_CORE is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise HistoricalRank3ActionRejected(
                "historical action execution accessor binding changed")
        guard()
        return core(execution)
    return public


execution_document = _make_public_execution_document(
    _PRODUCTION_REQUIRE_EXECUTION_CORE, _PRODUCTION_GUARD)
_PRODUCTION_PUBLIC_EXECUTION_DOCUMENT = execution_document


def _run_core(
        *, candidate_batch: HISTORICAL.HistoricalRank3CandidateBatch,
        reference_scope_path: str, artifact_roots, output_path: str,
        repo: str = REPO):
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    reference_evidence = _PRODUCTION_PREPARE_REFERENCE_EXECUTION(
        candidate_batch, reference_scope_path, artifact_roots, root)
    candidate, reference = _PRODUCTION_REQUIRE_REFERENCE_EXECUTION(
        reference_evidence, candidate_batch, root)
    try:
        output = _PRODUCTION_BASE_GUARD_OUTPUT(output_path, root)
        plan = _PRODUCTION_BASE_PLAN(candidate, reference, root)
        pair_results = _PRODUCTION_BASE_EXECUTE(plan)
        base_document = _PRODUCTION_BASE_DOCUMENT(
            candidate, reference, plan, pair_results, root)
    except (BASE.BoundedThreeDatabaseActionRejected,
            BASE.BoundedThreeDatabaseActionUnavailable,
            BASE.BoundedThreeDatabaseActionDisagreement) as exc:
        raise _translate_base(exc) from exc
    document = _PRODUCTION_FROM_BASE(base_document, candidate, root)
    witness = _PRODUCTION_VALIDATE_PREPARED(
        document, candidate_batch, reference_evidence,
        repo=root, replay=False)
    _PRODUCTION_REQUIRE_CANDIDATE_SNAPSHOT(candidate, root)
    try:
        _PRODUCTION_BASE_PUBLISH(output, document)
        reopened, raw = _PRODUCTION_BASE_LOAD_EXACT(
            output, "published historical rank-three action dossier")
    except (BASE.BoundedThreeDatabaseActionRejected,
            BASE.BoundedThreeDatabaseActionUnavailable,
            BASE.BoundedThreeDatabaseActionDisagreement) as exc:
        raise _translate_base(exc) from exc
    if reopened != document or raw != _canonical_bytes(document):
        raise HistoricalRank3ActionRejected(
            "published historical action changed after publication")
    return _PRODUCTION_SEAL_EXECUTION(witness)


def _validate_dossier_core(
        document, *,
        candidate_batch: HISTORICAL.HistoricalRank3CandidateBatch,
        reference_scope_path: str, artifact_roots, repo: str = REPO):
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo)
    reference_evidence = _PRODUCTION_PREPARE_REFERENCE_EXECUTION(
        candidate_batch, reference_scope_path, artifact_roots, root)
    candidate, _reference = _PRODUCTION_REQUIRE_REFERENCE_EXECUTION(
        reference_evidence, candidate_batch, root)
    witness = _PRODUCTION_VALIDATE_PREPARED(
        document, candidate_batch, reference_evidence,
        repo=root, replay=True)
    _PRODUCTION_REQUIRE_CANDIDATE_SNAPSHOT(candidate, root)
    return _PRODUCTION_SEAL_EXECUTION(witness)


_PRODUCTION_RUN_CORE = _run_core
_PRODUCTION_VALIDATE_DOSSIER_CORE = _validate_dossier_core


def _make_public_run(core, guard):
    def public(
            *, candidate_batch: HISTORICAL.HistoricalRank3CandidateBatch,
            reference_scope_path: str, artifact_roots, output_path: str,
            repo: str = REPO):
        """Execute sixteen exact-N pairs after one historical replay."""
        if (
                run is not public or _PRODUCTION_PUBLIC_RUN is not public or
                _run_core is not core or _PRODUCTION_RUN_CORE is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise HistoricalRank3ActionRejected(
                "historical action public run binding changed")
        guard()
        return core(
            candidate_batch=candidate_batch,
            reference_scope_path=reference_scope_path,
            artifact_roots=artifact_roots, output_path=output_path,
            repo=repo)
    return public


def _make_public_validate(core, guard):
    def public(
            document, *,
            candidate_batch: HISTORICAL.HistoricalRank3CandidateBatch,
            reference_scope_path: str, artifact_roots,
            repo: str = REPO):
        """Replay a fresh historical candidate and sixteen fibres."""
        if (
                validate_dossier is not public or
                _PRODUCTION_PUBLIC_VALIDATE is not public or
                _validate_dossier_core is not core or
                _PRODUCTION_VALIDATE_DOSSIER_CORE is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise HistoricalRank3ActionRejected(
                "historical action public validator binding changed")
        guard()
        return core(
            document, candidate_batch=candidate_batch,
            reference_scope_path=reference_scope_path,
            artifact_roots=artifact_roots, repo=repo)
    return public


run = _make_public_run(_PRODUCTION_RUN_CORE, _PRODUCTION_GUARD)
_PRODUCTION_PUBLIC_RUN = run
validate_dossier = _make_public_validate(
    _PRODUCTION_VALIDATE_DOSSIER_CORE, _PRODUCTION_GUARD)
_PRODUCTION_PUBLIC_VALIDATE = validate_dossier


def _nonproduction_execute_prepared(
        capability, reference, *, repo: str = REPO,
        enumerate_fibre=None, validate_fibre=None, replay_fibre=None,
        _token=None):
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise HistoricalRank3ActionRejected(
            "synthetic historical action lacks its private test capability")
    root = _require_repository(repo)
    candidate = HISTORICAL._require_nonproduction_candidate_batch(
        capability,
        _token=HISTORICAL._NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN)
    try:
        plan = BASE._plan(candidate, reference, root)
        pair_results = BASE._execute_pairs(
            plan, enumerate_fibre=enumerate_fibre)
        base_document = BASE._document(
            candidate, reference, plan, pair_results, root)
    except (BASE.BoundedThreeDatabaseActionRejected,
            BASE.BoundedThreeDatabaseActionUnavailable,
            BASE.BoundedThreeDatabaseActionDisagreement) as exc:
        raise _translate_base(exc) from exc
    document = _from_base(base_document, candidate, root)
    _validate_prepared_document(
        document, candidate, reference, repo=root, replay=False,
        validate_fibre=validate_fibre)
    _validate_prepared_document(
        document, candidate, reference, repo=root, replay=True,
        replay_fibre=replay_fibre)
    return document
