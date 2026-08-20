"""Structural controls for transaction-local Atlas validation reuse.

The synthetic receipt assurances in this focused test are intentionally not
scientific evidence.  Admission replay is replaced by an exact counted stub,
so this test grants no scientific verdict.  The native A1 N/F/R vertical is
the separate real-replay integration control.
"""

import copy
import pickle

import jsonschema

import atlas_record_engine as RECORD_ENGINE
import atlas_runtime_contract_current_candidate as RUNTIME
import atlas_successor_admission_v1 as ADMISSION_V1
import atlas_successor_admission_v2 as ADMISSION_V2
import atlas_successor_admission_v3 as ADMISSION
import atlas_successor_assembly_v1 as ASSEMBLY
import atlas_successor_claim_v1 as CLAIMS
import atlas_successor_claim_v1_test as CLAIM_FIX
import atlas_successor_state_v1 as STATE
import atlas_support_record_v1 as SUPPORT
import atlas_support_record_v2 as SUPPORT_V2
import atlas_validation_session as SESSION
import canonical_identity as CI


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("validation session accepted " + label)


def rejects_cross_process(action, label):
    try:
        action()
    except ValueError as exc:
        if str(exc) == "validation session belongs to another process":
            return
        raise AssertionError(
            "cross-process session reached " + label +
            " before the process boundary") from exc
    except Exception as exc:
        raise AssertionError(
            "cross-process session reached " + label +
            " before the process boundary") from exc
    raise AssertionError("validation session accepted cross-process " + label)


def _reference(identity):
    return RECORD_ENGINE.identity_reference(identity)


def _synthetic_v2_receipt():
    runtime = CLAIM_FIX._identity("RT", "session-v2-runtime")
    dependencies = [
        _reference(CLAIM_FIX._identity("SR", "session-v2-dependency-0")),
        _reference(CLAIM_FIX._identity("SR", "session-v2-dependency-1")),
    ]
    record = SUPPORT_V2._mint({
        "schema": SUPPORT_V2.BODY_SCHEMA,
        "runtime_contract": _reference(runtime),
        "support_dependencies": dependencies,
    })
    assurance = ADMISSION_V2._mint(
        ADMISSION_V2._ASSURANCE_PROFILE, {
            "schema": ADMISSION_V2.ASSURANCE_BODY_SCHEMA,
            "target_record": _reference(record),
        })
    return ADMISSION_V2._receipt_from_assurance(record, assurance)


def _rejects_before_assurance_replay(
        module, receipt, change, validator_name, execution, label):
    changed = _remint(receipt, "receipt_id", change)
    original = getattr(module, validator_name)
    calls = {"count": 0}

    def forbidden(*_args, **_kwargs):
        calls["count"] += 1
        raise RuntimeError("false deterministic receipt reached replay")

    setattr(module, validator_name, forbidden)
    try:
        rejects(
            lambda: module.validate_admission_receipt(
                changed, execution=execution),
            label)
    finally:
        setattr(module, validator_name, original)
    if calls["count"] != 0:
        raise AssertionError(label + " reached assurance replay")


def _synthetic_manifest():
    runtime_document, _raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    runtime = RUNTIME.runtime_contract_identity(runtime_document)
    based_ring = CLAIM_FIX._identity("BR", "session-based-ring")
    n_artifact = CLAIM_FIX._identity("NP", "session-n-artifact")
    n_validity = CLAIM_FIX._identity("VP", "session-n-validity")
    canonical = CLAIM_FIX._identity("CP", "session-n-canonical")
    evidence_package = CLAIM_FIX._identity("EP", "session-evidence")
    e3_result = CLAIM_FIX._identity("ER", "session-e3")

    support_identity = CLAIM_FIX._mint_support(
        SUPPORT._SUBJECT_PROFILE, {
            "schema": SUPPORT.SUBJECT_BODY_SCHEMA,
            "runtime_contract": _reference(runtime),
            "support_profile": SUPPORT.SUBJECT_SUPPORT_PROFILE,
            "subject_kind": "based_ring",
            "subject": _reference(based_ring),
            "primary_artifacts": [{
                "role": "subject_coordinates",
                "artifact_profile": "n_coordinates",
                "artifact": _reference(n_artifact),
            }],
            "propositions": [
                {"role": "based_ring_canonical_identity",
                 "proposition": _reference(canonical)},
                {"role": "n_based_ring_validity_v2",
                 "proposition": _reference(n_validity)},
            ],
            "evidence_package": _reference(evidence_package),
            "evidence_replay_results": [_reference(e3_result)],
            "component_bindings": CLAIM_FIX._component_rows(
                SUPPORT._SUBJECT_COMPONENT_SCOPES, "session-n"),
            "support_dependencies": [],
            "outcome": "PROVED_RESOLVED",
            "equivalence_context_consumed": False,
            "complete_support_accounting": True,
            "released_authority": False,
            "product_authority": False,
        })
    support_document = CLAIM_FIX._document(
        support_identity, SUPPORT.SUBJECT_DOCUMENT_SCHEMA)
    claim_document = CLAIMS.build_n_claim(runtime, support_document)
    claim_identity = claim_document["canonical_identity"]

    fake_support_assurance = CLAIM_FIX._identity(
        "AB", "session-support-assurance")
    support_receipt_identity = ADMISSION_V1._mint(
        ADMISSION_V1._RECEIPT_PROFILE, {
            "schema": ADMISSION_V1.RECEIPT_BODY_SCHEMA,
            "activation": "release-candidate",
            "runtime_contract": _reference(runtime),
            "record_kind": "scientific_subject_resolution_record",
            "record": _reference(support_identity),
            "assurance_bundle": _reference(fake_support_assurance),
            "support_dependencies": [],
            "decision": "CANDIDATE_VALIDATED_NOT_RELEASED",
            "baseline_validity": "VALID",
            "baseline_lifecycle": "ACTIVE",
            "record_is_product_row": False,
            "released_authority": False,
            "product_authority": False,
        })
    support_receipt = ADMISSION_V1._document(
        ADMISSION_V1.RECEIPT_DOCUMENT_SCHEMA, "receipt_id",
        support_receipt_identity)

    fake_claim_assurance = CLAIM_FIX._identity(
        "AB", "session-claim-assurance", {
            "target_record": _reference(claim_identity),
        })
    claim_receipt_identity = ADMISSION._mint(
        ADMISSION._RECEIPT_PROFILE, {
            "schema": ADMISSION.RECEIPT_BODY_SCHEMA,
            "activation": "release-candidate",
            "runtime_contract": _reference(runtime),
            "record_kind": "scientific_claim_record",
            "record": _reference(claim_identity),
            "assurance_bundle": _reference(fake_claim_assurance),
            "record_dependencies": ADMISSION._canonical_dependency_rows(
                claim_identity),
            "decision": "CANDIDATE_VALIDATED_NOT_RELEASED",
            "baseline_validity": "VALID",
            "baseline_lifecycle": "ACTIVE",
            "record_is_product_row": False,
            "released_authority": False,
            "product_authority": False,
        })
    claim_receipt = ADMISSION._document(
        ADMISSION.RECEIPT_DOCUMENT_SCHEMA, "receipt_id",
        claim_receipt_identity)
    references = ADMISSION._canonical_receipt_references(
        [support_receipt, claim_receipt])
    return ADMISSION._manifest_document(references)


def _remint(document, address_field, change):
    old = document["canonical_identity"]
    payload = copy.deepcopy(old["payload"])
    change(payload)
    identity = RECORD_ENGINE.mint_identity_streaming(
        old["domain"], old["namespace"], payload)
    return {
        "schema": document["schema"],
        address_field: identity["id"],
        "canonical_identity": identity,
    }


def main():
    manifest = _synthetic_manifest()
    manifest_identity = manifest["canonical_identity"]
    oracle_state = STATE._state_document_from_validated_manifest(
        manifest_identity)

    execution = ADMISSION.AdmissionExecutionContext(
        {}, "julia-candidate", "julia-project-candidate",
        "reference-checker-candidate")
    different_execution = ADMISSION.AdmissionExecutionContext(
        {}, "different-julia-candidate", "julia-project-candidate",
        "reference-checker-candidate")

    fake_runtime = CLAIM_FIX._identity("RT", "session-runtime-cache")
    runtime_transaction = ADMISSION._ReplayTransaction()
    original_runtime_validator = (
        ADMISSION_V1.RUNTIME.validate_runtime_contract_identity)
    runtime_calls = {"count": 0}

    def counted_runtime_validator(identity):
        runtime_calls["count"] += 1
        RECORD_ENGINE.same_identity(
            fake_runtime, identity, "synthetic session runtime",
            streaming=True)
        return {"required_component_scopes": []}

    ADMISSION_V1.RUNTIME.validate_runtime_contract_identity = (
        counted_runtime_validator)
    try:
        ADMISSION_V1._runtime_components(
            fake_runtime, runtime_transaction)
        ADMISSION_V1._runtime_components(
            copy.deepcopy(fake_runtime), runtime_transaction)
        changed_runtime = copy.deepcopy(fake_runtime)
        changed_runtime["payload"]["label"] = "changed-runtime-bytes"
        rejects(
            lambda: ADMISSION_V1._runtime_components(
                changed_runtime, runtime_transaction),
            "equal-address unequal-byte runtime cache reuse")
    finally:
        ADMISSION_V1.RUNTIME.validate_runtime_contract_identity = (
            original_runtime_validator)
    assert runtime_calls["count"] == 1

    transaction = ADMISSION._ReplayTransaction()
    ADMISSION._bind_execution(transaction, execution)
    rejects(
        lambda: ADMISSION._bind_execution(
            transaction, different_execution),
        "one replay transaction crossing execution contexts")

    receipt_identities = [
        row["canonical_identity"] for row in
        manifest_identity["payload"]["admission_receipts"]]
    v1_receipt_identity = next(
        identity for identity in receipt_identities
        if identity["payload"]["schema"] ==
        ADMISSION_V1.RECEIPT_BODY_SCHEMA)
    v3_receipt_identity = next(
        identity for identity in receipt_identities
        if identity["payload"]["schema"] == ADMISSION.RECEIPT_BODY_SCHEMA)
    v1_receipt = ADMISSION_V1._document(
        ADMISSION_V1.RECEIPT_DOCUMENT_SCHEMA, "receipt_id",
        v1_receipt_identity)
    v3_receipt = ADMISSION._document(
        ADMISSION.RECEIPT_DOCUMENT_SCHEMA, "receipt_id",
        v3_receipt_identity)
    v2_receipt = _synthetic_v2_receipt()

    _rejects_before_assurance_replay(
        ADMISSION_V1, v1_receipt,
        lambda body: body["support_dependencies"].append(
            copy.deepcopy(body["record"])),
        "_validate_assurance_bundle", execution,
        "a false deterministic v1 receipt")
    _rejects_before_assurance_replay(
        ADMISSION_V2, v2_receipt,
        lambda body: body["support_dependencies"].reverse(),
        "_validate_assurance_bundle", execution,
        "a false deterministic v2 receipt")
    _rejects_before_assurance_replay(
        ADMISSION, v3_receipt,
        lambda body: body["record_dependencies"].append(
            copy.deepcopy(body["record_dependencies"][0])),
        "_validate_assurance", execution,
        "a false deterministic v3 receipt")
    malformed_v3_assurance = CLAIM_FIX._identity(
        "AB", "session-malformed-claim-assurance")
    _rejects_before_assurance_replay(
        ADMISSION, v3_receipt,
        lambda body: body.__setitem__(
            "assurance_bundle", _reference(malformed_v3_assurance)),
        "_validate_assurance", execution,
        "a v3 receipt with a structurally incomplete assurance")

    # A malformed manifest must fail its own deterministic graph/accounting
    # comparison before any support or claim receipt starts scientific replay.
    malformed_manifest = _remint(
        manifest, "manifest_id",
        lambda body: body.__setitem__(
            "record_count", body["record_count"] + 1))
    original_receipt_validator = ADMISSION._validate_any_receipt
    malformed_replay_calls = {"count": 0}

    def forbidden_malformed_receipt_replay(*_args, **_kwargs):
        malformed_replay_calls["count"] += 1
        raise RuntimeError("malformed manifest reached receipt replay")

    ADMISSION._validate_any_receipt = forbidden_malformed_receipt_replay
    try:
        rejects(
            lambda: ADMISSION._validate_admission_manifest(
                malformed_manifest, execution,
                ADMISSION._ReplayTransaction()),
            "a manifest with false deterministic accounting")
    finally:
        ADMISSION._validate_any_receipt = original_receipt_validator
    assert malformed_replay_calls["count"] == 0

    original_manifest_validator = ADMISSION._validate_admission_manifest
    original_state_builder = STATE._state_document_from_validated_manifest
    original_assembly_builder = ASSEMBLY._assembly_document_from_validated
    counts = {"admission_replay": 0, "state_build": 0, "assembly_build": 0}

    def counted_manifest_validator(document, supplied_execution, replay):
        ADMISSION._bind_execution(replay, supplied_execution)
        identity = ADMISSION._manifest_identity(document)
        RECORD_ENGINE.same_identity(
            manifest_identity, identity, "synthetic admitted manifest",
            streaming=True)
        prior = replay.validated_manifests.get(identity["id"])
        if prior is None:
            counts["admission_replay"] += 1
            replay.validated_manifests[identity["id"]] = copy.deepcopy(
                identity)
        else:
            RECORD_ENGINE.same_identity(
                prior, identity, "cached synthetic admitted manifest",
                streaming=True)
        return identity

    def counted_state_builder(identity):
        counts["state_build"] += 1
        return original_state_builder(identity)

    def counted_assembly_builder(state, admitted, document):
        counts["assembly_build"] += 1
        return original_assembly_builder(state, admitted, document)

    ADMISSION._validate_admission_manifest = counted_manifest_validator
    STATE._state_document_from_validated_manifest = counted_state_builder
    ASSEMBLY._assembly_document_from_validated = counted_assembly_builder
    try:
        mutable_roots = {}
        mutable_execution = ADMISSION.AdmissionExecutionContext(
            mutable_roots, "julia-candidate", "julia-project-candidate",
            "reference-checker-candidate")
        construction_bound = SESSION.ValidationSession(
            execution=mutable_execution)
        mutable_roots["late-package"] = "/tmp/late-package"
        rejects(
            lambda: construction_bound.validate_admission_manifest(manifest),
            "execution mutation after session construction")

        session = SESSION.ValidationSession(execution=execution)
        session.validate_admission_manifest(manifest)
        state = session.mint_state_fold(manifest)
        session.validate_state_fold(state, manifest)
        session.validate_state_fold(state, manifest)
        assembly = session.mint_assembly(state, manifest)
        session.validate_assembly(assembly, state, manifest)
        session.validate_assembly(assembly, state, manifest)

        assert CI.canonical_bytes(state) == CI.canonical_bytes(oracle_state)
        assert counts == {
            "admission_replay": 1,
            "state_build": 1,
            "assembly_build": 1,
        }
        assert state["canonical_identity"]["payload"][
            "product_authority"] is False
        assert assembly["canonical_identity"]["payload"][
            "product_authority"] is False

        rejects(
            lambda: session.validate_state_fold(
                _remint(
                    state, "state_fold_id",
                    lambda body: body.__setitem__(
                        "writer_authority", True)),
                manifest),
            "a reminted state with writer authority")
        rejects(
            lambda: session.validate_assembly(
                _remint(
                    assembly, "assembly_id",
                    lambda body: body.__setitem__(
                        "product_authority", True)),
                state, manifest),
            "a reminted assembly with product authority")
        rejects(lambda: pickle.dumps(session), "session serialization")
        rejects(lambda: copy.copy(session), "session copying")

        original_getpid = SESSION.os.getpid
        SESSION.os.getpid = lambda: original_getpid() + 1
        try:
            cross_process_calls = [
                ("manifest mint", lambda: session.mint_admission_manifest([])),
                ("manifest validation", lambda: (
                    session.validate_admission_manifest(None))),
                ("claim admission mint", lambda: (
                    session.mint_claim_admission(None, None))),
                ("state mint", lambda: session.mint_state_fold(None)),
                ("state validation", lambda: (
                    session.validate_state_fold(None, None))),
                ("assembly mint", lambda: session.mint_assembly(None, None)),
                ("assembly validation", lambda: (
                    session.validate_assembly(None, None, None))),
            ]
            for label, action in cross_process_calls:
                rejects_cross_process(action, label)
        finally:
            SESSION.os.getpid = original_getpid

        fresh = SESSION.ValidationSession(execution=execution)
        fresh.validate_admission_manifest(manifest)
        assert counts["admission_replay"] == 2
    finally:
        ADMISSION._validate_admission_manifest = original_manifest_validator
        STATE._state_document_from_validated_manifest = original_state_builder
        ASSEMBLY._assembly_document_from_validated = original_assembly_builder

    print(
        "atlas_validation_session_test: exact execution binding, "
        "collision-safe transaction-local runtime/admission reuse, one "
        "deterministic state/assembly "
        "build, deterministic v1/v2/v3 receipt and malformed-manifest "
        "rejection before scientific replay, "
        "unchanged bytes, fresh-session/process separation, mutation "
        "rejection, nonserialization, and no-authority controls passed")


if __name__ == "__main__":
    main()
