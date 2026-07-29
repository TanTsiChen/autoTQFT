"""Adversarial controls for the ADR 0034 proposal-only N vertical slice."""

import copy
import itertools

import jsonschema

import atlas_n_primary_artifact as N
import atlas_subject_artifact_registry_v2 as SUBJECTS
import atlas_validator_component_registry_v2 as COMPONENTS
import canonical_identity as CI
import identity_domain_registry_artifact_v2 as IDENTITIES


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid N artifact behavior accepted: " + label)


def _raw(document):
    return CI.canonical_bytes(document)


def _dense_fibonacci():
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": ["1", "x"],
        "unit_label": "1",
        "dual_labels": ["1", "x"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [1, 0, 0, 1, 0, 1, 1, 1],
    }


def _sparse_fibonacci():
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.SPARSE_ENCODING,
        "basis_labels": ["1", "x"],
        "unit_label": "1",
        "dual_labels": ["1", "x"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "omitted_coordinate_semantics": N.SPARSE_OMISSION_SEMANTICS,
        "fusion_coefficients": [
            {"a": "1", "b": "1", "c": "1", "n": 1},
            {"a": "1", "b": "x", "c": "x", "n": 1},
            {"a": "x", "b": "1", "c": "x", "n": 1},
            {"a": "x", "b": "x", "c": "1", "n": 1},
            {"a": "x", "b": "x", "c": "x", "n": 1},
        ],
    }


def _relabelled_fibonacci():
    document = _sparse_fibonacci()
    document["basis_labels"] = ["x", "1"]
    document["dual_labels"] = ["x", "1"]
    document["fusion_coefficients"] = list(reversed(
        document["fusion_coefficients"]))
    return document


def _dense_s3_group_ring():
    # Exact regular based ring of the nonabelian group S3.  Composition is
    # written p after q, using image tuples on {0,1,2}.
    permutations = (
        (0, 1, 2), (0, 2, 1), (1, 0, 2),
        (1, 2, 0), (2, 0, 1), (2, 1, 0),
    )

    def multiply(p, q):
        return tuple(p[q[index]] for index in range(3))

    def inverse(p):
        return tuple(p.index(index) for index in range(3))

    positions = {permutation: index for index, permutation in enumerate(
        permutations)}
    labels = ["g%d" % index for index in range(len(permutations))]
    coefficients = []
    for a in permutations:
        for b in permutations:
            product = multiply(a, b)
            coefficients.extend(
                1 if c == product else 0 for c in permutations)
    return {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": labels,
        "unit_label": labels[positions[(0, 1, 2)]],
        "dual_labels": [
            labels[positions[inverse(permutation)]]
            for permutation in permutations],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": coefficients,
    }


def main():
    registry, _raw_registry = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert IDENTITIES.registry_semantic_sha256() == (
        IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert registry["activation"] == "proposal-only"
    assert registry["product_authority"] is False
    assert registry["compatibility_dispositions"][0]["status"] == (
        "compatibility_only_pending_item_accounted_migration")
    rejects(
        lambda: IDENTITIES.load_registry(require_released=True),
        "candidate identity overlay was treated as released")
    subject_registry, _subject_raw = SUBJECTS.load_registry(
        expected_semantic_sha256=SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert SUBJECTS.registry_semantic_sha256() == (
        SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert SUBJECTS.n_binding(subject_registry)[
        "artifact_subject_binding_profile"] == (
            "semantic-subject-only-from-proved-validity@v2")
    rejects(
        lambda: SUBJECTS.load_registry(require_released=True),
        "candidate subject/artifact successor was treated as released")

    dense_raw = _raw(_dense_fibonacci())
    sparse_raw = _raw(_sparse_fibonacci())
    dense = N.decode_n_blob(dense_raw)
    sparse = N.decode_n_blob(sparse_raw)
    N.validate_decoding(dense_raw, dense)
    N.validate_decoding(sparse_raw, sparse)
    assert dense["physical_blob"]["id"] != sparse["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        dense["logical_presentation"], sparse["logical_presentation"])
    assert dense["profile_validity_established"] is False
    assert dense["semantic_subject_minted"] is False
    assert dense["released_authority"] is False
    assert dense["product_authority"] is False

    reordered_sparse = _sparse_fibonacci()
    reordered_sparse["fusion_coefficients"].reverse()
    reordered = N.decode_n_blob(_raw(reordered_sparse))
    assert reordered["physical_blob"]["id"] != sparse["physical_blob"]["id"]
    assert CI.compare_identity_for_write(
        reordered["logical_presentation"], sparse["logical_presentation"])

    dense_proposition = N.build_validity_proposition(
        dense["logical_presentation"])
    sparse_proposition = N.build_validity_proposition(
        sparse["logical_presentation"])
    N.validate_validity_proposition(dense_proposition)
    assert CI.compare_identity_for_write(
        dense_proposition, sparse_proposition)
    assert dense_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert dense_proposition["payload"]["ordinary_replay"]["outcome"] == (
        "PROVED")
    assert dense_proposition["payload"]["independent_replay"]["outcome"] == (
        "PROVED")
    subject = N.semantic_subject_from_proposition(dense_proposition)

    component_registry, _component_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert COMPONENTS.registry_semantic_sha256() == (
        COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert component_registry["product_authority"] is False
    assert component_registry["scope_completion"] == (
        "n-scoped-candidate-only-no-global-role-closed")
    assert {
        row["role"] for row in component_registry["supplemental_components"]
    } == {
        "artifact_parser", "primary_artifact_validator",
        "proposition_validator", "subject_and_parent_validator",
    }
    assert set(component_registry["partially_implemented_roles"]) <= set(
        component_registry["open_roles"])
    parser = COMPONENTS.resolve_component(
        "artifact_parser", scope="n_coordinates")
    primary_validator = COMPONENTS.resolve_component(
        "primary_artifact_validator", scope="n_coordinates")
    proposition_validator = COMPONENTS.resolve_component(
        "proposition_validator", scope="based-ring-validity")
    subject_validator = COMPONENTS.resolve_component(
        "subject_and_parent_validator", scope="based_ring")
    component_decoding = parser(dense_raw)
    primary_validator(dense_raw, component_decoding)
    proposition_validator(dense_proposition)
    assert CI.compare_identity_for_write(
        subject_validator(dense_proposition), subject)
    role_scopes = (
        ("artifact_parser", "n_coordinates"),
        ("primary_artifact_validator", "n_coordinates"),
        ("proposition_validator", "based-ring-validity"),
        ("subject_and_parent_validator", "based_ring"),
    )
    component_bindings = [
        COMPONENTS.component_binding(role, scope=scope)
        for role, scope in role_scopes]
    component_ids = [identity["id"] for identity in component_bindings]
    assert len(set(component_ids)) == 4
    for identity, (role, scope) in zip(component_bindings, role_scopes):
        COMPONENTS.validate_component_binding(
            identity, role, scope=scope)
    tampered_component_payload = copy.deepcopy(component_bindings[0]["payload"])
    tampered_component_payload["resolved_scope"] = "f_coordinates"
    tampered_component = CI.mint_identity(
        component_bindings[0]["domain"], component_bindings[0]["namespace"],
        tampered_component_payload)
    rejects(
        lambda: COMPONENTS.validate_component_binding(
            tampered_component, "artifact_parser", scope="n_coordinates"),
        "self-consistent component remint changed its resolved scope")
    rejects(
        lambda: COMPONENTS.resolve_component(
            "artifact_locator", scope="n_coordinates"),
        "open component role was resolved")
    rejects(
        lambda: COMPONENTS.resolve_component(
            "artifact_parser", scope="f_coordinates"),
        "N-scoped component was resolved for an F scope")
    rejects(
        lambda: COMPONENTS.load_registry(require_released=True),
        "N component overlay was treated as released")

    relabelled = N.decode_n_blob(_raw(_relabelled_fibonacci()))
    assert relabelled["logical_presentation"]["id"] != (
        dense["logical_presentation"]["id"])
    relabelled_proposition = N.build_validity_proposition(
        relabelled["logical_presentation"])
    relabelled_subject = N.semantic_subject_from_proposition(
        relabelled_proposition)
    assert CI.compare_identity_for_write(subject, relabelled_subject)

    # Complete but inconsistent data is a proved-invalid presentation, not an
    # input error and never a semantic based-ring subject.
    wrong_dual = _dense_fibonacci()
    wrong_dual["dual_labels"] = ["x", "1"]
    wrong_decoding = N.decode_n_blob(_raw(wrong_dual))
    wrong_proposition = N.build_validity_proposition(
        wrong_decoding["logical_presentation"])
    assert wrong_proposition["payload"]["outcome"] == "PROVED_INVALID"
    assert wrong_proposition["payload"]["semantic_subject"] is None
    assert wrong_proposition["payload"]["ordinary_replay"]["outcome"] == (
        "DISPROVED")
    assert wrong_proposition["payload"]["independent_replay"]["outcome"] == (
        "DISPROVED")
    rejects(
        lambda: N.semantic_subject_from_proposition(wrong_proposition),
        "invalid presentation minted a semantic based-ring subject")

    # Arbitrary-size nonnegative integers are admitted by the coordinate
    # language.  The rank-two family x^2 = 1 + m x is a valid based ring for
    # every nonnegative integer m, so a huge m is preserved and proved rather
    # than being clipped by a historical enumeration window.
    large = _dense_fibonacci()
    large["coefficients"][-1] = 2 ** 100
    large_decoding = N.decode_n_blob(_raw(large))
    assert large_decoding["logical_presentation"]["payload"][
        "coefficients"][-1] == 2 ** 100
    large_proposition = N.build_validity_proposition(
        large_decoding["logical_presentation"])
    assert large_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert N.semantic_subject_from_proposition(large_proposition) is not None

    # A based ring is not assumed commutative.  Both exact paths accept the
    # nonabelian S3 group ring and mint its semantic subject only afterwards.
    noncommutative = N.decode_n_blob(_raw(_dense_s3_group_ring()))
    noncommutative_proposition = N.build_validity_proposition(
        noncommutative["logical_presentation"])
    assert noncommutative_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert N.semantic_subject_from_proposition(
        noncommutative_proposition) is not None

    # Exhaust the small rank-two differential fixture domain.  This is test
    # coverage only, not a scientific coefficient window or runtime route.
    rank_two_base = dense["logical_presentation"]["payload"]
    for coefficients in itertools.product(range(3), repeat=8):
        rank_two_payload = copy.deepcopy(rank_two_base)
        rank_two_payload["coefficients"] = list(coefficients)
        ordinary_valid = N._ordinary_replay(rank_two_payload)["outcome"] == (
            "PROVED")
        independent_valid = N.INDEPENDENT.replay(rank_two_payload)[
            "outcome"] == "PROVED"
        assert ordinary_valid == independent_valid

    rank_one = {
        "schema": N.BLOB_SCHEMA,
        "encoding_profile": N.DENSE_ENCODING,
        "basis_labels": ["unit|label"],
        "unit_label": "unit|label",
        "dual_labels": ["unit|label"],
        "coordinate_order": N.COORDINATE_ORDER,
        "fusion_convention": N.FUSION_CONVENTION,
        "value_language": N.VALUE_LANGUAGE,
        "coefficients": [1],
    }
    rank_one_decoding = N.decode_n_blob(_raw(rank_one))
    assert N.build_validity_proposition(
        rank_one_decoding["logical_presentation"])["payload"]["outcome"] == (
            "PROVED_VALID")

    incomplete = _dense_fibonacci()
    incomplete["coefficients"].pop()
    rejects(
        lambda: N.decode_n_blob(_raw(incomplete)),
        "dense tensor omitted one coordinate")
    boolean_value = _dense_fibonacci()
    boolean_value["coefficients"][0] = True
    rejects(
        lambda: N.decode_n_blob(_raw(boolean_value)),
        "Boolean was accepted as an integer coefficient")
    duplicate = _sparse_fibonacci()
    duplicate["fusion_coefficients"].append(copy.deepcopy(
        duplicate["fusion_coefficients"][0]))
    rejects(
        lambda: N.decode_n_blob(_raw(duplicate)),
        "sparse encoding repeated one coordinate")
    outside = _sparse_fibonacci()
    outside["fusion_coefficients"][0]["a"] = "outside"
    rejects(
        lambda: N.decode_n_blob(_raw(outside)),
        "sparse encoding used an out-of-domain label")
    zero_sparse = _sparse_fibonacci()
    zero_sparse["fusion_coefficients"][0]["n"] = 0
    rejects(
        lambda: N.decode_n_blob(_raw(zero_sparse)),
        "sparse encoding stored a nonpositive row")
    hidden_sparse_semantics = _sparse_fibonacci()
    del hidden_sparse_semantics["omitted_coordinate_semantics"]
    rejects(
        lambda: N.decode_n_blob(_raw(hidden_sparse_semantics)),
        "sparse omission-to-zero semantics were implicit")
    rejects(
        lambda: N.decode_n_blob(b"{\n  \"schema\": \"x\"\n}"),
        "noncanonical physical JSON bytes were accepted")
    rejects(
        lambda: N.decode_n_blob(
            b'{"schema":"atlas-n-coordinate-blob@v1-candidate",'
            b'"schema":"atlas-n-coordinate-blob@v1-candidate"}'),
        "duplicate JSON key was accepted")

    tampered_logical = copy.deepcopy(dense["logical_presentation"])
    tampered_logical["payload"]["coefficients"][-1] = 7
    rejects(
        lambda: N.validate_logical_presentation_identity(tampered_logical),
        "logical identity payload changed without remint")
    tampered_proposition_payload = copy.deepcopy(dense_proposition["payload"])
    tampered_proposition_payload["outcome"] = "PROVED_INVALID"
    reminted_tamper = CI.mint_identity(
        dense_proposition["domain"], dense_proposition["namespace"],
        tampered_proposition_payload)
    rejects(
        lambda: N.validate_validity_proposition(reminted_tamper),
        "self-consistent hash bypassed proposition replay")
    tampered_registry = copy.deepcopy(component_registry)
    tampered_registry["supplemental_components"][0][
        "supported_scopes"].append("f_coordinates")
    rejects(
        lambda: COMPONENTS.validate_registry(tampered_registry),
        "component scope changed without registry evolution")

    original_replay = N.INDEPENDENT.replay
    try:
        N.INDEPENDENT.replay = lambda payload: {
            "schema": N.INDEPENDENT.SCHEMA,
            "checker": N.INDEPENDENT.CHECKER,
            "outcome": "DISPROVED",
            "predicate": "mutation_control",
            "witness": {},
        }
        rejects(
            lambda: N.build_validity_proposition(
                dense["logical_presentation"]),
            "ordinary/independent replay disagreement was ignored")
    finally:
        N.INDEPENDENT.replay = original_replay

    print(
        "atlas_n_primary_artifact_test: blob/presentation separation, "
        "complete dense/sparse decoding, two exact validity replays, "
        "post-validity subject minting, noncommutative and exhaustive "
        "rank-two differential controls, and adversarial controls pass")


if __name__ == "__main__":
    main()
