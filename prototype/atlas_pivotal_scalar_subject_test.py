"""Scientific and adversarial controls for one scalar pivotal-child subject.

The positive controls intentionally traverse the real N -> F -> pivotal local
validity -> exact F-parent-stabilizer identity chain.  Timings are reported as
diagnostics only; no scientific result is accepted or rejected by a resource
threshold.
"""

import copy
import pickle
import time

import jsonschema
import subprocess

import atlas_f_primary_artifact as F
import atlas_f_primary_artifact_test as F_TEST
import atlas_pivotal_primary_artifact as P
import atlas_pivotal_scalar_subject as SUBJECT
import atlas_subject_artifact_registry_v8 as SUBJECTS
import atlas_validator_component_current_candidate as COMPONENT_DESCRIPTORS
import atlas_validator_component_current_runtime as COMPONENT_RUNTIME
import canonical_identity as CI
import db_schema as DBS
import kb_identity_v2 as K2


def rejects(action, label):
    try:
        action()
    except (
            ValueError, RuntimeError, jsonschema.ValidationError,
            subprocess.CalledProcessError):
        return
    raise AssertionError(
        "invalid scalar pivotal subject behavior accepted: " + label)


def _pointed_f(order, value=None):
    if value is None:
        value = lambda _a, _b, _c: F_TEST._rat(1)
    n_parent, n_proposition = F_TEST._pointed_n(order)
    document = F_TEST._compact_blob(
        n_parent, F_TEST._pointed_entries(order, value))
    decoding = F.decode_f_blob(CI.canonical_bytes(document))
    proposition, validation_context = (
        P._build_f_parent_validity_proposition_with_context(
            decoding["logical_presentation"], n_proposition))
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return (
        decoding["logical_presentation"], proposition, validation_context)


def _f_from_spec(spec):
    n_parent, n_proposition = F_TEST._n_from_spec(spec)
    document = F.blob_document_from_spec_v3(spec, n_parent)
    decoding = F.decode_f_blob(CI.canonical_bytes(document))
    proposition, validation_context = (
        P._build_f_parent_validity_proposition_with_context(
            decoding["logical_presentation"], n_proposition))
    assert proposition["payload"]["outcome"] == "PROVED_VALID"
    return (
        decoding["logical_presentation"], proposition, validation_context)


def _pivotal_proposition(
        f_parent, f_proposition, f_validation_context, coordinates):
    document = P.blob_document_from_coordinates(f_parent, coordinates)
    decoding = P.decode_pivotal_blob(CI.canonical_bytes(document))
    proposition, validation_context = (
        P._build_validity_proposition_with_context(
            decoding["logical_presentation"], f_proposition,
            f_validation_context=f_validation_context))
    return decoding, proposition, validation_context


def _v4_cocycle_spec():
    labels = ["1", "x", "y", "z"]
    bits = {
        "1": (0, 0), "x": (1, 0),
        "y": (0, 1), "z": (1, 1),
    }
    by_bits = {value: label for label, value in bits.items()}

    def add(left, right):
        a = bits[left]
        b = bits[right]
        return by_bits[(a[0] ^ b[0], a[1] ^ b[1])]

    fusion = [
        [a, b, add(a, b), 1]
        for a in labels for b in labels
    ]
    table = {}
    for a in labels[1:]:
        for b in labels[1:]:
            for c in labels[1:]:
                e = add(a, b)
                f = add(b, c)
                d = add(e, c)
                sign = -1 if bits[a][0] * bits[b][0] * bits[c][0] else 1
                table["|".join((a, b, c, d, e, f))] = F_TEST._rat(sign)
    return DBS.validate_spec_v3({
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "V4",
        "cat": "V4-pulled-back-nontrivial-Z2-cocycle-control",
        "labels": labels,
        "unit": "1",
        "N": fusion,
        "F": table,
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }), bits


def _v4_character(bits, functional):
    u, v = functional
    return {
        label: F_TEST._rat(
            -1 if (u * point[0] + v * point[1]) % 2 else 1)
        for label, point in bits.items()
    }


def _remint_child(kernel, payload):
    changed = copy.deepcopy(kernel)
    old = kernel["semantic_subject"]
    changed["semantic_subject"] = CI.mint_identity(
        old["domain"], old["namespace"], payload)
    return changed


def _remint_parent_signature(kernel, signature):
    changed = copy.deepcopy(kernel)
    old_parent = kernel["fusion_parent_subject"]
    ring = old_parent["payload"]["based_ring_identity"]["payload"]
    parent = K2.mint_spine_identity(
        "F", ring["labels"], ring["unit"], ring["N"],
        canonical_f_orbit_signature=CI.canonical_json(signature))
    old_child = kernel["semantic_subject"]
    child_payload = copy.deepcopy(old_child["payload"])
    child_payload["parent"] = {
        "schema": "canonical-identity-reference@v1",
        "id": parent["id"],
        "canonical_identity": copy.deepcopy(parent),
    }
    changed["fusion_parent_subject"] = parent
    changed["semantic_subject"] = CI.mint_identity(
        old_child["domain"], old_child["namespace"], child_payload)
    return changed


def main():
    started = time.perf_counter()

    subject_registry, _subject_raw = SUBJECTS.load_registry(
        expected_semantic_sha256=
            SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert SUBJECTS.registry_semantic_sha256() == (
        SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    binding = SUBJECTS.pivotal_binding(subject_registry)
    scalar, matrix = binding["semantic_subject_resolution"]
    assert scalar["status"] == (
        "content_bound_candidate_available_not_released")
    assert scalar["identity_profile"] == {
        "object_kind": "categorical_refinement_child",
        "identity_profile": "pivotal-refinement-child-key@v1",
        "equivalence_ruleset": "equivalence@v1-parent-stabilizer@v1",
    }
    assert matrix == {
        "applicability": "genuine-multiplicity-matrix-presentation",
        "status": "unresolved_general_matrix_equivalence_v2",
        "identity_profile": None,
    }
    profile = binding["scalar_equivalence_profile"]
    assert profile["canonicalization"] == (
        "canonical-parent-signature-minimizer-orbit@v1")
    assert profile["global_child_set_disposition"] == (
        "not-computed-by-single-child-resolver")
    assert subject_registry["product_authority"] is False
    rejects(
        lambda: SUBJECTS.load_registry(require_released=True),
        "candidate subject registry was treated as released")
    mutated_subject_registry = copy.deepcopy(subject_registry)
    mutated_subject_registry["replacement_bindings"][0][
        "scalar_equivalence_profile"]["parent_stabilizer"] = "Aut(N)"
    rejects(
        lambda: SUBJECTS.validate_registry(mutated_subject_registry),
        "exact F-parent stabilizer was widened to all ring automorphisms")

    base_registry, _raw = SUBJECTS.BASE.load_registry(
        expected_semantic_sha256=SUBJECTS.BASE_SEMANTIC_SHA256)
    changed_base = copy.deepcopy(base_registry)
    changed_base["product_authority"] = True
    rejects(
        lambda: SUBJECTS.load_registry(base_document=changed_base),
        "caller labelled a changed base registry as already validated")
    identity_registry, _raw = SUBJECTS.IDENTITIES.load_registry(
        expected_semantic_sha256=SUBJECTS.IDENTITY_SEMANTIC_SHA256)
    changed_identity = copy.deepcopy(identity_registry)
    changed_identity["product_authority"] = True
    rejects(
        lambda: SUBJECTS.load_registry(identity_document=changed_identity),
        "caller labelled a changed identity registry as already validated")

    # Rank one has no independent nonunit F coordinate but still has one
    # complete pivotal coordinate.  Empty F space is not missing input.
    rank_one_f, rank_one_f_proposition, rank_one_f_context = _pointed_f(1)
    (
        _rank_one_decoding, rank_one_proposition, rank_one_context,
    ) = _pivotal_proposition(
        rank_one_f, rank_one_f_proposition, rank_one_f_context,
        {"g0": F_TEST._rat(1)})
    assert rank_one_proposition["payload"]["outcome"] == "PROVED_VALID"
    rank_one = SUBJECT._resolve_scalar_subject_from_validated_proposition(
        rank_one_proposition, rank_one_context)
    assert rank_one["kernel_receipt"]["scalar_f_coordinate_count"] == 0
    assert rank_one["kernel_receipt"]["simple_coordinate_count"] == 1

    # The two spherical pivotal structures on trivial-F Vec(Z2) are distinct
    # children of the same exact fusion-category parent.
    z2_f, z2_f_proposition, z2_f_context = _pointed_f(2)
    original_f_replay = F._run_replays

    def reject_duplicate_f_replay(*_args, **_kwargs):
        raise AssertionError(
            "validated exact F parent was executed more than once")

    F._run_replays = reject_duplicate_f_replay
    try:
        (
            _positive_decoding, positive_proposition, positive_context,
        ) = _pivotal_proposition(
            z2_f, z2_f_proposition, z2_f_context,
            {"g0": F_TEST._rat(1), "g1": F_TEST._rat(1)})
        (
            _negative_decoding, negative_proposition, negative_context,
        ) = _pivotal_proposition(
            z2_f, z2_f_proposition, z2_f_context,
            {"g0": F_TEST._rat(1), "g1": F_TEST._rat(-1)})
    finally:
        F._run_replays = original_f_replay
    assert positive_proposition["payload"]["classification"] == {
        "pivotal": True, "spherical": True}
    assert negative_proposition["payload"]["classification"] == {
        "pivotal": True, "spherical": True}
    original_pivotal_replay = P._run_replay

    def reject_duplicate_pivotal_replay(*_args, **_kwargs):
        raise AssertionError(
            "validated exact pivotal child was executed more than once")

    P._run_replay = reject_duplicate_pivotal_replay
    try:
        positive = SUBJECT._resolve_scalar_subject_from_validated_proposition(
            positive_proposition, positive_context)
        negative = SUBJECT._resolve_scalar_subject_from_validated_proposition(
            negative_proposition, negative_context)
    finally:
        P._run_replay = original_pivotal_replay
    # The registered one-argument component keeps its full independent replay
    # path.  Its output must be byte-for-byte identical to the execution-local
    # reuse path; the context changes execution only, never scientific data.
    assert CI.canonical_bytes(
        SUBJECT.resolve_scalar_subject(positive_proposition)) == (
            CI.canonical_bytes(positive))
    changed_proposition_payload = copy.deepcopy(positive_proposition["payload"])
    changed_proposition_payload["released_authority"] = True
    changed_proposition = CI.mint_identity(
        positive_proposition["domain"], positive_proposition["namespace"],
        changed_proposition_payload)
    rejects(
        lambda: SUBJECT._resolve_scalar_subject_from_validated_proposition(
            changed_proposition, positive_context),
        "pivotal context was reused for changed canonical bytes")
    rejects(
        lambda: SUBJECT._resolve_scalar_subject_from_validated_proposition(
            positive_proposition, z2_f_context),
        "F-parent context was confused with a pivotal-child context")
    try:
        pickle.dumps(positive_context)
    except TypeError:
        pass
    else:
        raise AssertionError(
            "process-local validation context became serializable")
    assert positive["semantic_subject"]["id"] == (
        "CH2-sha256-"
        "97bf19659c4dfe5f0bc9f5df05648a6d9b074ea80c7db61496de6e02de9f7192")
    assert CI.compare_identity_for_write(
        positive["fusion_parent_subject"],
        negative["fusion_parent_subject"])
    assert positive["semantic_subject"]["id"] != (
        negative["semantic_subject"]["id"])
    for resolution in (positive, negative):
        assert resolution["equivalence_computed"] is True
        assert resolution["global_refinement_enumeration_computed"] is False
        assert resolution["released_authority"] is False
        assert resolution["product_authority"] is False

    # Inversion is in the exact trivial-F Z3 parent stabilizer.  It identifies
    # the two non-real, nonspherical characters, while the trivial spherical
    # child remains distinct.
    z3_f, z3_f_proposition, z3_f_context = _pointed_f(3)
    z3_coordinates = (
        {
            "g0": F_TEST._rat(1),
            "g1": F_TEST._rat(1),
            "g2": F_TEST._rat(1),
        },
        {
            "g0": F_TEST._rat(1),
            "g1": F_TEST._zeta3(1),
            "g2": F_TEST._zeta3(2),
        },
        {
            "g0": F_TEST._rat(1),
            "g1": F_TEST._zeta3(2),
            "g2": F_TEST._zeta3(1),
        },
    )
    z3_rows = [
        _pivotal_proposition(
            z3_f, z3_f_proposition, z3_f_context, coordinates)
        for coordinates in z3_coordinates
    ]
    z3_propositions = [row[1] for row in z3_rows]
    z3_contexts = [row[2] for row in z3_rows]
    assert z3_propositions[0]["payload"]["classification"] == {
        "pivotal": True, "spherical": True}
    assert all(
        proposition["payload"]["classification"] == {
            "pivotal": True, "spherical": False}
        for proposition in z3_propositions[1:])
    z3_subjects = [
        SUBJECT._resolve_scalar_subject_from_validated_proposition(
            proposition, context)["semantic_subject"]
        for proposition, context in zip(z3_propositions, z3_contexts)
    ]
    assert z3_subjects[0]["id"] != z3_subjects[1]["id"]
    assert CI.compare_identity_for_write(z3_subjects[1], z3_subjects[2])

    # scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
    # scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
    # Pulling the nontrivial normalized Z2 cocycle back along V4 -> Z2 gives
    # six Aut(N) actions but only two exact F-parent stabilizers.  Therefore
    # its four characters must partition as [1,1,2], not the erroneous [1,3]
    # obtained by quotienting by all of Aut(N).
    v4_spec, v4_bits = _v4_cocycle_spec()
    v4_f, v4_f_proposition, v4_f_context = _f_from_spec(v4_spec)
    v4_rows = [
        _pivotal_proposition(
            v4_f, v4_f_proposition, v4_f_context,
            _v4_character(v4_bits, functional))
        for functional in ((0, 0), (1, 0), (0, 1), (1, 1))
    ]
    v4_propositions = [row[1] for row in v4_rows]
    v4_contexts = [row[2] for row in v4_rows]
    assert all(
        proposition["payload"]["outcome"] == "PROVED_VALID"
        for proposition in v4_propositions)
    v4_resolutions = [
        SUBJECT._resolve_scalar_subject_from_validated_proposition(
            proposition, context)
        for proposition, context in zip(v4_propositions, v4_contexts)
    ]
    groups = {}
    for resolution in v4_resolutions:
        groups.setdefault(resolution["semantic_subject"]["id"], []).append(
            resolution["semantic_subject"])
    assert sorted(len(group) for group in groups.values()) == [1, 1, 2]
    assert all(
        all(CI.compare_identity_for_write(group[0], member)
            for member in group[1:])
        for group in groups.values())
    v4_parent = v4_resolutions[0]["fusion_parent_subject"]
    assert v4_parent["payload"]["based_ring_identity"]["payload"][
        "automorphism_order"] == 6
    assert all(CI.compare_identity_for_write(
        v4_parent, resolution["fusion_parent_subject"])
        for resolution in v4_resolutions)

    (
        _invalid_decoding, invalid_proposition, _invalid_context,
    ) = _pivotal_proposition(
        z2_f, z2_f_proposition, z2_f_context,
        {"g0": F_TEST._rat(1), "g1": F_TEST._rat(2)})
    assert invalid_proposition["payload"]["outcome"] == "PROVED_INVALID"
    rejects(
        lambda: SUBJECT.resolve_scalar_subject(invalid_proposition),
        "proved-invalid pivotal data acquired a semantic child")

    # The independently constructed Rep(A4) parent passes complete matrix
    # pivotal validity, then fails closed specifically at unresolved matrix
    # equivalence rather than entering the scalar stabilizer kernel.
    a4_f, a4_f_proposition, a4_f_context = _f_from_spec(
        F_TEST._a4_exact_spec())
    a4_labels = a4_f["payload"]["basis_labels"]
    _a4_decoding, a4_proposition, a4_context = _pivotal_proposition(
        a4_f, a4_f_proposition, a4_f_context,
        {label: F_TEST._rat(1) for label in a4_labels})
    assert a4_proposition["payload"]["outcome"] == "PROVED_VALID"
    assert a4_proposition["payload"]["semantic_identity_resolution"] == {
        "required": True,
        "computed": False,
        "genuine_multiplicity": True,
        "status": "UNRESOLVED_GENERAL_MATRIX_EQUIVALENCE_V2",
    }
    rejects(
        lambda: SUBJECT._resolve_scalar_subject_from_validated_proposition(
            a4_proposition, a4_context),
        "genuine multiplicity entered scalar pivotal equivalence")

    # Every claimed receipt field is either replayed structurally in Python or
    # explicitly remains an open independent-mathematical-replay obligation.
    kernel = positive["kernel_receipt"]
    changed_count = copy.deepcopy(kernel)
    changed_count["scalar_f_coordinate_count"] += 1
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_count, positive_proposition),
        "kernel changed the complete F-coordinate count")
    changed_orbit_count = copy.deepcopy(kernel)
    changed_orbit_count["parent_stabilizer_coordinate_orbit_size"] += 1
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_orbit_count, positive_proposition),
        "kernel changed the child-orbit-size receipt")
    changed_global_claim = copy.deepcopy(kernel)
    changed_global_claim["global_refinement_enumeration_computed"] = True
    rejects(
        lambda: SUBJECT._validate_kernel(
            changed_global_claim, positive_proposition),
        "single-child kernel claimed global refinement enumeration")
    duplicate_payload = copy.deepcopy(kernel["semantic_subject"]["payload"])
    duplicate_payload[
        "canonical_parent_minimizer_coordinate_orbit"].append(copy.deepcopy(
            duplicate_payload[
                "canonical_parent_minimizer_coordinate_orbit"][0]))
    rejects(
        lambda: SUBJECT._validate_kernel(
            _remint_child(kernel, duplicate_payload), positive_proposition),
        "reminted child contained a duplicate stabilizer image")
    signature = CI.loads_exact_json(
        kernel["fusion_parent_subject"]["payload"][
            "canonical_f_orbit_signature"])
    malformed_signature = copy.deepcopy(signature)
    malformed_signature["support_pattern"].append(1)
    rejects(
        lambda: SUBJECT._validate_kernel(
            _remint_parent_signature(kernel, malformed_signature),
            positive_proposition),
        "reminted parent changed the complete F-signature universe")

    component_runtime = (
        COMPONENT_RUNTIME.open_default_current_validator_callbacks())
    component_registry = component_runtime.component_registry.document
    assert component_runtime.product_authority is False
    assert component_runtime.release_authority is False
    assert component_registry["product_authority"] is False
    assert component_registry["callbacks_activated"] is False
    assert component_registry["global_role_completion_claimed"] is False
    resolver = component_runtime.resolve_component(
        "subject_and_parent_validator", scope="pivotal_coordinates_scalar")
    assert resolver is SUBJECT.semantic_subject_from_proposition
    component_binding = component_runtime.callback_binding(
        "subject_and_parent_validator",
        scope="pivotal_fusion_category_scalar")
    component_runtime.validate_callback_binding(
        component_binding, "subject_and_parent_validator",
        scope="pivotal_fusion_category_scalar")
    rejects(
        lambda: component_runtime.resolve_component(
            "subject_and_parent_validator",
            scope="pivotal_coordinates_matrix"),
        "scalar pivotal subject component was resolved for matrix data")
    rejects(
        lambda: component_runtime.resolve_component(
            "subject_and_parent_validator", scope="pivotal_coordinates"),
        "local-validity scope was confused with scalar child identity")
    changed_component_registry = copy.deepcopy(component_registry)
    changed_component_registry["scoped_component_implementations"][0][
        "component"][
        "semantic_contract"] = "presentation-equality"
    rejects(
        lambda: COMPONENT_DESCRIPTORS.
            loads_current_validator_component_registry(
                CI.canonical_bytes(changed_component_registry) + b"\n"),
        "component parent-stabilizer semantics were caller-mutable")

    elapsed = time.perf_counter() - started
    print(
        "atlas_pivotal_scalar_subject_test: rank-one, Z2 distinct children, "
        "Z3 inversion, V4 exact-parent-stabilizer [1,1,2] partition, "
        "Rep(A4) matrix fail-closure, registry/content/tamper controls, and "
        "no-global-completeness boundary pass; diagnostic_seconds=%.2f" %
        elapsed)


if __name__ == "__main__":
    main()
