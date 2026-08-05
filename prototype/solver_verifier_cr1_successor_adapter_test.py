"""Adversarial no-authority tests for CR-1 receipt adaptation."""

import copy

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter_test as FIX
import solver_verifier_cr1_runtime_adapter as BOUND
import solver_verifier_cr1_successor_adapter as ADAPTER
import solver_verifier_object_executor as OBJECT
import solver_verifier_proposal_adapters as PROPOSAL


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("CR-1 successor adapter accepted " + label)


def _closed_a1_route():
    symmetry_batch = PROPOSAL.propose_a1_symmetry_category(
        1, source_mode="synthetic_regression")
    symmetry_reference, symmetry_raw = symmetry_batch.proposal(
        symmetry_batch.proposal_ids[0])
    symmetry_execution = FIX._symmetry_execution(
        symmetry_reference, symmetry_raw)
    return BOUND.close_a1_symmetry_receipt(
        symmetry_batch, symmetry_execution)


def _closed_routes():
    spec = FIX._spec("synthetic-successor-adapter")
    spec_raw = CI.canonical_bytes(spec)
    n_reference = FIX._reference(
        "cr1-successor-n", "complete-exact-n-presentation@v1", spec_raw)
    nf_reference = FIX._reference(
        "cr1-successor-nf", PROPOSAL.FUSION_PRESENTATION_PROFILE, spec_raw)
    nfr_reference = FIX._reference(
        "cr1-successor-nfr", PROPOSAL.BRAIDED_PRESENTATION_PROFILE, spec_raw)

    fusion_execution = FIX._fusion_execution(nf_reference, spec_raw)
    fusion_receipt_reference = CONTRACT.document_reference(
        fusion_execution.receipt)
    braided_execution = FIX._braided_execution(
        fusion_execution, nfr_reference, spec_raw)
    fusion_batch = FIX._batch(
        "fusion", [n_reference], [spec_raw], nf_reference, spec_raw, spec)
    braiding_batch = FIX._batch(
        "braiding", [nf_reference, fusion_receipt_reference],
        [spec_raw, fusion_execution.artifact_bytes(
            fusion_execution.receipt["receipt_id"])],
        nfr_reference, spec_raw, spec)
    scalar = BOUND.close_scalar_category_receipt_chain(
        fusion_batch, fusion_execution, braiding_batch, braided_execution)

    return scalar, _closed_a1_route()


def _payload(document):
    return document["canonical_identity"]["payload"]


def _remint(document, change):
    payload = copy.deepcopy(_payload(document))
    change(payload)
    return ADAPTER._document(ADAPTER._mint(payload))


def _assert_record_boundary(records, route, roles):
    assert len(records) == 2
    f_record, r_record = records
    assert [
        _payload(row)["record_level"] for row in records] == ["F", "R"]
    assert [_payload(row)["route"] for row in records] == [route, route]
    assert [_payload(row)["source_role"] for row in records] == list(roles)
    assert _payload(f_record)["adapter_profile"] == (
        "cr1-fusion-presentation-validity-evidence@candidate-v1")
    assert _payload(r_record)["adapter_profile"] == (
        "cr1-braided-presentation-validity-evidence@candidate-v1")
    assert _payload(f_record)["logical_coordinates"][
        "r_logical_presentation"] is None
    assert _payload(r_record)["logical_coordinates"][
        "r_logical_presentation"] is not None
    assert _payload(f_record)["primary_artifact"][
        "artifact_profile"] == "f_coordinates"
    assert _payload(r_record)["primary_artifact"][
        "artifact_profile"] == "r_coordinates"
    assert _payload(f_record)["parent_adapter_records"] == []
    assert _payload(r_record)["parent_adapter_records"][0]["id"] == (
        f_record["adapter_record_id"])
    for coordinate in ("n_logical_presentation", "f_logical_presentation"):
        assert _payload(f_record)["logical_coordinates"][coordinate] == (
            _payload(r_record)["logical_coordinates"][coordinate])
    for row in records:
        payload = _payload(row)
        assert payload["outcome"] == "PROVED_PRESENTATION_VALIDITY"
        assert payload["category_algebra_recomputed"] is False
        assert payload["record_is_scientific_claim"] is False
        assert payload["independent_evidence_claimed"] is False
        assert payload["claim_scope"] == {
            "schema": "scientific-receipt-adapter-scope-boundary@v1",
            "one_closed_presentation_validity_only": True,
            "based_ring_canonicalization_computed": False,
            "semantic_subject_computed": False,
            "equivalence_computed": False,
            "solution_family_exhaustion_computed": False,
            "solution_set_orbit_partition_computed": False,
            "global_braiding_enumeration_computed": False,
            "category_census_completeness_computed": False,
        }
        for authority in (
                "scientific_authority", "category_identity_authority",
                "equivalence_authority", "admission_authority",
                "current_view_authority", "released_authority",
                "writer_authority", "product_authority"):
            assert payload[authority] is False


def run_adapter_controls(
        scalar, symmetry, *, scalar_resolved=None, symmetry_resolved=None):
    """Exercise the adapter against already constructed CR-1 closures."""
    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError(
            "CR-1 receipt adaptation invoked category algebra or minted a "
            "validity claim")

    controls = (
        (OBJECT, "execute_closed_presentation"),
        (PROPOSAL.A1, "generate_primary"),
        (N_ARTIFACT, "build_validity_proposition"),
        (F_ARTIFACT, "build_validity_proposition"),
        (R_ARTIFACT, "build_validity_proposition"),
    )
    originals = [(owner, name, getattr(owner, name)) for owner, name in controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        if scalar_resolved is None:
            scalar_resolved = scalar.fresh_resolve()
        if symmetry_resolved is None:
            symmetry_resolved = symmetry.fresh_resolve()
        session = ADAPTER.open_adapter_session()
        scalar_records = session.build_adapter_records(scalar_resolved)
        symmetry_records = session.build_adapter_records(symmetry_resolved)
        session.validate_adapter_records(scalar_records, scalar_resolved)
        session.validate_adapter_records(symmetry_records, symmetry_resolved)
        for record in scalar_records:
            session.validate_adapter_record(record, scalar_resolved)
        for record in symmetry_records:
            session.validate_adapter_record(record, symmetry_resolved)
        assert session.build_adapter_records(scalar_resolved) == scalar_records
        assert session.build_adapter_records(scalar._resolved) == scalar_records
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    _assert_record_boundary(
        scalar_records, ADAPTER.SCALAR_ROUTE,
        ("fusion_parent", "braided_child"))
    _assert_record_boundary(
        symmetry_records, ADAPTER.A1_ROUTE,
        ("symmetry_braided", "symmetry_braided"))
    assert session.scientific_authority is False
    assert session.admission_authority is False
    assert session.product_writer_authority is False
    rejects(lambda: copy.copy(session), "a copied runtime session")
    rejects(lambda: copy.deepcopy(session), "a deep-copied runtime session")

    scalar_f, scalar_r = scalar_records
    symmetry_f, symmetry_r = symmetry_records
    assert _payload(scalar_r)["source_parent_receipt_ids"] == [
        _payload(scalar_f)["source_receipt"]["receipt_id"]]
    assert _payload(symmetry_f)["source_parent_receipt_ids"] == []
    assert _payload(symmetry_r)["source_parent_receipt_ids"] == []
    assert _payload(symmetry_f)["source_receipt_reference"] == (
        _payload(symmetry_r)["source_receipt_reference"])
    assert _payload(symmetry_f)["source_receipt"] == (
        _payload(symmetry_r)["source_receipt"])
    assert symmetry_f["adapter_record_id"] != symmetry_r["adapter_record_id"]

    rejects(
        lambda: session.validate_adapter_records(
            scalar_records[:1], scalar_resolved),
        "a missing R record")
    rejects(
        lambda: session.validate_adapter_records(
            (scalar_r, scalar_f), scalar_resolved),
        "reversed F/R order")
    rejects(
        lambda: session.validate_adapter_records(
            (scalar_f, scalar_f), scalar_resolved),
        "a duplicate F record")
    rejects(
        lambda: session.validate_adapter_records(
            (scalar_f["canonical_identity"], scalar_r),
            scalar_resolved),
        "a raw identity in place of a record document")
    rejects(
        lambda: session.validate_adapter_records(
            scalar_records, symmetry_resolved),
        "records against a different closure")
    rejects(
        lambda: session.build_adapter_records(scalar),
        "an unresolved closure wrapper")
    rejects(
        lambda: session.validate_adapter_record(
            _payload(scalar_f)["source_receipt"], scalar_resolved),
        "a raw verification receipt as a successor record")

    changed = _remint(
        scalar_f,
        lambda payload: payload.__setitem__("scientific_authority", True))
    rejects(
        lambda: session.validate_adapter_record(
            changed, scalar_resolved),
        "scientific authority")
    changed = _remint(
        scalar_f,
        lambda payload: payload["source_receipt"].__setitem__(
            "receipt_id", "verification-receipt-sha256-" + "0" * 64))
    rejects(
        lambda: session.validate_adapter_record(
            changed, scalar_resolved),
        "a changed source receipt")
    changed = _remint(
        scalar_f,
        lambda payload: payload["logical_coordinates"].__setitem__(
            "f_logical_presentation",
            copy.deepcopy(payload["logical_coordinates"][
                "n_logical_presentation"])))
    rejects(
        lambda: session.validate_adapter_record(
            changed, scalar_resolved),
        "a changed complete F coordinate identity")
    changed = _remint(
        scalar_r,
        lambda payload: payload.__setitem__("parent_adapter_records", []))
    rejects(
        lambda: session.validate_adapter_record(
            changed, scalar_resolved),
        "an omitted F adapter parent")
    changed = _remint(
        symmetry_r,
        lambda payload: payload["predicate_projection"].__setitem__(
            "proposition_profile", "fusion-category-validity@v1"))
    rejects(
        lambda: session.validate_adapter_record(
            changed, symmetry_resolved),
        "a changed projected proposition")

    print(
        "solver_verifier_cr1_successor_adapter_test: scalar F->R and A1 "
        "shared-receipt F->R routes, exact complete logical-coordinate "
        "transport, explicit parent accounting, deterministic replay, "
        "adversarial receipt/coordinate/dependency/scope controls, zero "
        "category algebra, and no scientific/equivalence/admission/state/"
        "writer/release/product authority passed")


def main():
    scalar, symmetry = _closed_routes()
    run_adapter_controls(scalar, symmetry)


if __name__ == "__main__":
    main()
