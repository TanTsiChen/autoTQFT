"""Adversarial controls for proposal-only Atlas scientific records."""

import copy
import json
import os

import jsonschema

import atlas_claim_bundle as BUNDLE
import atlas_claim_record as RECORDS
import canonical_identity as CI


def rejects(action, label):
    try:
        action()
    except (
            ValueError, jsonschema.ValidationError,
            RECORDS.ProposalRecordConflict):
        return
    raise AssertionError("invalid Atlas scientific record accepted: " + label)


def _identity(domain, namespace, **payload):
    return CI.mint_identity(domain, namespace, payload)


def main():
    subjects = {}
    claims = {}
    attempts = {}
    assessments = {}
    dependencies = {}
    artifacts = {}
    parent_relations = set()

    def subject(kind, name):
        identity = _identity(
            "autotqft.test.atlas-subject@v1", "TS",
            subject_kind=kind, name=name)
        subjects[identity["id"]] = identity
        return identity

    def subject_validator(identity, *, subject_kind):
        if identity["payload"]["subject_kind"] != subject_kind:
            raise ValueError("synthetic subject kind mismatch")
        return {
            "schema": RECORDS.SUBJECT_VERDICT_SCHEMA,
            "subject_kind": subject_kind,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    subject_kinds = (
        "balanced_child", "based_ring", "braided_parent",
        "fusion_parent", "pivotal_child", "ribbon_child",
        "spherical_child",
    )

    method = _identity(
        "autotqft.test.atlas-method@v1", "TM",
        method="independent-exact-test-replay")
    primary_artifact = _identity(
        "autotqft.test.atlas-primary-artifact@v1", "TP",
        artifact="complete-exact-coordinate-table")
    dependencies[method["id"]] = method
    dependencies[primary_artifact["id"]] = primary_artifact

    def dependency_validator(identity, *, role):
        expected_domain = {
            "method": method["domain"],
            "primary_artifact": primary_artifact["domain"],
        }[role]
        if identity["domain"] != expected_domain:
            raise ValueError("synthetic dependency has the wrong role")
        return {
            "schema": RECORDS.DEPENDENCY_VERDICT_SCHEMA,
            "role": role,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    def parent_validator(
            child_identity, *, child_kind, parent_identity, parent_kind,
            binding):
        relation = (
            child_identity["id"], child_kind,
            parent_identity["id"], parent_kind, binding)
        if relation not in parent_relations:
            raise ValueError("synthetic exact-parent relation is absent")
        return {
            "schema": RECORDS.PARENT_VERDICT_SCHEMA,
            "binding": binding,
            "child_kind": child_kind,
            "child_identity": child_identity,
            "parent_kind": parent_kind,
            "parent_identity": parent_identity,
            "outcome": "VALID",
        }

    def proposition_validator(section, proposition_id):
        def validate(assertion):
            return {
                "schema": RECORDS.PROPOSITION_VERDICT_SCHEMA,
                "section": section,
                "proposition_id": proposition_id,
                "outcome": "VALID",
                "validated_assertion": assertion,
            }
        return validate

    proposition_ids = (
        ("categorical_profiles", "balanced_braided_fusion_category"),
        ("categorical_profiles", "braided_fusion_category"),
        ("categorical_profiles", "compatible_unitary_ribbon_category"),
        ("categorical_profiles", "fusion_category"),
        ("categorical_profiles", "modular_category"),
        ("categorical_profiles", "pivotal_fusion_category"),
        ("categorical_profiles", "ribbon_fusion_category"),
        ("categorical_profiles", "spherical_fusion_category"),
        ("categorical_profiles", "unitary_modular_tensor_category"),
        ("core_data", "rank"),
        ("core_predicates", "commutative_grothendieck_ring"),
        ("core_predicates", "integral"),
    )
    proposition_validators = {
        key: proposition_validator(*key) for key in proposition_ids
    }

    def assessment_validator(section, proposition_id, outcome):
        def validate(assertion):
            return {
                "schema": RECORDS.ASSESSMENT_VERDICT_SCHEMA,
                "section": section,
                "proposition_id": proposition_id,
                "assessment_outcome": outcome,
                "outcome": "VALID",
                "validated_assertion": assertion,
            }
        return validate

    assessment_keys = (
        ("core_predicates", "commutative_grothendieck_ring", "UNRESOLVED"),
        ("core_predicates", "integral", "NOT_APPLICABLE"),
    )
    assessment_validators = {
        key: assessment_validator(*key) for key in assessment_keys
    }

    def parse_exact(raw, *, artifact_profile):
        if artifact_profile != "exact-test-verdict@v1":
            raise ValueError("synthetic evidence profile mismatch")
        return CI.loads_exact_json(raw.decode("utf-8"))

    def replay_exact(parsed):
        return parsed

    context = RECORDS.ValidationContext(
        subject_resolver=subjects,
        subject_validators={kind: subject_validator for kind in subject_kinds},
        dependency_resolver=dependencies,
        dependency_validators={
            method["domain"]: dependency_validator,
            primary_artifact["domain"]: dependency_validator,
        },
        artifact_loaders={
            "claim-bundle-relative-artifact@v1":
                lambda path: artifacts[path],
        },
        artifact_parsers={"exact-json-parser@v1": parse_exact},
        evidence_replayers={"exact-assertion-replay@v1": replay_exact},
        proposition_validators=proposition_validators,
        assessment_validators=assessment_validators,
        parent_validator=parent_validator,
        claim_resolver=claims,
        attempt_resolver=attempts,
        assessment_resolver=assessments,
    )

    evidence_index = 0

    def evidence(
            assertion, outcome, *,
            locator="claim-bundle-relative-artifact@v1",
            replayer="exact-assertion-replay@v1"):
        nonlocal evidence_index
        evidence_index += 1
        path = "atlas-record-test/evidence-%03d.json" % evidence_index
        verdict = {
            "schema": RECORDS.EVIDENCE_REPLAY_VERDICT_SCHEMA,
            "locator_profile": locator,
            "artifact_profile": "exact-test-verdict@v1",
            "parser_profile": "exact-json-parser@v1",
            "replay_validator_profile": replayer,
            "asserted_outcome": outcome,
            "replay_target": RECORDS.evidence_replay_target(assertion),
        }
        raw = CI.canonical_bytes(verdict)
        artifacts[path] = raw
        return RECORDS.canonical_evidence_reference(
            path, raw,
            locator_profile=locator,
            artifact_profile="exact-test-verdict@v1",
            parser_profile="exact-json-parser@v1",
            replay_validator_profile=replayer,
            asserted_outcome=outcome)

    def claim(
            exact_subject, subject_kind, profile_id, required, *,
            exact_value=True, section="categorical_profiles",
            augments=(), supersedes=(), conventions=()):
        key = RECORDS.mint_claim_key(
            exact_subject, subject_kind, section, profile_id,
            equivalence_profile="synthetic-exact-equivalence@v1",
            conventions=conventions, context=context)
        assertion = RECORDS.prepare_claim_assertion(
            key, exact_value, method_identity=method,
            required_profile_claims=required,
            primary_artifacts=[primary_artifact], context=context)
        document = RECORDS.mint_claim_record(
            assertion, [evidence(assertion, "PROVED_EXACT_VALUE")],
            augments=augments, supersedes=supersedes, context=context)
        identity = document["canonical_identity"]
        claims[identity["id"]] = identity
        return key, assertion, document

    # Exact profile ancestry and same-child conjunction.
    fusion_subject = subject("fusion_parent", "fusion-A")
    braided_subject = subject("braided_parent", "braided-A")
    pivotal_a = subject("pivotal_child", "pivotal-A")
    pivotal_b = subject("pivotal_child", "pivotal-B")
    spherical_a = subject("spherical_child", "spherical-A")
    spherical_b = subject("spherical_child", "spherical-B")
    balanced_a = subject("balanced_child", "balanced-A")
    balanced_b = subject("balanced_child", "balanced-B")
    ribbon_a = subject("ribbon_child", "ribbon-A")
    ribbon_b = subject("ribbon_child", "ribbon-B")
    parent_relations.update({
        (braided_subject["id"], "braided_parent", fusion_subject["id"],
         "fusion_parent", "exact_parent"),
        (pivotal_a["id"], "pivotal_child", fusion_subject["id"],
         "fusion_parent", "exact_parent"),
        (pivotal_b["id"], "pivotal_child", fusion_subject["id"],
         "fusion_parent", "exact_parent"),
        (spherical_a["id"], "spherical_child", pivotal_a["id"],
         "pivotal_child", "exact_parent"),
        (spherical_b["id"], "spherical_child", pivotal_b["id"],
         "pivotal_child", "exact_parent"),
        (balanced_a["id"], "balanced_child", braided_subject["id"],
         "braided_parent", "exact_parent"),
        (balanced_b["id"], "balanced_child", braided_subject["id"],
         "braided_parent", "exact_parent"),
        (ribbon_a["id"], "ribbon_child", balanced_a["id"],
         "balanced_child", "exact_parent"),
        (ribbon_a["id"], "ribbon_child", spherical_a["id"],
         "spherical_child", "exact_parent"),
        (ribbon_b["id"], "ribbon_child", balanced_b["id"],
         "balanced_child", "exact_parent"),
        (ribbon_b["id"], "ribbon_child", spherical_b["id"],
         "spherical_child", "exact_parent"),
    })

    _fusion_key, _fusion_assertion, fusion = claim(
        fusion_subject, "fusion_parent", "fusion_category", {})
    _braided_key, _braided_assertion, braided = claim(
        braided_subject, "braided_parent", "braided_fusion_category",
        {"fusion_category": fusion})
    _pivotal_a_key, _pivotal_a_assertion, pivotal_claim_a = claim(
        pivotal_a, "pivotal_child", "pivotal_fusion_category",
        {"fusion_category": fusion})
    _pivotal_b_key, _pivotal_b_assertion, pivotal_claim_b = claim(
        pivotal_b, "pivotal_child", "pivotal_fusion_category",
        {"fusion_category": fusion})
    _spherical_a_key, _spherical_a_assertion, spherical_claim_a = claim(
        spherical_a, "spherical_child", "spherical_fusion_category",
        {"pivotal_fusion_category": pivotal_claim_a})
    _spherical_b_key, _spherical_b_assertion, spherical_claim_b = claim(
        spherical_b, "spherical_child", "spherical_fusion_category",
        {"pivotal_fusion_category": pivotal_claim_b})
    _balanced_a_key, _balanced_a_assertion, balanced_claim_a = claim(
        balanced_a, "balanced_child", "balanced_braided_fusion_category",
        {"braided_fusion_category": braided})
    _balanced_b_key, _balanced_b_assertion, balanced_claim_b = claim(
        balanced_b, "balanced_child", "balanced_braided_fusion_category",
        {"braided_fusion_category": braided})
    _ribbon_a_key, _ribbon_a_assertion, ribbon_claim_a = claim(
        ribbon_a, "ribbon_child", "ribbon_fusion_category",
        {
            "balanced_braided_fusion_category": balanced_claim_a,
            "spherical_fusion_category": spherical_claim_a,
        })
    _ribbon_b_key, _ribbon_b_assertion, ribbon_claim_b = claim(
        ribbon_b, "ribbon_child", "ribbon_fusion_category",
        {
            "balanced_braided_fusion_category": balanced_claim_b,
            "spherical_fusion_category": spherical_claim_b,
        })
    _modular_a_key, _modular_a_assertion, modular_a = claim(
        ribbon_a, "ribbon_child", "modular_category",
        {"ribbon_fusion_category": ribbon_claim_a})
    _modular_b_key, _modular_b_assertion, modular_b = claim(
        ribbon_b, "ribbon_child", "modular_category",
        {"ribbon_fusion_category": ribbon_claim_b})
    _unitary_a_key, _unitary_a_assertion, unitary_a = claim(
        ribbon_a, "ribbon_child", "compatible_unitary_ribbon_category",
        {"ribbon_fusion_category": ribbon_claim_a})
    _unitary_b_key, _unitary_b_assertion, unitary_b = claim(
        ribbon_b, "ribbon_child", "compatible_unitary_ribbon_category",
        {"ribbon_fusion_category": ribbon_claim_b})
    _umtc_key, _umtc_assertion, umtc = claim(
        ribbon_a, "ribbon_child", "unitary_modular_tensor_category", {
            "compatible_unitary_ribbon_category": unitary_a,
            "modular_category": modular_a,
        })
    assert umtc["canonical_identity"]["domain"] == (
        RECORDS.registered_domains()["scientific_claim_record"])
    replay_target = RECORDS.evidence_replay_target(_umtc_assertion)
    assert replay_target["claim_key"] == _umtc_assertion["claim_key"]
    assert replay_target["value"] == _umtc_assertion["value"]
    assert all(
        set(row["proved_claim"]) == {"claim_id", "claim_key", "value"}
        for row in replay_target["required_profile_claims"])
    rejects(
        lambda: claim(
            ribbon_a, "ribbon_child", "unitary_modular_tensor_category", {
                "compatible_unitary_ribbon_category": unitary_b,
                "modular_category": modular_a,
            }),
        "UMTC joined profile claims from different ribbon children")
    assert modular_b != modular_a

    # CK excludes evidence, provenance paths, method choice, and runtime state.
    based_ring = subject("based_ring", "ring-A")
    predicate_key = RECORDS.mint_claim_key(
        based_ring, "based_ring", "core_predicates",
        "commutative_grothendieck_ring",
        equivalence_profile="based-ring-isomorphism@v1", context=context)
    repeated_key = RECORDS.mint_claim_key(
        based_ring, "based_ring", "core_predicates",
        "commutative_grothendieck_ring",
        equivalence_profile="based-ring-isomorphism@v1", context=context)
    assert CI.compare_identity_for_write(predicate_key, repeated_key)
    assert set(predicate_key["payload"]) == {
        "schema", "claim_contract_registry", "subject", "subject_kind",
        "proposition", "semantic_context",
    }
    changed_convention = RECORDS.mint_claim_key(
        based_ring, "based_ring", "core_predicates",
        "commutative_grothendieck_ring",
        equivalence_profile="based-ring-isomorphism@v1",
        conventions=[{"name": "basis-order", "value": "canonical"}],
        context=context)
    assert predicate_key["id"] != changed_convention["id"]

    def predicate_claim(value, *, augments=(), supersedes=()):
        assertion = RECORDS.prepare_claim_assertion(
            predicate_key, value, method_identity=method,
            required_profile_claims={},
            primary_artifacts=[primary_artifact], context=context)
        record = RECORDS.mint_claim_record(
            assertion, [evidence(assertion, "PROVED_EXACT_VALUE")],
            augments=augments, supersedes=supersedes, context=context)
        claims[record["claim_id"]] = record["canonical_identity"]
        return assertion, record

    true_assertion, true_one = predicate_claim(True)
    _same_assertion, true_two = predicate_claim(True, augments=[true_one])
    compatible = RECORDS.validate_claim_set([true_one, true_two], context)
    assert compatible["equal_value_multi_record_group_count"] == 1
    assert compatible["equal_value_multi_record_count"] == 2
    assert compatible["admission_or_current_validity_established"] is False
    assert compatible["claim_key_count"] == 1
    assert compatible["product_authority"] is False

    changed_assertion = RECORDS.prepare_claim_assertion(
        changed_convention, True, method_identity=method,
        required_profile_claims={}, primary_artifacts=[primary_artifact],
        context=context)
    changed_record = RECORDS.mint_claim_record(
        changed_assertion,
        [evidence(changed_assertion, "PROVED_EXACT_VALUE")],
        context=context)
    mixed_keys = RECORDS.validate_claim_set(
        [true_one, changed_record], context)
    assert mixed_keys["claim_key_count"] == 2
    assert mixed_keys["equal_value_multi_record_group_count"] == 0
    assert mixed_keys["equal_value_multi_record_count"] == 0

    _false_assertion, false_claim = predicate_claim(
        False, supersedes=[true_one])
    rejects(
        lambda: RECORDS.validate_claim_set(
            [true_one, false_claim], context),
        "nominal supersession hid incompatible exact values")
    rejects(
        lambda: RECORDS.mint_claim_record(
            true_assertion,
            [evidence(true_assertion, "PROVED_EXACT_VALUE")],
            augments=[true_one], supersedes=[true_one], context=context),
        "one prior claim was both augmented and superseded")

    duplicate_evidence = evidence(true_assertion, "PROVED_EXACT_VALUE")
    rejects(
        lambda: RECORDS.mint_claim_record(
            true_assertion, [duplicate_evidence, duplicate_evidence],
            context=context),
        "duplicate evidence")
    independent_evidence = evidence(true_assertion, "PROVED_EXACT_VALUE")
    rejects(
        lambda: RECORDS.mint_claim_record(
            true_assertion, [duplicate_evidence, independent_evidence],
            context=context),
        "multiple proof paths were ambiguously combined in one claim")
    wrong_label = evidence(true_assertion, "DISPROVED")
    rejects(
        lambda: RECORDS.mint_claim_record(
            true_assertion, [wrong_label], context=context),
        "evidence label contradicted exact claim-record semantics")
    unknown_replayer = evidence(
        true_assertion, "PROVED_EXACT_VALUE",
        replayer="unregistered-replayer@v1")
    rejects(
        lambda: RECORDS.mint_claim_record(
            true_assertion, [unknown_replayer], context=context),
        "unregistered evidence replayer")
    unknown_locator = evidence(
        true_assertion, "PROVED_EXACT_VALUE",
        locator="unregistered-locator@v1")
    rejects(
        lambda: RECORDS.mint_claim_record(
            true_assertion, [unknown_locator], context=context),
        "unregistered evidence locator")
    rejects(
        lambda: RECORDS.canonical_evidence_reference(
            "../outside.json", b"{}",
            locator_profile="claim-bundle-relative-artifact@v1",
            artifact_profile="exact-test-verdict@v1",
            parser_profile="exact-json-parser@v1",
            replay_validator_profile="exact-assertion-replay@v1",
            asserted_outcome="PROVED_EXACT_VALUE"),
        "non-portable evidence path")
    rejects(
        lambda: RECORDS.canonical_evidence_reference(
            "C:/machine-local/evidence.json", b"{}",
            locator_profile="claim-bundle-relative-artifact@v1",
            artifact_profile="exact-json-assurance@v1",
            parser_profile="exact-json@v1",
            replay_validator_profile="exact-assertion-replay@v1",
            asserted_outcome="PROVED_EXACT_VALUE"),
        "Windows absolute evidence path")

    first_evidence = true_one["canonical_identity"]["payload"]["evidence"][0]
    saved_bytes = artifacts[first_evidence["path"]]
    artifacts[first_evidence["path"]] = b"{}"
    rejects(
        lambda: RECORDS.validate_claim_record(true_one, context),
        "changed evidence bytes")
    artifacts[first_evidence["path"]] = saved_bytes
    mutated_claim = copy.deepcopy(true_one)
    mutated_claim["canonical_identity"]["payload"]["assertion"][
        "value"]["exact_value"] = False
    rejects(
        lambda: RECORDS.validate_claim_record(mutated_claim, context),
        "claim payload changed without reminting identity")

    rank_key = RECORDS.mint_claim_key(
        based_ring, "based_ring", "core_data", "rank",
        equivalence_profile="based-ring-isomorphism@v1", context=context)
    rejects(
        lambda: RECORDS.prepare_claim_assertion(
            rank_key, 1.5, method_identity=method,
            required_profile_claims={},
            primary_artifacts=[primary_artifact], context=context),
        "floating-point scientific value")

    # Operational failures and epistemic states are not Boolean claims.
    attempt_assertion = RECORDS.prepare_attempt_assertion(
        predicate_key, "TIMEOUT", method_identity=method,
        primary_artifacts=[],
        operational_controls={"wall_time_seconds": 1},
        details={"stage": "exact-quotient"}, context=context)
    attempt = RECORDS.mint_attempt_record(
        attempt_assertion, [evidence(attempt_assertion, "TIMEOUT")],
        context=context)
    attempts[attempt["attempt_id"]] = attempt["canonical_identity"]
    assert "value" not in attempt_assertion
    rejects(
        lambda: RECORDS.prepare_attempt_assertion(
            predicate_key, "FALSE", method_identity=method,
            primary_artifacts=[], operational_controls={}, details={},
            context=context),
        "attempt outcome used as a scientific negative")

    unresolved_assertion = RECORDS.prepare_assessment_assertion(
        predicate_key, "UNRESOLVED", method_identity=method,
        attempts=[attempt], details={"reason": "resource stop"},
        context=context)
    unresolved = RECORDS.mint_assessment_record(
        unresolved_assertion,
        [evidence(unresolved_assertion, "UNRESOLVED")], context=context)
    assessments[unresolved["assessment_id"]] = unresolved[
        "canonical_identity"]
    assert "value" not in unresolved_assertion
    assert unresolved["canonical_identity"]["domain"] != (
        true_one["canonical_identity"]["domain"])

    rejects(
        lambda: RECORDS.mint_claim_key(
            based_ring, "based_ring", "core_predicates", "integral",
            equivalence_profile="based-ring-isomorphism@v1", context=context),
        "inapplicable proposition minted as an ordinary claim key")
    inapplicable_key = RECORDS.mint_claim_key(
        based_ring, "based_ring", "core_predicates", "integral",
        equivalence_profile="based-ring-isomorphism@v1",
        allow_not_applicable=True, context=context)
    inapplicable_assertion = RECORDS.prepare_assessment_assertion(
        inapplicable_key, "NOT_APPLICABLE", method_identity=method,
        attempts=[], details={"atlas_subject_kind": "based_ring"},
        context=context)
    inapplicable = RECORDS.mint_assessment_record(
        inapplicable_assertion,
        [evidence(inapplicable_assertion, "NOT_APPLICABLE")],
        context=context)
    assert inapplicable["canonical_identity"]["payload"]["assertion"][
        "outcome"] == "NOT_APPLICABLE"
    rejects(
        lambda: RECORDS.prepare_claim_assertion(
            inapplicable_key, False, method_identity=method,
            required_profile_claims={},
            primary_artifacts=[primary_artifact], context=context),
        "NOT_APPLICABLE collapsed into false")

    schema_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "schemas",
        "atlas_claim_records_v1_proposal.schema.json")
    with open(schema_path, encoding="utf-8") as handle:
        record_schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(record_schema)
    shape_validator = jsonschema.Draft202012Validator(record_schema)
    for document in (
            predicate_key, true_one, attempt, unresolved, inapplicable):
        shape_validator.validate(document)
    malformed = copy.deepcopy(true_one)
    del malformed["canonical_identity"]["payload"]["evidence"]
    rejects(
        lambda: shape_validator.validate(malformed),
        "structurally incomplete claim document")

    # Mechanism integration: real typed CL/AS/AT documents survive physical
    # DAG packing and then pass their typed proposal validators again.  This
    # does not turn the callbacks into released scientific authority.
    packed = BUNDLE.pack_documents([true_one, unresolved])
    assert BUNDLE.validate_physical_bundle(packed) is packed
    logical = BUNDLE.unpack_logical_items(packed)
    assert {row["schema"] for row in logical} == {
        RECORDS.CLAIM_SCHEMA,
        RECORDS.ATTEMPT_SCHEMA,
        RECORDS.ASSESSMENT_SCHEMA,
    }
    validators = {
        RECORDS.CLAIM_SCHEMA: RECORDS.validate_claim_record,
        RECORDS.ATTEMPT_SCHEMA: RECORDS.validate_attempt_record,
        RECORDS.ASSESSMENT_SCHEMA: RECORDS.validate_assessment_record,
    }
    for document in logical:
        validators[document["schema"]](document, context)

    print(
        "atlas_claim_record_test: exact CK/CL/AS/AT/ER identities, profile "
        "ancestry, same-child UMTC, evidence replay, proposal-conflict retention, "
        "open-world outcomes, and typed-record/DAG-codec integration pass")


if __name__ == "__main__":
    main()
