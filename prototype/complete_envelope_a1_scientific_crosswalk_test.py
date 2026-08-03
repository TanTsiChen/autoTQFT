"""Exact level-1 A1 common-proposition crosswalk controls."""

import copy

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_f_primary_artifact_test as F_FIXTURES
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import atlas_r_primary_artifact_test as R_FIXTURES
import canonical_identity as CI
import complete_envelope_a1_scientific_crosswalk as CROSSWALK
import solver_verifier_proposal_adapters as PROPOSAL


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("A1 scientific crosswalk accepted " + label)


def _legacy_artifacts():
    n_document = {
        "schema": N_ARTIFACT.BLOB_SCHEMA,
        "encoding_profile": N_ARTIFACT.DENSE_ENCODING,
        "basis_labels": ["g0", "g1"],
        "unit_label": "g0",
        "dual_labels": ["g0", "g1"],
        "coordinate_order": N_ARTIFACT.COORDINATE_ORDER,
        "fusion_convention": N_ARTIFACT.FUSION_CONVENTION,
        "value_language": N_ARTIFACT.VALUE_LANGUAGE,
        "coefficients": [1, 0, 0, 1, 0, 1, 1, 0],
    }
    n = N_ARTIFACT.decode_n_blob(
        CI.canonical_bytes(n_document))["logical_presentation"]
    f_blob = F_FIXTURES._compact_blob(
        n,
        F_FIXTURES._pointed_entries(
            2, lambda _a, _b, _c: F_FIXTURES._rat(-1)))
    f = F_ARTIFACT.decode_f_blob(
        CI.canonical_bytes(f_blob))["logical_presentation"]
    positive_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 2,
    }
    r_blob = R_FIXTURES._compact_blob(
        f,
        R_FIXTURES._pointed_r_entries(
            2, lambda _a, _b: positive_i))
    r = R_ARTIFACT.decode_r_blob(
        CI.canonical_bytes(r_blob))["logical_presentation"]
    return n, f, r


def _rename_nonunit_label(spec, replacement):
    """Return a valid exact presentation outside the fixed A1 crosswalk."""
    result = copy.deepcopy(spec)

    def label(value):
        return replacement if value == "1" else value

    result["labels"] = [label(value) for value in result["labels"]]
    result["unit"] = label(result["unit"])
    result["N"] = [
        [label(a), label(b), label(c), value]
        for a, b, c, value in result["N"]]
    result["F"] = {
        "|".join(label(part) for part in key.split("|")): value
        for key, value in result["F"].items()
    }
    result["R"] = {
        "|".join(label(part) for part in key.split("|")): value
        for key, value in result["R"].items()
    }
    return result


def main():
    n, f, r = _legacy_artifacts()
    projection = CROSSWALK.projection_from_validated_oracle_parts(
        n, f, r,
        {"N": "legacy-n-claim", "F": "legacy-f-claim", "R": "legacy-r-claim"})
    assert projection.scientific_authority is False
    projection_record = CROSSWALK.projection_document(projection)
    restored_projection = CROSSWALK.projection_from_document(
        projection_record)
    assert CROSSWALK.projection_document(restored_projection) == (
        projection_record)
    promoted_projection = copy.deepcopy(projection_record)
    promoted_projection["scientific_authority"] = True
    rejects(
        lambda: CROSSWALK.projection_from_document(promoted_projection),
        "a serialized projection authority overclaim")

    batch = PROPOSAL.propose_a1_symmetry_category(
        1, source_mode="synthetic_regression")
    proposal = batch.bundle["body"]["proposals"][0]["proposal_artifact"]
    execution = PROPOSAL.verify_one_proposal(batch, proposal["artifact_id"])
    result = CROSSWALK.validate_scoped_crosswalk(
        projection, batch, execution)
    CROSSWALK.validate_crosswalk_result(
        result, projection, proposal, execution.receipt["receipt_id"])
    assert result["exact_nfr_artifact_agreement"] is True
    assert result["total_semantic_equivalence_claimed"] is False
    assert result["category_census_completeness_claimed"] is False
    assert result["independent_evidence"] is False
    assert result["legacy_only_semantics_not_claimed_by_current_receipt"]

    spec = CI.loads_exact_json(
        batch.artifact_bytes(proposal["artifact_id"]).decode("utf-8"))
    relabeled = CROSSWALK.relabel_current_a1_spec_for_legacy(spec)
    assert relabeled["labels"] == ["g0", "g1"]
    assert relabeled["unit"] == "g0"
    assert relabeled["F"] == {
        "g1|g1|g1|g1|g0|g0": {"rat": [-1, 1]}}
    assert relabeled["R"] == {
        "g1|g1|g0": {
            "coeffs": [1, 0, 1],
            "root_index": 2,
            "root_order": "real_imag_lex_exact@v1",
        }}

    wrong_labels = _rename_nonunit_label(spec, "x")
    rejects(
        lambda: CROSSWALK.relabel_current_a1_spec_for_legacy(wrong_labels),
        "an undeclared label mapping")

    negative_i = {
        "coeffs": [1, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": 1,
    }
    wrong_r_blob = R_FIXTURES._compact_blob(
        f,
        R_FIXTURES._pointed_r_entries(
            2, lambda _a, _b: negative_i))
    # Decode an independently valid but unequal exact R presentation so the
    # rejection is about scientific content, not a malformed identity.
    wrong_r = R_ARTIFACT.decode_r_blob(
        CI.canonical_bytes(wrong_r_blob))["logical_presentation"]
    wrong_projection = CROSSWALK.projection_from_validated_oracle_parts(
        n, f, wrong_r,
        {"N": "legacy-n-claim", "F": "legacy-f-claim", "R": "legacy-r-claim"})
    rejects(
        lambda: CROSSWALK.validate_scoped_crosswalk(
            wrong_projection, batch, execution),
        "a different exact R presentation")

    print(
        "complete_envelope_a1_scientific_crosswalk_test: exact 0/g0 and 1/g1 "
        "bijection, N tensor, F=-1, positive-i R, proved current "
        "contract/fusion/braided predicates, mismatch rejection, and explicit "
        "no-total-equivalence/no-census boundary passed")


if __name__ == "__main__":
    main()
