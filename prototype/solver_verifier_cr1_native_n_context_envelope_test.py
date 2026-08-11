"""Focused no-recompute controls for native N/context subject validation."""

import copy

import atlas_n_primary_artifact as N_ARTIFACT
import based_ring_canonical_release_candidate as BASED_RING
import canonical_identity as CI
import solver_verifier_cr1_native_n_context as NATIVE


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("invalid admitted N envelope accepted: " + label)


def _logical_n():
    document = {
        "schema": N_ARTIFACT.BLOB_SCHEMA,
        "encoding_profile": N_ARTIFACT.DENSE_ENCODING,
        "basis_labels": ["1", "x"],
        "unit_label": "1",
        "dual_labels": ["1", "x"],
        "coordinate_order": N_ARTIFACT.COORDINATE_ORDER,
        "fusion_convention": N_ARTIFACT.FUSION_CONVENTION,
        "value_language": N_ARTIFACT.VALUE_LANGUAGE,
        "coefficients": [1, 0, 0, 1, 0, 1, 1, 1],
    }
    return N_ARTIFACT.decode_n_blob(
        CI.canonical_bytes(document))["logical_presentation"]


def _remint(identity, change):
    payload = copy.deepcopy(identity["payload"])
    change(payload)
    return CI.mint_identity(identity["domain"], identity["namespace"], payload)


def main():
    proposition = BASED_RING.build_n_validity_proposition(_logical_n())
    original = BASED_RING.build_n_validity_proposition

    def forbidden(*_args, **_kwargs):
        raise AssertionError(
            "native envelope validation reran N-validity mathematics")

    BASED_RING.build_n_validity_proposition = forbidden
    try:
        assert NATIVE._validate_admitted_positive_n_validity_proposition(
            proposition) is proposition
    finally:
        BASED_RING.build_n_validity_proposition = original

    rejects(
        lambda: NATIVE._validate_admitted_positive_n_validity_proposition(
            _remint(
                proposition,
                lambda body: body["ordinary_replay"].__setitem__(
                    "detail", "unreplayed positive assertion"))),
        "changed ordinary checker result")
    rejects(
        lambda: NATIVE._validate_admitted_positive_n_validity_proposition(
            _remint(
                proposition,
                lambda body: body["independent_replay"].__setitem__(
                    "checker", "primary-checker-reused"))),
        "changed independent checker")
    rejects(
        lambda: NATIVE._validate_admitted_positive_n_validity_proposition(
            _remint(
                proposition,
                lambda body: body.__setitem__(
                    "outcome", "PROVED_INVALID"))),
        "nonpositive outcome")
    rejects(
        lambda: NATIVE._validate_admitted_positive_n_validity_proposition(
            _remint(
                proposition,
                lambda body: body.__setitem__(
                    "released_authority", True))),
        "invented release authority")

    print(
        "solver_verifier_cr1_native_n_context_envelope_test: exact admitted "
        "positive N envelope passed with both N-checker entrypoints absent")


if __name__ == "__main__":
    main()
