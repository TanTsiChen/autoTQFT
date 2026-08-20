"""Focused scientific and adversarial tests for the ADR-0045 first vertical."""

import builtins
import hashlib
import json

import canonical_identity as CI
import external_exact_negative as NEG
import external_exact_negative_independent as INDEPENDENT
import external_record_native_claim_profile as NATIVE
import source_universe as SOURCE


RECORD_ID = "anyonwiki:based-ring:FR_6_1_2_1"
MAPPING_ID = RECORD_ID + ":exact-invariants@v1"


def _permutation_compose(left, right):
    return tuple(left[right[index] - 1] for index in range(3))


def _s3_tensor():
    permutations = [
        (1, 2, 3),
        (2, 1, 3),
        (1, 3, 2),
        (3, 2, 1),
        (2, 3, 1),
        (3, 1, 2),
    ]
    labels = [str(index) for index in range(1, 7)]
    index = {permutation: position for position, permutation in enumerate(
        permutations)}
    coefficients = []
    for left_index, left in enumerate(permutations):
        for right_index, right in enumerate(permutations):
            product = _permutation_compose(left, right)
            coefficients.append([
                labels[left_index], labels[right_index],
                labels[index[product]], 1,
            ])
    return {
        "labels": labels,
        "unit": "1",
        "coefficients": coefficients,
        "zero_coefficients_implicit": True,
    }


def _invariant(tensor=None, *, provenance="SOURCE_EXACT_FIELD"):
    tensor = _s3_tensor() if tensor is None else tensor
    return SOURCE.seal_exact_reference_invariants({
        "authority": SOURCE.INVARIANT_AUTHORITY,
        "source_id": "anyonwiki",
        "source_record_id": RECORD_ID,
        "mapping_id": MAPPING_ID,
        "invariants": {
            "rank": len(tensor["labels"]),
            "fusion_tensor": tensor,
            "exact_comparison_fields": ["rank", "fusion_tensor"],
            "field_provenance": [
                {"field": "rank", "basis": "SOURCE_EXACT_FIELD"},
                {"field": "fusion_tensor", "basis": provenance},
            ],
        },
        "comparison_authority": (
            "necessary_invariants_may_prove_distinctness_but_never_equivalence"),
    })


def _pretty_raw(document):
    return (
        json.dumps(document, indent=1, sort_keys=True, ensure_ascii=False) +
        "\n").encode("utf-8")


def _put(artifacts, schema, raw, media_type="application/json"):
    reference = NATIVE.artifact_reference(
        schema, raw, media_type=media_type)
    artifacts[reference["artifact_id"]] = raw
    return reference


def _native_profile(
        invariant_raw, *, state="F", assertion_profile=None,
        raw_token=b"F", payload_token="F", extra_raw_token=None,
        epistemic_qualifier="source-explicit-assertion@v1-candidate",
        convention="anyonwiki-losmffr-source-boolean-table@v1-candidate",
        units=None, coordinate_ordering=None):
    artifacts = {}
    invariant_sha = hashlib.sha256(invariant_raw).hexdigest()
    source_record = {
        "record_id": RECORD_ID,
        "comparison_mappings": [{
            "mapping_id": MAPPING_ID,
            "mapping_kind": "exact_necessary_invariants",
            "state": "AVAILABLE",
            "artifact": {
                "file": "mappings/anyonwiki/control.invariants.json",
                "byte_length": len(invariant_raw),
                "sha256": invariant_sha,
                "schema": SOURCE.INVARIANT_SCHEMA,
                "artifact_layer": "validation_derived",
                "source_assertion": False,
            },
        }],
    }
    snapshot = _put(
        artifacts, "anyonwiki-source-snapshot-binding@v1-candidate",
        CI.canonical_bytes({"snapshot": "focused-control"}))
    record = _put(
        artifacts, "source-local-record@v1",
        CI.canonical_bytes(source_record))
    occurrence = NATIVE.build_source_occurrence(
        "anyonwiki", RECORD_ID,
        NATIVE.build_source_locator(
            "SOURCE_LOCAL_LOGICAL_KEY",
            "records/anyonwiki/based-ring/FR_6_1_2_1"),
        snapshot, record)
    bindings = {
        "parse_envelope": _put(
            artifacts, "anyonwiki-native-claim-parse-envelope@v1-candidate",
            CI.canonical_bytes({"role": "parse-envelope"})),
        "source_schema": _put(
            artifacts, "anyonwiki-native-claim-semantics@v1-candidate",
            CI.canonical_bytes({"role": "source-schema"})),
        "source_adapter": _put(
            artifacts, "anyonwiki-native-claim-adapter-source@v1-candidate",
            b"focused adapter bytes\n", media_type="text/plain"),
        "semantic_profile": _put(
            artifacts, "anyonwiki-native-claim-semantics@v1-candidate",
            CI.canonical_bytes({"role": "semantic-profile"})),
    }
    item_key = "ring-categorifiability-status:bfc"
    field_key = "ring-categorifiability-status/bfc"
    if state == "BLANK":
        raw_fields = []
        items = [NATIVE.build_non_assertion_item(
            occurrence, bindings, item_key, "SOURCE_FIELD_ABSENT",
            [field_key], [],
            detail_profile="anyonwiki-blank-table-cell-not-false@v1-candidate")]
    else:
        raw_reference = _put(
            artifacts, "anyonwiki-source-raw-field@v1-candidate", raw_token,
            media_type="text/plain")
        field = NATIVE.build_raw_field(
            occurrence, bindings, field_key, "focused-ring-list-item",
            NATIVE.build_field_locator(
                "source-specific-logical-key@v1",
                "losmffr/rows/FR_6_1_2_1/BFC"),
            raw_reference)
        raw_fields = [field]
        item_field_keys = [field_key]
        item_raw_ids = [field["raw_field_id"]]
        if extra_raw_token is not None:
            extra_key = "ring-categorifiability-status/bfc-extra"
            extra_reference = _put(
                artifacts, "anyonwiki-source-raw-field@v1-candidate",
                extra_raw_token, media_type="text/plain")
            extra_field = NATIVE.build_raw_field(
                occurrence, bindings, extra_key, "focused-ring-list-item",
                NATIVE.build_field_locator(
                    "source-specific-logical-key@v1",
                    "losmffr/rows/FR_6_1_2_1/BFC-extra"),
                extra_reference)
            raw_fields.append(extra_field)
            item_field_keys.append(extra_key)
            item_raw_ids.append(extra_field["raw_field_id"])
        payload_raw = CI.canonical_bytes({
            "schema": "anyonwiki-source-assertion-payload@v1-candidate",
            "claim_kind": (
                "independent_structure_source_negative_boolean_over_complex"),
            "based_ring_source_key": "FR_6_1_2_1",
            "structure_profile": "braided-fusion-category@v1",
            "source_boolean": False,
            "source_token": payload_token,
            "source_polarity": (
                "SOURCE_NEGATIVE_BOOLEAN_ASSERTION_NO_THEOREM_AUTHORITY"),
            "source_correctness_authority_asserted": False,
            "source_nonexistence_asserted": True,
            "nonexistence_theorem_authority_asserted": False,
            "same_witness_as_other_columns_asserted": False,
        })
        payload = _put(
            artifacts, "anyonwiki-source-assertion-payload@v1-candidate",
            payload_raw)
        items = [NATIVE.build_assertion_item(
            occurrence, bindings, item_key, item_field_keys,
            item_raw_ids,
            assertion_profile=(
                assertion_profile or
                "braided-fusion-category-source-negative-boolean-over-"
                "complex@v1-candidate"),
            assertion_payload=payload,
            subject_level="based-ring-source-occurrence@v1-candidate",
            source_subject_key=RECORD_ID,
            epistemic_qualifier=epistemic_qualifier,
            conventions=NATIVE.explicit_profiles(
                "DECLARED", [convention]),
            units=(
                NATIVE.explicit_profiles("NOT_APPLICABLE")
                if units is None else units),
            coordinate_ordering=(
                NATIVE.explicit_profiles("NOT_APPLICABLE")
                if coordinate_ordering is None else coordinate_ordering),
            comparison_mode="EXACT_EQUALITY_REQUIRED")]
    declared_raw_field_keys = (
        [] if state == "BLANK" else
        [row["source_field_occurrence_key"] for row in raw_fields])
    profile = NATIVE.build_profile(
        source_occurrence=occurrence,
        bindings=bindings,
        raw_fields=raw_fields,
        items=items,
        adapter_declared_native_item_keys=[item_key],
        adapter_declared_raw_field_occurrence_keys=(
            declared_raw_field_keys),
        adapter_declared_source_field_occurrence_keys=(
            [field_key] if state == "BLANK" else declared_raw_field_keys))
    return profile, artifacts


def _must_fail(action, exception=ValueError):
    try:
        action()
    except exception:
        return
    raise AssertionError("invalid exact-negative candidate was accepted")


def _must_be_operational_when_independent_import_is_unavailable(action):
    original_import = builtins.__import__

    def unavailable_import(name, globals=None, locals=None, fromlist=(),
                           level=0):
        if level == 0 and name == "external_exact_negative_independent":
            raise ImportError("simulated independent replay import failure")
        return original_import(name, globals, locals, fromlist, level)

    builtins.__import__ = unavailable_import
    try:
        _must_fail(action, NEG.ExactNegativeOperationalUnavailable)
    finally:
        builtins.__import__ = original_import


def _reseal_component(component):
    body = {
        key: value for key, value in component.items()
        if key != "component_id"}
    component["component_id"] = NEG._identifier(
        "exact-negative-component-sha256-", NEG._COMPONENT_PROTOCOL, body)


def _reseal_primary(proof):
    proof["proof_id"] = NEG._identifier(
        "exact-negative-primary-proof-sha256-",
        NEG._PRIMARY_PROOF_PROTOCOL, proof["body"])


def _reseal_applicability(document):
    document["applicability_id"] = NEG._identifier(
        "external-record-assertion-certificate-applicability-sha256-",
        NEG._APPLICABILITY_PROTOCOL, document["body"])


def _legacy_v1_applicability(document):
    legacy = _copy(document)
    legacy["schema"] = NEG.V1_APPLICABILITY_SCHEMA
    legacy["body"]["authority"] = NEG.V1_APPLICABILITY_AUTHORITY
    current = legacy["body"].pop("item_assessment")
    legacy["body"]["assessment"] = {
        "source_assertion_polarity_preserved": current[
            "source_assertion_polarity_preserved"],
        "exact_negative_candidate_evidence_replayed": current[
            "exact_negative_candidate_evidence_replayed"],
        "released_terminal_assertion_support": current[
            "released_terminal_item_support"],
        "record_disposition": "unresolved",
        "external_error_claimed": current["external_error_claimed"],
        "source_correctness_claimed": current[
            "source_correctness_claimed"],
        "blocking_requirements": current["blocking_requirements"],
    }
    legacy["applicability_id"] = NEG._identifier(
        "external-record-assertion-certificate-applicability-sha256-",
        NEG._V1_APPLICABILITY_PROTOCOL, legacy["body"])
    return legacy


def _walk_exact_json(value):
    yield value
    if isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from _walk_exact_json(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk_exact_json(child)


def _certificate(invariant):
    proposition = NEG.build_braided_nonexistence_proposition(invariant)
    primary = NEG.build_primary_theorem_obstruction(proposition)
    independent = INDEPENDENT.replay(proposition, primary)
    certificate = NEG.build_certificate(
        proposition, primary, independent)
    assert INDEPENDENT.replay_certificate(certificate) == independent
    return proposition, primary, independent, certificate


def main():
    invariant = _invariant()
    invariant_raw = _pretty_raw(invariant)
    proposition, primary, independent, certificate = _certificate(invariant)

    witness = primary["body"]["noncommutativity_witness"]
    assert witness["n_ab_to_c"] != witness["n_ba_to_c"]
    assert independent["body"][
        "reconstructed_noncommutativity_witness"] == witness
    assert independent["body"]["local_k0_derivation"] == primary["body"][
        "local_k0_derivation"]
    assert independent["body"]["local_k0_derivation"][
        "checked_coordinate_count"] == 6 ** 3
    assert independent["body"]["implementation"]["component_id"] != (
        primary["body"]["implementation"]["component_id"])
    assert proposition["body"]["quantifiers"]["finite_search_bound"] is None
    assert proposition["body"]["quantifiers"]["operational_bound"] is None
    assert not issubclass(
        NEG.ExactNegativeUnresolved, NEG.ExactNegativeRejected)
    assert issubclass(NEG.ExactNegativeOperationalUnavailable, RuntimeError)
    assert not issubclass(
        NEG.ExactNegativeOperationalUnavailable, NEG.ExactNegativeRejected)
    assert not issubclass(NEG.ExactNegativeOperationalUnavailable, ValueError)
    theorem = primary["body"]["theorem"]
    assert theorem["reference_binding"]["locator"]["numbered_result"] == (
        "Remark 4.14.9")
    assert theorem["reference_binding"]["source"]["doi"] == (
        "10.1090/surv/205")
    assert theorem["reference_binding"]["pin"]["sha256"] == (
        "a40d076197b666d8b3b231ac59748a95f9b311d49ce57f4024c0da8308796db3")
    assert theorem["reference_binding"]["role"]["registered_fact"] == (
        "a_braided_tensor_category_has_commutative_grothendieck_ring")
    assert primary["body"]["local_k0_derivation"] == {
        "registered_premise": (
            "braided_tensor_category_implies_commutative_grothendieck_ring"),
        "basis_rule": (
            "simple_object_classes_are_a_Z_basis_so_equal_products_have_"
            "equal_coefficients"),
        "derived_universal_equation": "N_ab_to_c_equals_N_ba_to_c",
        "checked_coordinate_count": 6 ** 3,
        "first_violated_equation": witness,
        "all_required_equalities_hold": False,
    }

    # A content-address-like envelope is insufficient: both implementation
    # paths resolve actual repo bytes and bind their common canonicalizer and
    # runtime dependencies.  Recomputed IDs cannot make an absent path or a
    # mutated runtime dependency executable evidence.
    for mutation in ("primary_path", "dependency_path", "runtime"):
        forged_component_primary = _copy(primary)
        component = forged_component_primary["body"]["implementation"]
        if mutation == "primary_path":
            component["content"]["repo_relative_path"] = (
                "prototype/does_not_exist_exact_negative.py")
        elif mutation == "dependency_path":
            component["shared_dependencies"][0]["content"][
                "repo_relative_path"] = "prototype/missing_canonicalizer.py"
        else:
            component["runtime"]["python_version"][2] += 1
        _reseal_component(component)
        _reseal_primary(forged_component_primary)
        _must_fail(lambda value=forged_component_primary:
                   NEG.validate_primary_proof(value, proposition))

    forged_independent_path = _copy(independent)
    forged_independent_path["body"]["implementation"]["content"][
        "repo_relative_path"] = "prototype/missing_independent_replay.py"
    _reseal_component(forged_independent_path["body"]["implementation"])
    forged_independent_path["replay_id"] = NEG._identifier(
        "exact-negative-independent-replay-sha256-",
        NEG._INDEPENDENT_REPLAY_PROTOCOL, forged_independent_path["body"])
    _must_fail(lambda: NEG.validate_independent_replay(
        forged_independent_path, proposition, primary))

    forged_independent_count = _copy(independent)
    forged_independent_count["body"]["local_k0_derivation"][
        "checked_coordinate_count"] -= 1
    forged_independent_count["replay_id"] = NEG._identifier(
        "exact-negative-independent-replay-sha256-",
        NEG._INDEPENDENT_REPLAY_PROTOCOL, forged_independent_count["body"])
    _must_fail(lambda: NEG.validate_independent_replay(
        forged_independent_count, proposition, primary))

    aliased_replay = _copy(independent)
    aliased_replay["body"]["implementation"] = _copy(
        primary["body"]["implementation"])
    aliased_replay["body"]["primary_implementation_reused"] = True
    aliased_replay["replay_id"] = NEG._identifier(
        "exact-negative-independent-replay-sha256-",
        NEG._INDEPENDENT_REPLAY_PROTOCOL, aliased_replay["body"])
    _must_fail(lambda: NEG.build_certificate(
        proposition, primary, aliased_replay))
    _must_be_operational_when_independent_import_is_unavailable(
        lambda: NEG.build_certificate(
            proposition, primary, independent))

    profile, artifacts = _native_profile(invariant_raw)
    application = NEG.build_anyonwiki_bfc_applicability(
        profile, artifacts, invariant_raw, proposition, certificate)
    application_document = application.document
    application_closure = application.artifact_closure()
    assert NEG.validate_applicability(
        application_document, application_closure) == application_document
    assessment = application["body"]["item_assessment"]
    assert assessment["item_support_state"] == "OPEN"
    assert assessment["released_terminal_item_support"] is False
    assert assessment["external_error_claimed"] is False
    assert assessment["source_correctness_claimed"] is False
    assert application["body"]["translation"][
        "source_false_used_as_theorem"] is False
    assert all(
        value is False
        for value in application["body"]["claim_boundaries"].values())
    forbidden_record_values = {
        "native_profile_reproduced", "scientific_error_disposition",
        "metadata_only", "source_integrity_disposition", "unresolved",
    }
    flattened_application = tuple(_walk_exact_json(application_document))
    assert "record_disposition" not in flattened_application
    assert forbidden_record_values.isdisjoint(
        value for value in flattened_application if isinstance(value, str))
    assert NEG.loads_exact_document(
        CI.canonical_bytes(certificate), NEG.validate_certificate
    ) == certificate
    assert INDEPENDENT.replay_canonical_bytes(
        CI.canonical_bytes(certificate)) == independent
    assert NEG.loads_exact_applicability(
        application.document_raw,
        application_closure) == application_document
    _must_fail(lambda: NEG.loads_exact_applicability(
        application.document_raw + b" ", application_closure))

    # v1 is never a current item interface.  Only the explicit migration path
    # may replay its complete closure and remint the identical v2 OPEN item.
    legacy_v1 = _legacy_v1_applicability(application_document)
    _must_fail(lambda: NEG.validate_applicability(
        legacy_v1, application_closure))
    _must_fail(lambda: NEG.loads_exact_applicability(
        CI.canonical_bytes(legacy_v1), application_closure))
    migrated = NEG.migrate_v1_applicability_to_item_open(
        legacy_v1, application_closure)
    assert migrated.document == application_document
    _must_be_operational_when_independent_import_is_unavailable(
        lambda: NEG.migrate_v1_applicability_to_item_open(
            legacy_v1, application_closure))
    forged_legacy = _copy(legacy_v1)
    forged_legacy["body"]["assessment"]["record_disposition"] = (
        "native_profile_reproduced")
    forged_legacy["applicability_id"] = NEG._identifier(
        "external-record-assertion-certificate-applicability-sha256-",
        NEG._V1_APPLICABILITY_PROTOCOL, forged_legacy["body"])
    _must_fail(lambda: NEG.migrate_v1_applicability_to_item_open(
        forged_legacy, application_closure))

    # The persisted validator consumes every named exact input.  Mutating one
    # byte of profile, selected item, source record, mapping, invariant, or
    # certificate independently must fail closed rather than trusting IDs in
    # the document.
    inputs = application_document["body"]["validation_inputs"]
    mutation_ids = {
        "profile": inputs["native_profile"]["artifact_id"],
        "item": inputs["selected_item"]["artifact_id"],
        "source_token": application_document["body"]["source_item"][
            "source_token_artifact_id"],
        "record": inputs["source_record"]["artifact_id"],
        "mapping": inputs["source_mapping"]["artifact_id"],
        "invariant": inputs["exact_invariant"]["content"]["artifact_id"],
        "certificate": inputs["certificate"]["artifact_id"],
    }
    assert len(set(mutation_ids.values())) == len(mutation_ids)
    for label, artifact_id in mutation_ids.items():
        mutated_closure = dict(application_closure)
        mutated_closure[artifact_id] = mutated_closure[artifact_id] + b" "
        _must_fail(lambda closure=mutated_closure:
                   NEG.validate_applicability(
                       application_document, closure))
    missing_closure = dict(application_closure)
    missing_closure.pop(mutation_ids["certificate"])
    _must_fail(lambda: NEG.validate_applicability(
        application_document, missing_closure))
    extra_closure = dict(application_closure)
    extra_closure["unreferenced-artifact"] = b"not evidence"
    _must_fail(lambda: NEG.validate_applicability(
        application_document, extra_closure))

    # Mapping identity and the full invariant artifact reference are semantic
    # bindings, not display metadata; even a reminted applicability ID cannot
    # hide a changed value.
    forged_mapping_id = _copy(application_document)
    forged_mapping_id["body"]["translation"]["mapping_id"] += ":forged"
    _reseal_applicability(forged_mapping_id)
    _must_fail(lambda: NEG.validate_applicability(
        forged_mapping_id, application_closure))
    forged_invariant_reference = _copy(application_document)
    forged_invariant_reference["body"]["translation"][
        "exact_invariant_reference"]["file"] = "mappings/forged.json"
    _reseal_applicability(forged_invariant_reference)
    _must_fail(lambda: NEG.validate_applicability(
        forged_invariant_reference, application_closure))

    # A complete commutative tensor makes this route inapplicable.  Absence of
    # an obstruction remains unresolved rather than becoming a positive or a
    # negative solver verdict.
    commutative_tensor = {
        "labels": ["1", "x"],
        "unit": "1",
        "coefficients": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
        ],
        "zero_coefficients_implicit": True,
    }
    commutative_proposition = NEG.build_braided_nonexistence_proposition(
        _invariant(commutative_tensor))
    _must_fail(
        lambda: NEG.build_primary_theorem_obstruction(
            commutative_proposition),
        NEG.ExactNegativeUnresolved)

    # A non-exact or merely theorem-derived source tensor cannot enter this
    # narrow source-field translation route.
    _must_fail(
        lambda: NEG.build_braided_nonexistence_proposition(
            _invariant(provenance=(
                "EXACT_THEOREM_DERIVATION_FROM_SOURCE_COORDINATES"))),
        NEG.ExactNegativeUnresolved)

    # Blank is not false and a different assertion profile is not silently
    # normalized to the selected braided proposition.
    blank_profile, blank_artifacts = _native_profile(
        invariant_raw, state="BLANK")
    _must_fail(lambda: NEG.build_anyonwiki_bfc_applicability(
        blank_profile, blank_artifacts, invariant_raw, proposition,
        certificate))
    wrong_profile, wrong_artifacts = _native_profile(
        invariant_raw,
        assertion_profile=(
            "fusion-category-source-negative-boolean-over-complex@v1-candidate"))
    _must_fail(lambda: NEG.build_anyonwiki_bfc_applicability(
        wrong_profile, wrong_artifacts, invariant_raw, proposition,
        certificate))

    # Payload semantics never substitute for the bound raw source token.  The
    # generic native envelope can content-address either mismatch, but this
    # exact-negative source link requires exactly one BFC raw field whose
    # bytes are precisely F.
    raw_t_profile, raw_t_artifacts = _native_profile(
        invariant_raw, raw_token=b"T", payload_token="F")
    _must_fail(lambda: NEG.build_anyonwiki_bfc_applicability(
        raw_t_profile, raw_t_artifacts, invariant_raw, proposition,
        certificate))
    payload_t_profile, payload_t_artifacts = _native_profile(
        invariant_raw, raw_token=b"F", payload_token="T")
    _must_fail(lambda: NEG.build_anyonwiki_bfc_applicability(
        payload_t_profile, payload_t_artifacts, invariant_raw, proposition,
        certificate))
    multi_raw_profile, multi_raw_artifacts = _native_profile(
        invariant_raw, extra_raw_token=b"F")
    _must_fail(lambda: NEG.build_anyonwiki_bfc_applicability(
        multi_raw_profile, multi_raw_artifacts, invariant_raw, proposition,
        certificate))
    semantic_mutations = (
        {"epistemic_qualifier": "source-derived-assertion@v1-candidate"},
        {"convention": "anyonwiki-wrong-boolean-table@v1-candidate"},
        {"units": NATIVE.explicit_profiles(
            "DECLARED", ["anyonwiki-fake-unit@v1-candidate"])},
        {"coordinate_ordering": NATIVE.explicit_profiles(
            "DECLARED", ["anyonwiki-fake-order@v1-candidate"])},
    )
    for options in semantic_mutations:
        changed_profile, changed_artifacts = _native_profile(
            invariant_raw, **options)
        _must_fail(lambda candidate=changed_profile, closure=changed_artifacts:
                   NEG.build_anyonwiki_bfc_applicability(
                       candidate, closure, invariant_raw, proposition,
                       certificate))
    missing_raw_artifacts = dict(artifacts)
    missing_raw_artifacts.pop(
        application_document["body"]["source_item"][
            "source_token_artifact_id"])
    _must_fail(lambda: NEG.build_anyonwiki_bfc_applicability(
        profile, missing_raw_artifacts, invariant_raw, proposition,
        certificate))

    # Source false, TIMEOUT, an empty batch, or any arbitrary operational
    # envelope cannot stand in for the exact certificate contract.
    for non_certificate in (
            {"outcome": "TIMEOUT"},
            {"outcome": "EMPTY_NORMAL_RETURN_BATCH"},
            {"outcome": "NO_PRODUCT_MATCH"}):
        _must_fail(lambda value=non_certificate:
                   NEG.build_anyonwiki_bfc_applicability(
                       profile, artifacts, invariant_raw, proposition, value))

    # Recomputing a content identity does not hide a changed mathematical
    # witness from either primary or independent replay.
    forged_primary = _copy(primary)
    forged_primary["body"]["noncommutativity_witness"]["n_ab_to_c"] += 1
    forged_primary["proof_id"] = NEG._identifier(
        "exact-negative-primary-proof-sha256-",
        NEG._PRIMARY_PROOF_PROTOCOL, forged_primary["body"])
    _must_fail(lambda: NEG.validate_primary_proof(
        forged_primary, proposition))
    _must_fail(lambda: INDEPENDENT.replay(proposition, forged_primary))

    # A changed complete N tensor is a different normalized proposition and
    # cannot reuse this certificate or source-item application.
    changed_tensor = _copy(_s3_tensor())
    changed_tensor["coefficients"][0][3] = 2
    changed_invariant = _invariant(changed_tensor)
    changed_proposition = NEG.build_braided_nonexistence_proposition(
        changed_invariant)
    assert changed_proposition["proposition_id"] != proposition[
        "proposition_id"]
    _must_fail(lambda: NEG.build_anyonwiki_bfc_applicability(
        profile, artifacts, invariant_raw, changed_proposition, certificate))

    # Even an exact contradiction cannot promote itself to source correctness,
    # external error, terminal item support, or product authority.  No record
    # disposition is carried by this item-level artifact.
    assert set(assessment).isdisjoint({
        "exact_negative", "source_false", "product_authority",
        "record_disposition"})

    print(
        "external_exact_negative_test=PASS normalized complete-N proposition, "
        "exact noncommutativity theorem obstruction, distinct product-vector "
        "replay, AnyonWiki BFC-F applicability, blank/profile/tensor/operational "
        "adversaries, explicit v1-to-OPEN migration, and no-authority "
        "item-level applicability")


def _copy(value):
    return CI.loads_exact_json(CI.canonical_json(value))


if __name__ == "__main__":
    main()
