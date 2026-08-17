"""Structural and adversarial controls for selected-proposal origin support.

The expensive real scalar/A1 dependency replay belongs to the vertical test.
These controls isolate the candidate envelopes, accounting, occurrence graph,
authority boundary, and public API that forbids caller-supplied projections.
"""

import copy
import hashlib
import inspect

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_origin_support_candidate as SUPPORT
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7
import solver_verifier_proposal_adapters as PROPOSAL


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("invalid selected-proposal origin support: " + label)


def reference(artifact_id, schema):
    return CONTRACT.artifact_reference(
        artifact_id, schema,
        CI.canonical_bytes({"artifact_id": artifact_id, "schema": schema}))


def remint(schema, body):
    return SUPPORT._document(schema, SUPPORT._mint(schema, body))


def support_body():
    origins = [
        reference("proposal-origin-a", PROPOSAL.ORIGIN_SCHEMA),
        reference("proposal-origin-b", PROPOSAL.ORIGIN_SCHEMA),
    ]
    return {
        "schema": SUPPORT.ORIGIN_SUPPORT_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "exact_selected_proposal_origin_projection_no_release",
        "membership_claim": reference(
            "membership-r", RELEASE.MEMBERSHIP_SCHEMA),
        "matching_assurance": reference(
            "assurance-r", RELEASE.ASSURANCE_SCHEMA),
        "route_manifest": reference("route-r", RELEASE.ROUTE_SCHEMA),
        "source_closure_manifest": reference(
            "source-manifest-r", CLOSURE.MANIFEST_SCHEMA),
        "proposal_route_root": reference("scalar-root-r", CR1.CHAIN_SCHEMA),
        "candidate_membership_receipt": reference(
            "membership-receipt-r", SUPPORT.CR1_MEMBERSHIP_RECEIPT_SCHEMA),
        "independent_c7_replay": reference(
            "independent-replay-r", SUPPORT.INDEPENDENT_C7_REPLAY_SCHEMA),
        "presentation_evidence": reference(
            "presentation-evidence-r", SUPPORT.PRESENTATION_EVIDENCE_SCHEMA),
        "category_level": "R",
        "categorical_profile": RELEASE._CATEGORICAL_PROFILES["R"],
        "mathematical_ruleset": RELEASE._MATHEMATICAL_RULESETS["R"],
        "route": RELEASE.SCALAR_ROUTE,
        "proposal_bundle": reference(
            "proposal-bundle-r", CONTRACT.BUNDLE_SCHEMA),
        "selected_proposal": reference(
            "selected-proposal-r", PROPOSAL.BRAIDED_PRESENTATION_PROFILE),
        "selected_proposal_origins": origins,
        "selected_origin_count": len(origins),
        "selected_origin_accounting_sha256": hashlib.sha256(
            CI.canonical_bytes(origins)).hexdigest(),
        "exact_selected_proposal_owner_projection_derived": True,
        "complete_selected_origin_set_bound": True,
        "operational_provenance_only": True,
        "scientific_construction_claim_established": False,
        "independent_projection_replay_established": False,
        "released_origin_support_established": False,
        **{field: False for field in SUPPORT._NO_AUTHORITY_FIELDS},
    }


def partition_body(support):
    support_reference = SUPPORT.membership_origin_support_reference(support)
    support_payload = support["canonical_identity"]["payload"]
    rows = [{
        "schema": SUPPORT.ORIGIN_SUPPORT_ROW_SCHEMA,
        "subject_key": "subject-r",
        "membership": copy.deepcopy(support_payload["membership_claim"]),
        "assurance": copy.deepcopy(support_payload["matching_assurance"]),
        "origin_support": support_reference,
    }]
    return {
        "schema": SUPPORT.PARTITION_ORIGIN_SUPPORT_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "exact_partition_origin_support_coverage_no_release",
        "partition_qualification": reference(
            "partition-qualification", QUAL.PARTITION_QUALIFICATION_SCHEMA),
        "partition_claim": reference(
            "partition-claim", RELEASE.PARTITION_SCHEMA),
        "selected_scope": reference("selected-scope", RELEASE.SCOPE_SCHEMA),
        "runtime_contract_root": reference(
            "qualification-runtime", QUAL.QUALIFICATION_RUNTIME_SCHEMA),
        "origin_support_rows": rows,
        "membership_count": 1,
        "assurance_count": 1,
        "support_count": 1,
        "support_accounting_sha256": hashlib.sha256(
            CI.canonical_bytes(rows)).hexdigest(),
        "every_qualified_membership_assurance_origin_supported_candidate": True,
        "exact_qualification_support_set_bound": True,
        "selected_proposal_projection_complete_candidate": True,
        "operational_provenance_only": True,
        "scientific_construction_edges_inferred": False,
        "independent_projection_replay_established": False,
        "released_partition_origin_support_established": False,
        **{field: False for field in SUPPORT._NO_AUTHORITY_FIELDS},
    }


def mutated_body(body, change):
    value = copy.deepcopy(body)
    change(value)
    return value


def exercise_route_field_ownership():
    """The operational route must not acquire membership-owned fields."""
    membership_reference = {"artifact_id": "membership-r"}
    assurance_reference = {"artifact_id": "assurance-r"}
    route_reference = {"artifact_id": "route-r"}
    source_sp2_identity = {
        "id": "source-sp2",
        "payload": {"exact_test_identity": True},
    }
    membership = {
        "canonical_identity": {"payload": {
            "category_level": "R",
            "categorical_profile": RELEASE._CATEGORICAL_PROFILES["R"],
            "mathematical_ruleset": RELEASE._MATHEMATICAL_RULESETS["R"],
            "mathematical_category_identity": {"payload": {
                "complete_scalar_sp2_payload": {"test_payload": True},
            }},
        }},
    }
    assurance = {
        "canonical_identity": {"payload": {
            "route_manifest": route_reference,
        }},
    }
    route_manifest = {
        "canonical_identity": {"payload": {
            "category_level": "R",
            "route": RELEASE.SCALAR_ROUTE,
        }},
    }

    def resolved_document(_resolved, _reference, _loader, label):
        return {
            "origin-supported membership": membership,
            "matching origin-support assurance": assurance,
            "origin-support route manifest": route_manifest,
        }[label]

    qualification_called = []

    def resolved_assurance(value, _resolved):
        assert value is assurance
        qualification_called.append(True)
        return membership

    patches = (
        (RELEASE, "validate_membership", lambda _value: None),
        (RELEASE, "validate_assurance", lambda _value: None),
        (RELEASE, "membership_reference",
         lambda _value: membership_reference),
        (RELEASE, "assurance_reference",
         lambda _value: assurance_reference),
        (RELEASE, "_sp2_from_payload",
         lambda _payload, _level: source_sp2_identity),
        (QUAL, "_resolved_assurance", resolved_assurance),
        (SUPPORT, "_resolved_document", resolved_document),
        (SUPPORT, "_source_route_projection",
         lambda _route, _resolved, _cache: {
             "source_sp2_identity": source_sp2_identity,
         }),
    )
    originals = [(owner, name, getattr(owner, name))
                 for owner, name, _replacement in patches]
    try:
        for owner, name, replacement in patches:
            setattr(owner, name, replacement)
        result = SUPPORT._release_inputs(
            membership, assurance, object(), {})
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    assert qualification_called == [True]
    assert result[3] is membership["canonical_identity"]["payload"]
    assert result[4] is route_manifest["canonical_identity"]["payload"]
    assert "categorical_profile" not in result[4]
    assert "mathematical_ruleset" not in result[4]


def main():
    SUPPORT._compile_independent_c7_source_registry.cache_clear()
    historical_registry = SUPPORT._compile_independent_c7_source_registry(
        INDEPENDENT_C7.COMBINED_PROFILE_REGISTRY_ID)
    current_registry = SUPPORT._compile_independent_c7_source_registry(
        INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID)
    assert historical_registry.reference["artifact_id"] == (
        INDEPENDENT_C7.COMBINED_PROFILE_REGISTRY_ID)
    assert current_registry.reference["artifact_id"] == (
        INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID)
    assert SUPPORT._compile_independent_c7_source_registry(
        INDEPENDENT_C7.CURRENT_COMBINED_PROFILE_REGISTRY_ID) is (
            current_registry)
    rejects(
        lambda: SUPPORT._compile_independent_c7_source_registry(
            "closed-artifact-profile-registry-sha256-" + "0" * 64),
        "an unsupported independent-C7 source registry mode")

    exercise_route_field_ownership()
    assert "_cache" not in inspect.signature(
        SUPPORT.build_membership_origin_support_candidate).parameters
    assert "_cache" not in inspect.signature(
        SUPPORT.validate_membership_origin_support_with_dependencies).parameters
    rejects(
        lambda: SUPPORT.build_membership_origin_support_candidate(
            {}, {}, resolved=object(), _cache={}),
        "caller-supplied projection cache")

    body = support_body()
    support = remint(SUPPORT.ORIGIN_SUPPORT_SCHEMA, body)
    assert SUPPORT.validate_membership_origin_support(support) == support
    assert SUPPORT.loads_membership_origin_support(
        CI.canonical_bytes(support)) == support
    support_occurrences = SUPPORT.artifact_occurrences(support)
    assert len(support_occurrences) == 12
    assert sum(
        row.role == "selected_proposal_origin"
        for row in support_occurrences) == 2
    assert all(body[field] is False for field in (
        "scientific_construction_claim_established",
        "independent_projection_replay_established",
        "released_origin_support_established",
        *SUPPORT._NO_AUTHORITY_FIELDS))

    stale = copy.deepcopy(support)
    stale["canonical_identity"]["payload"]["selected_origin_count"] = 1
    rejects(
        lambda: SUPPORT.validate_membership_origin_support(stale),
        "stale identity after origin-count mutation")

    duplicate = mutated_body(body, lambda value: value.__setitem__(
        "selected_proposal_origins",
        [value["selected_proposal_origins"][0]] * 2))
    duplicate["selected_origin_accounting_sha256"] = hashlib.sha256(
        CI.canonical_bytes(duplicate["selected_proposal_origins"])).hexdigest()
    rejects(
        lambda: SUPPORT.validate_membership_origin_support(
            remint(SUPPORT.ORIGIN_SUPPORT_SCHEMA, duplicate)),
        "duplicate selected origin")

    reversed_origins = mutated_body(body, lambda value: value.__setitem__(
        "selected_proposal_origins",
        list(reversed(value["selected_proposal_origins"]))))
    reversed_origins["selected_origin_accounting_sha256"] = hashlib.sha256(
        CI.canonical_bytes(
            reversed_origins["selected_proposal_origins"])).hexdigest()
    rejects(
        lambda: SUPPORT.validate_membership_origin_support(
            remint(SUPPORT.ORIGIN_SUPPORT_SCHEMA, reversed_origins)),
        "noncanonical selected-origin order")

    wrong_selected_schema = mutated_body(
        body, lambda value: value.__setitem__(
            "selected_proposal", reference(
                "selected-proposal-f",
                PROPOSAL.FUSION_PRESENTATION_PROFILE)))
    rejects(
        lambda: SUPPORT.validate_membership_origin_support(
            remint(SUPPORT.ORIGIN_SUPPORT_SCHEMA, wrong_selected_schema)),
        "R route with an F-only proposal schema")

    construction_claim = mutated_body(
        body, lambda value: value.__setitem__(
            "scientific_construction_claim_established", True))
    rejects(
        lambda: SUPPORT.validate_membership_origin_support(
            remint(SUPPORT.ORIGIN_SUPPORT_SCHEMA, construction_claim)),
        "operational provenance promoted to construction evidence")

    independent_claim = mutated_body(
        body, lambda value: value.__setitem__(
            "independent_projection_replay_established", True))
    rejects(
        lambda: SUPPORT.validate_membership_origin_support(
            remint(SUPPORT.ORIGIN_SUPPORT_SCHEMA, independent_claim)),
        "unearned independent replay")

    aggregate_body = partition_body(support)
    aggregate = remint(SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA, aggregate_body)
    assert SUPPORT.validate_partition_origin_support(aggregate) == aggregate
    assert SUPPORT.loads_partition_origin_support(
        CI.canonical_bytes(aggregate)) == aggregate
    aggregate_occurrences = SUPPORT.artifact_occurrences(aggregate)
    assert len(aggregate_occurrences) == 7

    empty = mutated_body(aggregate_body, lambda value: value.__setitem__(
        "origin_support_rows", []))
    empty["membership_count"] = 0
    empty["assurance_count"] = 0
    empty["support_count"] = 0
    empty["support_accounting_sha256"] = hashlib.sha256(
        CI.canonical_bytes([])).hexdigest()
    rejects(
        lambda: SUPPORT.validate_partition_origin_support(
            remint(SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA, empty)),
        "empty qualification coverage")

    repeated = mutated_body(
        aggregate_body, lambda value: value.__setitem__(
            "origin_support_rows", value["origin_support_rows"] * 2))
    repeated["support_count"] = 2
    repeated["support_accounting_sha256"] = hashlib.sha256(
        CI.canonical_bytes(repeated["origin_support_rows"])).hexdigest()
    rejects(
        lambda: SUPPORT.validate_partition_origin_support(
            remint(SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA, repeated)),
        "repeated membership-assurance support")

    print(
        "solver_verifier_category_v2_release_origin_support_candidate_test: "
        "typed operational provenance, complete explicit origin accounting, "
        "closed public cache boundary, exact dependency occurrences, "
        "coverage cardinality, and no scientific/released authority passed")


if __name__ == "__main__":
    main()
