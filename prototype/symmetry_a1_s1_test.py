"""Exact release, mutation, firewall, and origin controls for A1 WZW S1."""

import copy
import hashlib
import json
import os
import sys
import tempfile

import jsonschema

import atlas_edge_profile_registry as EDGE_PROFILES
import atlas_edge_record as EDGES
import canonical_identity as CI
import category_l0_canon as L0_CANON
import identity_domain_registry_successor as IDENTITY
import kb_identity_v2 as K2
import spine_origin as ORIGIN
import symmetry_a1_s1 as A1
import symmetry_a1_s1_campaign as CAMPAIGN


HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST_PATH = os.path.join(
    HERE, "campaigns", "symmetry_a1_s1_release_v1.json")
SCHEMA_PATH = os.path.join(
    HERE, "schemas", "symmetry_a1_s1_artifact_v1.schema.json")


def rejects(function, label, contains=None):
    try:
        function()
    except (
            ValueError,
            CI.IdentityCollisionError,
            jsonschema.ValidationError) as exc:
        if contains is not None:
            assert contains in str(exc), (label, exc)
        return
    raise AssertionError("invalid A1 S1 input accepted: " + label)


def _candidate(artifact):
    return artifact[
        "construction_replay_identity"]["payload"]["candidate"]


def _assert_no_float(value):
    if isinstance(value, float):
        raise AssertionError("A1 S1 artifact contains floating-point data")
    if isinstance(value, list):
        for item in value:
            _assert_no_float(item)
    elif isinstance(value, dict):
        for item in value.values():
            _assert_no_float(item)


def _identity_binding(path, identity, storage):
    raw = CI.canonical_bytes(identity)
    storage[path] = raw
    return {
        "artifact": path,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "canonical_identity": identity,
    }


def main():
    schema = json.load(open(SCHEMA_PATH, encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    manifest = A1.load_manifest(MANIFEST_PATH)
    campaign_manifest, campaign_manifest_raw = CAMPAIGN._exact_json_file(
        MANIFEST_PATH,
        "test A1 S1 family manifest",
        require_canonical=False)
    assert campaign_manifest == manifest
    with open(MANIFEST_PATH, "rb") as manifest_handle:
        assert campaign_manifest_raw == manifest_handle.read()
    artifacts = A1.build_manifest_artifacts(manifest)
    assert len(artifacts) == 4
    assert [
        _candidate(artifact)["coordinates"]["level"]
        for artifact in artifacts
    ] == [1, 2, 3, 4]

    expected_counts = [
        (4, 1, 1),
        (10, 14, 5),
        (20, 71, 13),
        (35, 238, 26),
    ]
    canonical_artifacts = []
    for artifact, (n_count, f_count, r_count) in zip(
            artifacts, expected_counts):
        jsonschema.validate(artifact, schema)
        _assert_no_float(artifact)
        canonical_artifacts.append(CI.canonical_bytes(artifact))
        candidate = _candidate(artifact)
        level = candidate["coordinates"]["level"]
        spec = candidate["spec"]
        assert spec["labels"] == [
            str(label) for label in range(level + 1)]
        assert len(spec["N"]) == n_count
        assert len(spec["F"]) == f_count
        assert len(spec["R"]) == r_count
        assert candidate["coverage"] == {
            "fusion_nonzero_row_count": n_count,
            "required_all_nonunit_F_key_count": f_count,
            "emitted_all_nonunit_F_key_count": f_count,
            "required_all_nonunit_R_key_count": r_count,
            "emitted_all_nonunit_R_key_count": r_count,
        }
        assert candidate["qfactorial_index_max"] == 2 * level + 1
        assert candidate["data_profile"] == A1.DATA_PROFILE
        assert candidate["product_spine_eligible"] is True
        assert candidate["claim_boundaries"] == {
            "braided_fusion_category_presentation": True,
            "pentagon_and_hexagon_authority_requires_independent_replay": True,
            "compatible_unitarity_claimed": False,
            "microscopic_realization_claimed": False,
        }
    assert len(set(canonical_artifacts)) == 4

    # Fixed convention controls: level one is the positive semion orientation.
    level_one = _candidate(artifacts[0])["spec"]
    assert level_one["F"] == {
        "1|1|1|1|0|0": {"rat": [-1, 1]}}
    assert level_one["R"] == {
        "1|1|0": {
            "coeffs": [1, 0, 1],
            "root_order": "real_imag_lex_exact@v1",
            "root_index": 2,
        }}

    # The released manifest ends at four by proposition, not capability.  A
    # source-blind exact primary member beyond it remains constructible but
    # receives no family-coverage claim until a successor manifest lists it.
    level_five = A1.generate_primary(5)
    assert level_five["level"] == 5
    assert len(level_five["spec"]["F"]) > 238
    rejects(
        lambda: A1.build_artifact(manifest, 5),
        "unlisted level admitted under the finite manifest",
        "outside this released family manifest")

    unsorted = copy.deepcopy(manifest)
    unsorted["parameter_points"] = [{"level": 2}, {"level": 1}]
    rejects(
        lambda: A1.validate_manifest(unsorted),
        "unsorted finite parameter set",
        "finite exact set")
    external = copy.deepcopy(manifest)
    external["external_source_input_used"] = True
    rejects(
        lambda: A1.validate_manifest(external),
        "external source enabled in blind construction")
    hidden_cap = copy.deepcopy(manifest)
    hidden_cap["claim_boundaries"][
        "largest_listed_level_is_capability_boundary"] = True
    rejects(
        lambda: A1.validate_manifest(hidden_cap),
        "finite release mislabelled as a capability boundary",
        "claim boundaries")
    self_upgraded = copy.deepcopy(manifest)
    self_upgraded["claim_boundaries"][
        "compatible_unitarity_claimed"] = True
    rejects(
        lambda: A1.validate_manifest(self_upgraded),
        "N/F/R manifest self-upgraded to compatible unitarity",
        "claim boundaries")

    # The materializer explicitly removes all external-database variables.
    clean_environment = dict(os.environ)
    for name in A1.FORBIDDEN_BLIND_INPUT_ENVIRONMENT:
        clean_environment.pop(name, None)
    poisoned_environment = dict(clean_environment)
    for name in A1.FORBIDDEN_BLIND_INPUT_ENVIRONMENT:
        poisoned_environment[name] = HERE
    assert CI.canonical_bytes(A1.generate_primary(
        2, environment=clean_environment)) == CI.canonical_bytes(
            A1.generate_primary(2, environment=poisoned_environment))

    # Primary regeneration rejects any exact F mutation.  Independently, the
    # second q-6j implementation and the general verifier reject it without
    # relying on identity-digest failure.
    changed = copy.deepcopy(artifacts[0])
    changed_candidate = _candidate(changed)
    changed_candidate["spec"]["F"]["1|1|1|1|0|0"] = {
        "rat": [1, 1]}
    rejects(
        lambda: A1.validate_artifact(changed),
        "changed F value under a stale construction identity",
        "digest does not bind")
    independent = A1.independent_replay(
        artifacts,
        rejected=[{
            "label": "changed level-one F value",
            "artifact": changed,
        }])
    assert independent == {
        "schema": A1.INDEPENDENT_SCHEMA,
        "construction_ruleset": A1.RULESET,
        "admission_grade": A1.ADMISSION_GRADE,
        "replayed_levels": [1, 2, 3, 4],
        "F_key_counts": [1, 14, 71, 238],
        "R_key_counts": [1, 5, 13, 26],
        "modular_classes": ["MTC_pseudounitary"] * 4,
        "formula_reconstruction_passed": True,
        "pentagon_passed": True,
        "both_hexagons_passed": True,
        "fresh_general_verifier_replay_passed": True,
    }

    # The family-level claim is the exact finite manifest, not four unrelated
    # positive examples.  It also crosses the two proposal coordinates only at
    # their proper layers: one unique released L0 based-ring leaf and the
    # ordinary exact scalar F/R spine identity.
    family = A1.build_family_replay(
        manifest,
        artifacts,
        repo=os.path.dirname(HERE),
        independent_replay_result=independent)
    assert family["family_cover_grade"] == A1.FAMILY_COVER_GRADE
    assert family["parameter_points"] == [
        {"level": 1}, {"level": 2}, {"level": 3}, {"level": 4}]
    assert [
        (row["level"],
         row["released_l0_match"]["categorical_rank"],
         row["released_l0_match"]["canon_position"])
        for row in family["members"]
    ] == [(1, 2, 1), (2, 3, 1), (3, 4, 2), (4, 5, 3)]
    assert all(
        row["ordinary_spine_integration"][
            "fusion_equivalence_ruleset"] == "equivalence@v1" and
        row["ordinary_spine_integration"][
            "braided_equivalence_ruleset"] ==
                "equivalence@v1-joint-fr-gauge@2"
        for row in family["members"])
    assert len({
        row["ordinary_spine_integration"]["r_spine_identity"]["id"]
        for row in family["members"]
    }) == 4

    # MC-5 real construction-edge control.  The expensive formula,
    # pentagon/hexagon, and ordinary identity replays above were freshly
    # completed in this transaction.  This adapter binds their complete exact
    # outputs into the role-typed edge witness without rerunning the same
    # mathematics merely because it is wrapped by the generic edge contract.
    # The standalone edge test independently proves that such a witness enters
    # the ordinary CL/AB/admission/conflict machinery.
    edge_registry, _edge_raw = EDGE_PROFILES.load_registry(
        expected_semantic_sha256=
            EDGE_PROFILES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    identity_registry, _identity_raw = IDENTITY.load_registry(
        expected_semantic_sha256=
            IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    construction_profile = EDGE_PROFILES.endpoint_profile(
        edge_registry, "construction_presentation")
    construction_presentation = IDENTITY.mint_registered_identity(
        identity_registry, construction_profile["identity_profile"], {
            "schema": "construction-presentation-key@v1",
            "construction_ruleset": A1.RULESET,
            "family_manifest": K2.canonical_identity_reference(
                artifacts[0]["family_manifest_identity"]),
            "family_member": K2.canonical_identity_reference(
                artifacts[0]["family_member_identity"]),
            "formula_contract": copy.deepcopy(A1.FORMULA_CONTRACT),
        }, expected_registry_semantic_sha256=
            IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    target_r_spine = family["members"][0][
        "ordinary_spine_integration"]["r_spine_identity"]
    independent_identity = CI.mint_identity(
        "autotqft.atlas.a1-independent-replay@exact-result-v1", "IR",
        {
            "schema": "a1-independent-replay-edge-support@v1",
            "result": independent,
            "ordinary_spine_integration": family["members"][0][
                "ordinary_spine_integration"],
        })
    endpoint_resolver = {
        construction_presentation["id"]: construction_presentation,
        target_r_spine["id"]: target_r_spine,
    }
    dependency_resolver = {
        identity["id"]: identity for identity in (
            artifacts[0]["family_manifest_identity"],
            artifacts[0]["family_member_identity"],
            artifacts[0]["construction_replay_identity"],
            independent_identity,
        )
    }

    def edge_endpoint_validator(
            identity, *, endpoint_profile, subject_kind):
        if endpoint_profile == "construction_presentation":
            if not CI.compare_identity_for_write(
                    construction_presentation, identity):
                raise ValueError("A1 edge names another presentation")
        elif endpoint_profile == "braided_parent":
            K2.validate_spine_identity(identity, expected_level="R")
            if not CI.compare_identity_for_write(target_r_spine, identity):
                raise ValueError("A1 edge names another braided target")
        else:
            raise ValueError("A1 edge uses an unexpected endpoint profile")
        return {
            "schema": EDGES.EDGE_ENDPOINT_VERDICT_SCHEMA,
            "endpoint_profile": endpoint_profile,
            "subject_kind": subject_kind,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    def edge_dependency_validator(identity, *, role):
        if identity["id"] not in dependency_resolver:
            raise ValueError("A1 edge dependency is outside the exact closure")
        return {
            "schema": EDGES.EDGE_DEPENDENCY_VERDICT_SCHEMA,
            "role": role,
            "outcome": "VALID",
            "validated_identity": identity,
        }

    edge_controls = {
        "complete_exact_layers": ["N", "F", "R"],
        "formula_reconstruction_passed": True,
        "pentagon_passed": True,
        "both_hexagons_passed": True,
        "ordinary_identity_resolution_replayed": True,
        "external_source_input_used": False,
    }

    def a1_edge_witness_validator(
            identity, *, edge_profile, evidence_policy):
        body = identity["payload"]
        if (
                edge_profile["id"] !=
                    "internal_category_construction@v1" or
                body["validation_controls"] != edge_controls or
                {row["id"] for row in body["supporting_artifacts"]} !=
                    set(dependency_resolver) - {
                        artifacts[0]["construction_replay_identity"]["id"]}):
            raise ValueError("A1 edge witness closure is incomplete")
        candidate = _candidate(artifacts[0])
        if (
                set(candidate["spec"]) < {"N", "F", "R"} or
                candidate["data_profile"] != A1.DATA_PROFILE or
                independent["replayed_levels"] != [1, 2, 3, 4] or
                any(independent[field] is not True for field in (
                    "formula_reconstruction_passed", "pentagon_passed",
                    "both_hexagons_passed",
                    "fresh_general_verifier_replay_passed")) or
                body["edge_result"]["result_endpoints"][0]["identity"][
                    "id"] != target_r_spine["id"]):
            raise ValueError("A1 edge did not bind the real complete replay")
        return {
            "schema": EDGES.EDGE_WITNESS_VERDICT_SCHEMA,
            "edge_profile": edge_profile["id"],
            "evidence_policy": evidence_policy,
            "outcome": "VALID",
            "validated_witness_identity": identity,
            "validated_edge_key": body["edge_key"],
            "validated_edge_result": body["edge_result"],
            "validated_method": body["method"],
            "validated_supporting_artifacts": body["supporting_artifacts"],
            "validation_controls": body["validation_controls"],
        }

    edge_context = EDGES.EdgeValidationContext(
        endpoint_resolver=endpoint_resolver,
        endpoint_validators={
            "construction_presentation": edge_endpoint_validator,
            "braided_parent": edge_endpoint_validator,
        },
        dependency_resolver=dependency_resolver,
        dependency_validators={
            identity["domain"]: edge_dependency_validator
            for identity in dependency_resolver.values()},
        witness_validators={
            "internal_category_construction@v1":
                a1_edge_witness_validator},
    )
    a1_edge_key = EDGES.mint_edge_key(
        "internal_category_construction@v1", [EDGES.edge_endpoint(
            "construction_presentation", "construction_presentation",
            construction_presentation)],
        equivalence_profile="equivalence@v1-joint-fr-gauge@2",
        parameters=[{
            "schema": "a1-wzw-construction-parameter@v1", "level": 1}],
        conventions=[{
            "schema": "a1-wzw-formula-contract@v1",
            "contract": copy.deepcopy(A1.FORMULA_CONTRACT)}],
        context=edge_context)
    a1_edge_result = EDGES.edge_result(
        a1_edge_key, [EDGES.edge_endpoint(
            "category_output", "braided_parent", target_r_spine)],
        assertion_payload={}, context=edge_context)
    a1_edge_witness = EDGES.mint_edge_witness(
        a1_edge_key, a1_edge_result,
        method_identity=artifacts[0]["construction_replay_identity"],
        supporting_artifacts=[
            artifacts[0]["family_manifest_identity"],
            artifacts[0]["family_member_identity"], independent_identity],
        validation_controls=edge_controls, context=edge_context)
    assert a1_edge_witness["payload"]["edge_result"] == a1_edge_result

    # The committed writer release must be exactly the family just freshly
    # reconstructed above.  Historical implementation bytes are authenticated
    # at the bound producer commit; no second mathematical replay is needed
    # merely to compare the same in-process exact result with persisted bytes.
    release_root = os.path.join(
        os.path.dirname(HERE), *CAMPAIGN.RELEASE_ROOT_RELATIVE.split("/"))
    released_run, released_artifacts, released = CAMPAIGN.load_evidence(
        release_root, fresh_validate_members=False)
    CAMPAIGN._validate_historical_implementation(
        os.path.dirname(HERE), released_run)
    assert released_run["code_snapshot"] == (
        "613ebcf9f469d8031bf8b135510661c9dac2400e")
    assert [CI.canonical_bytes(value) for value in released_artifacts] == [
        CI.canonical_bytes(value) for value in artifacts]
    assert released["family_replay"] == family
    assert released["checks"] == CAMPAIGN.REPLAY_CHECKS

    # Persistence is a byte-exact resume layer over the already validated
    # scientific objects.  Avoid rerunning the expensive mathematical checks
    # solely to exercise filesystem resume mechanics; this test's artifacts
    # and family replay were genuinely reconstructed and checked immediately
    # above.
    implementation_rows = [
        {"file": relative, "sha256": "0" * 64}
        for relative in sorted(CAMPAIGN._IMPLEMENTATION_FILES)]
    run_document = {
        "schema": CAMPAIGN.RUN_SCHEMA,
        "code_snapshot": "0" * 40,
        "family_manifest": {
            "file": CAMPAIGN.MANIFEST_RELATIVE,
            "sha256": hashlib.sha256(
                CI.canonical_bytes(manifest)).hexdigest(),
        },
        "construction_ruleset": A1.RULESET,
        "parameter_points": copy.deepcopy(manifest["parameter_points"]),
        "member_artifacts": [
            "members/level-%04d/artifact.json" % point["level"]
            for point in manifest["parameter_points"]],
        "implementation": {
            "files": implementation_rows,
            "file_set_sha256": hashlib.sha256(
                CI.canonical_bytes(implementation_rows)).hexdigest(),
        },
        "environment_contract": {
            "external_source_input_used": False,
            "prior_product_kb_input_used": False,
            "operational_time_is_scientific_boundary": False,
            "operational_memory_is_scientific_boundary": False,
        },
    }
    original_validate_artifact = A1.validate_artifact
    A1.validate_artifact = lambda artifact, **_kwargs: artifact
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-a1-s1-campaign-test-") as run_root:
            persisted = CAMPAIGN.materialize_evidence(
                run_root, run_document, artifacts, family)
            assert CAMPAIGN.materialize_evidence(
                run_root, run_document, artifacts, family) == persisted
            loaded_run, loaded_artifacts, loaded_replay = (
                CAMPAIGN.load_evidence(run_root))
            assert loaded_run == run_document
            assert [CI.canonical_bytes(value) for value in loaded_artifacts] == [
                CI.canonical_bytes(value) for value in artifacts]
            assert loaded_replay == persisted

            replay_path = os.path.join(
                run_root, CAMPAIGN.REPLAY_FILE)
            escaped = copy.deepcopy(persisted)
            escaped["persisted_members"][0]["artifact"] = "../artifact.json"
            with open(replay_path, "wb") as handle:
                handle.write(CI.canonical_bytes(escaped))
            rejects(
                lambda: CAMPAIGN.load_evidence(run_root),
                "persisted member path escaped its exact evidence slot",
                "member binding is malformed")
            with open(replay_path, "wb") as handle:
                handle.write(CI.canonical_bytes(persisted))

            changed_path = os.path.join(
                run_root,
                "members",
                "level-0001",
                "family_member_identity.json")
            changed_identity = copy.deepcopy(
                artifacts[0]["family_member_identity"])
            changed_identity["payload"]["coverage_ordinal"] = 2
            with open(changed_path, "wb") as handle:
                handle.write(CI.canonical_bytes(changed_identity))
            rejects(
                lambda: CAMPAIGN.load_evidence(run_root),
                "mutated resumed family-member identity",
                "identity differs")
    finally:
        A1.validate_artifact = original_validate_artifact

    # A released symmetry origin gets authority only through a fresh replay,
    # and every member inside the real released ranks-1--7 L0 window carries
    # the separate matching category-coordinate origin.  The test validator
    # below authorizes only the already validated committed canon bytes; the
    # production clean-genesis writer still supplies its fixed fresh L0 replay
    # validator.
    first = artifacts[0]
    manifest_identity = first["family_manifest_identity"]
    member_identity = first["family_member_identity"]
    replay_identity = first["construction_replay_identity"]
    candidate = _candidate(first)
    based_ring_identity = candidate["based_ring_identity"]
    storage = {}
    canon_manifest, canon_documents = L0_CANON.load_canon(
        os.path.dirname(HERE))
    rank_document = canon_documents[2]
    l0_replay = rank_document["replay"]
    l0_replay_raw = CI.canonical_bytes(l0_replay)
    l0_replay_path = "category-l0/rank-0002/replay.json"
    storage[l0_replay_path] = l0_replay_raw
    category_origin = ORIGIN.category_origin_for_replay(
        l0_replay_path,
        l0_replay_raw,
        l0_replay,
        family["members"][0]["released_l0_match"]["canon_position"],
        K2.mint_based_ring_identity,
        K2.validate_based_ring_identity)

    def released_canon_validator(
            *, replay_binding, replay_bytes, replay):
        assert replay_bytes == l0_replay_raw
        assert replay == l0_replay
        assert canon_manifest["release_sha256"] == family[
            "released_l0_canon"]["release_sha256"]
        return {
            "claim_grade": "REPLAYED_EXHAUSTION",
            "replay_sha256": replay_binding["sha256"],
            "plan_id": replay["plan_id"],
            "plan_sha256": replay["plan_sha256"],
            "accepted_ring_list_sha256":
                replay["accepted_ring_list_sha256"],
        }

    evidence = {
        "schema": ORIGIN.SYMMETRY_EVIDENCE_SCHEMA,
        "construction_ruleset": A1.RULESET,
        "admission_grade": A1.ADMISSION_GRADE,
        "family_manifest": _identity_binding(
            "symmetry/a1/s1/manifest.json",
            manifest_identity,
            storage),
        "family_member": _identity_binding(
            "symmetry/a1/s1/level-1-member.json",
            member_identity,
            storage),
        "construction_replay": _identity_binding(
            "symmetry/a1/s1/level-1-replay.json",
            replay_identity,
            storage),
        "l0_crosscheck": {
            "state": "MATCHED_REPLAYED_L0",
            "declared_window": {
                "categorical_rank_window_max": 7,
                "fusion_multiplicity_window_max": 1,
            },
            "category_origin": category_origin,
        },
    }
    origin = {
        "schema": ORIGIN.SCHEMA,
        "lane": ORIGIN.SYMMETRY_LANE,
        "based_ring_identity_id": based_ring_identity["id"],
        "evidence": evidence,
    }
    validated_origin = ORIGIN.validate_spine_origin(
        origin,
        based_ring_identity,
        artifact_loader=lambda path: storage[path],
        l0_replay_validator=released_canon_validator,
        released_l0_window={
            "categorical_rank_window_max": 7,
            "fusion_multiplicity_window_max": 1,
        },
        symmetry_validators={
            A1.RULESET: A1.released_origin_adapter},
        mint_based_ring_identity=K2.mint_based_ring_identity,
        validate_based_ring_identity=K2.validate_based_ring_identity)
    assert validated_origin == origin

    print(
        "A1 S1 release controls pass: finite manifest levels 1-4, "
        "exact q-6j N/F/R, level-5 no-cap control, source firewall, "
        "independent formula reconstruction, pentagon, both hexagons, "
        "modular cross-check, mutation rejection, exact family cover, "
        "real released-L0 matches, ordinary exact scalar spine identities, "
        "and fresh dual-origin replay")


if __name__ == "__main__":
    main()
