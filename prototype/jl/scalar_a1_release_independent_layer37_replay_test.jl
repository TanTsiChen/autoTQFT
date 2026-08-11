#!/usr/bin/env julia
"""Portable exact and adversarial controls for the independent layer 37."""

include(joinpath(
    @__DIR__, "src", "ScalarA1ReleaseIndependentLayer37Replay.jl"))
using .ScalarA1ReleaseIndependentLayer37Replay
using Test

const M = ScalarA1ReleaseIndependentLayer37Replay
const IR = M.IR
const CI = M.CI
const PROTOTYPE = normpath(joinpath(@__DIR__, ".."))

function load_candidate(name; text_newline=false)
    raw = read(joinpath(PROTOTYPE, name))
    if text_newline
        @test !isempty(raw) && raw[end] == 0x0a
        pop!(raw)
        @test isempty(raw) || raw[end] != 0x0a
    end
    document = IR.parse_exact_json_bytes(raw)
    @test IR.canonical_stream_bytes(document) == raw
    document
end

function reference(artifact_id, artifact_schema; raw=UInt8[])
    M._artifact_reference(artifact_id, artifact_schema, raw)
end

function fixture_reference(artifact_schema, token)
    reference(
        "fixture-" * String(token) * "-sha256-" * repeat("0", 64),
        artifact_schema)
end

function identity_reference(identity)
    Dict{String,Any}(
        "schema" => IR.IDENTITY_REFERENCE_SCHEMA,
        "id" => identity["id"],
        "canonical_identity" => deepcopy(identity),
    )
end

function remint!(document, id_field, prefix, tag)
    document[id_field] = M._document_id(prefix, tag, document["body"])
    document
end

function mint_source_receipt(subject_reference)
    runtime_reference = fixture_reference(
        IR.EXACT_RUNTIME_ATTESTATION_SCHEMA, "exact-runtime")
    implementation_reference = fixture_reference(
        IR.CLOSED_IMPLEMENTATION_SCHEMA, "closed-implementation")
    component_reference = fixture_reference(
        "python-source@v1", "python-source")
    component_reference["media_type"] = "text/plain"
    kernel_reference = fixture_reference(
        IR.CLOSED_KERNEL_SCHEMA, "closed-kernel")
    plan = Any[
        Dict{String,Any}(
            "predicate_id" => "contract",
            "cost_class" => "C0_contract_bytes",
            "depends_on" => Any[],
            "proposition" => "contract-bytes@v1"),
        Dict{String,Any}(
            "predicate_id" => "fusion_coherence",
            "cost_class" => "C4_global_coherence",
            "depends_on" => Any["contract"],
            "proposition" => "fusion-coherence@v1"),
    ]
    trace = Any[
        Dict{String,Any}(
            "predicate_id" => "contract",
            "outcome" => "PROVED",
            "evidence_artifacts" => Any[deepcopy(subject_reference)]),
        Dict{String,Any}(
            "predicate_id" => "fusion_coherence",
            "outcome" => "PROVED",
            "evidence_artifacts" => Any[kernel_reference]),
    ]
    body = Dict{String,Any}(
        "authority" =>
            "scoped_exact_candidate_receipt_no_admission_no_writer_no_product",
        "verifier_role" => "primary_exact",
        "verification_scope" => "one_closed_presentation",
        "subject" => deepcopy(subject_reference),
        "proposition_profile" => "fusion-category-validity@v1",
        "verification_route_profile" => "exact-scalar-closed-object@v1",
        "runtime_contract" => runtime_reference,
        "implementation" => implementation_reference,
        "component_closure" => Any[component_reference],
        "parent_receipt_ids" => Any[],
        "parent_implementation_ids" => Any[],
        "predicate_plan" => plan,
        "execution_trace" => trace,
        "outcome" => "PROVED",
        "reuse_key" => "",
        "fresh_process" => false,
        "reuse_collision_policy" =>
            "sha256_address_hit_requires_exact_artifact_byte_comparison",
        "independent_from_parent" => false,
        "repeated_same_implementation_counts_as_independent" => false,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "heuristic_pruning_used" => false,
        "search_authority" => false,
        "admission_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
    body["reuse_key"] = IR._verification_reuse_key(body)
    receipt = Dict{String,Any}(
        "schema" => IR.VERIFICATION_RECEIPT_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "receipt_id" => IR._execution_contract_id(
            IR.VERIFICATION_RECEIPT_SCHEMA, body),
        "body" => body,
    )
    IR._validate_fixed_exact_json_artifact(
        IR.VERIFICATION_RECEIPT_SCHEMA, receipt)
end

function mint_f_adapter()
    n_identity = CI.mint_identity(
        "fixture.logical.n@v1", "LP",
        Dict{String,Any}("schema" => "fixture-logical-n@v1"))
    f_identity = CI.mint_identity(
        "fixture.logical.f@v1", "LP",
        Dict{String,Any}("schema" => "fixture-logical-f@v1"))
    subject_reference = fixture_reference(
        IR.NF_PRESENTATION_SCHEMA, "nf-presentation")
    receipt = mint_source_receipt(subject_reference)
    receipt_raw = IR.canonical_stream_bytes(receipt)
    receipt_reference = reference(
        receipt["receipt_id"], IR.VERIFICATION_RECEIPT_SCHEMA;
        raw=receipt_raw)
    projection = Dict{String,Any}(
        "schema" =>
            "scientific-verification-receipt-predicate-projection@v1",
        "proposition_profile" => "fusion-category-validity@v1",
        "predicate_plan_rows" => Any[deepcopy(
            receipt["body"]["predicate_plan"][2])],
        "execution_trace_rows" => Any[deepcopy(
            receipt["body"]["execution_trace"][2])],
        "projection_outcome" => "PROVED",
    )
    scope = Dict{String,Any}(
        "schema" => "scientific-receipt-adapter-scope-boundary@v1",
        "one_closed_presentation_validity_only" => true,
        "based_ring_canonicalization_computed" => false,
        "semantic_subject_computed" => false,
        "equivalence_computed" => false,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
        "category_census_completeness_computed" => false,
    )
    logical_f = identity_reference(f_identity)
    body = Dict{String,Any}(
        "schema" => M._ADAPTER_BODY_SCHEMA,
        "activation" => "release-candidate",
        "authority" => M._ADAPTER_AUTHORITY,
        "adapter_profile" =>
            "cr1-fusion-presentation-validity-evidence@candidate-v1",
        "route" => "scalar_category",
        "record_level" => "F",
        "closure_manifest_id" =>
            "closed-artifact-closure-manifest-sha256-" * repeat("1", 64),
        "closure_root" => fixture_reference(
            IR.RECEIPT_ASSEMBLY_SCHEMA, "receipt-assembly"),
        "receipt_state" => fixture_reference(
            IR.RECEIPT_STATE_SCHEMA, "receipt-state"),
        "receipt_root" => fixture_reference(
            IR.SCALAR_RUNTIME_ROOT_SCHEMA, "scalar-runtime-root"),
        "runtime_contract" => fixture_reference(
            IR.RUNTIME_CONTRACT_SCHEMA, "cr1-runtime"),
        "source_role" => "fusion_parent",
        "source_receipt_reference" => receipt_reference,
        "source_receipt" => receipt,
        "source_parent_receipt_ids" => Any[],
        "source_presentation" => subject_reference,
        "predicate_projection" => projection,
        "transport_profile" => M._ADAPTER_TRANSPORT_PROFILE,
        "logical_coordinates" => Dict{String,Any}(
            "schema" =>
                "scientific-verification-logical-coordinate-closure@v1",
            "n_logical_presentation" => identity_reference(n_identity),
            "f_logical_presentation" => logical_f,
            "r_logical_presentation" => nothing),
        "primary_artifact" => Dict{String,Any}(
            "role" => "subject_coordinates",
            "artifact_profile" => "f_coordinates",
            "artifact" => deepcopy(logical_f)),
        "parent_adapter_records" => Any[],
        "outcome" => "PROVED_PRESENTATION_VALIDITY",
        "complete_source_receipt_binding" => true,
        "complete_coordinate_projection" => true,
        "complete_parent_accounting" => true,
        "category_algebra_recomputed" => false,
        "claim_scope" => scope,
        "record_is_scientific_claim" => false,
        "independent_evidence_claimed" => false,
        "scientific_authority" => false,
        "category_identity_authority" => false,
        "equivalence_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false,
    )
    identity = CI.mint_identity(
        M._ADAPTER_DOMAIN, M._ADAPTER_NAMESPACE, body)
    Dict{String,Any}(
        "schema" => M.ADAPTER_SCHEMA,
        "adapter_record_id" => identity["id"],
        "canonical_identity" => identity)
end

function mint_f_semantic_subject(based_ring)
    signature = (
        "{\"invariant_vector\":[{\"rat\":[-1,1]}]," *
        "\"lattice_canonicalization\":\"autotqft-saturated-row-hnf@v1\"," *
        "\"saturated_kernel_basis\":[[1]]," *
        "\"schema\":\"scalar-gauge-orbit-signature@v2\"," *
        "\"support_pattern\":[1]}")
    spine_payload = Dict{String,Any}(
        "schema" => M._SPINE_KEY_SCHEMA,
        "level" => "F",
        "based_ring_identity" => deepcopy(based_ring),
        "canonical_f_orbit_signature" => signature)
    spine = CI.mint_identity(M._SPINE_DOMAINS["F"], "SP", spine_payload)
    ring_raw = IR.canonical_stream_bytes(based_ring)
    body = Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" => "compact_exact_semantic_subject_no_claim_no_admission",
        "compatibility_scope" => M.CONTEXT_COMPATIBILITY_SCOPE,
        "level" => "F",
        "original_identity_id" => spine["id"],
        "based_ring_identity" => reference(
            based_ring["id"], M.BASED_RING_IDENTITY_SCHEMA; raw=ring_raw),
        "canonical_f_orbit_signature" => signature,
        "canonical_joint_fr_orbit_signature" => nothing,
        "category_identity_authority" => false,
        "scientific_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    document = Dict{String,Any}(
        "schema" => M.SEMANTIC_SUBJECT_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "semantic_subject_id" => M._document_id(
            M._SEMANTIC_PREFIX, M._SEMANTIC_TAG, body),
        "body" => body)
    document, spine
end

function mint_f_c7(runtime_reference, adapter_reference, ring_reference,
                   semantic_reference, spine_identity)
    kernel = Dict{String,Any}(
        "schema" => "atlas-receipt-backed-fr-subject-kernel@v1-candidate",
        "level" => "F",
        "profile_outcome" => "PROVED",
        "context_profile" =>
            "admitted-based-ring-equivalence-context@candidate-v1",
        "source_context_semantic_sha256" => repeat("1", 64),
        "transported_context_semantic_sha256" => repeat("2", 64),
        "context_reconstruction_completed" => true,
        "complete_automorphism_action_consumed" => true,
        "exhaustive_based_ring_reenumeration_performed" => false,
        "based_ring_automorphism_order" => 1,
        "gauge_signature_schema" => "scalar-gauge-orbit-signature@v2",
        "receipt_validation_performed_in_kernel" => false,
        "local_category_algebra_recomputed" => false,
        "unknown_coordinates_selected" => false,
        "solver_invoked" => false,
        "semantic_orbit_identity_computed" => true,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
        "released_authority" => false,
        "product_authority" => false,
        "equivalence_ruleset" => "equivalence@v1",
        "canonicalization" =>
            "canonical-based-ring-aut-n-saturated-character-lattice@v1",
        "complete_coordinate_universe" => true,
        "scalar_coordinate_count" => 1,
        "semantic_subject" => deepcopy(spine_identity))
    body = Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" =>
            "receipt_backed_context_bound_c7_primary_only_no_admission",
        "level" => "F",
        "original_result_identity_id" =>
            "XR2-sha256-" * repeat("3", 64),
        "resolution_profile" =>
            "one-complete-scalar-f-orbit-from-cr1-receipt-and-admitted-context@candidate-v1",
        "scope" =>
            "fusion_category_scalar_from_cr1_receipt_with_based_ring_context",
        "compatibility_scope" => M.CONTEXT_COMPATIBILITY_SCOPE,
        "runtime_contract" => runtime_reference,
        "presentation_evidence" => adapter_reference,
        "context_compatibility_root" => fixture_reference(
            IR.LOGICAL_ROOT_SCHEMA, "context-root"),
        "semantic_parent" => ring_reference,
        "fusion_receipt_backed_result" => nothing,
        "semantic_subject" => semantic_reference,
        "kernel_receipt" => kernel,
        "primary_receipt_evidence_consumed" => true,
        "context_consumed" => true,
        "complete_automorphism_action_consumed" => true,
        "semantic_orbit_identity_computed" => true,
        "category_algebra_recomputed" => false,
        "independent_mathematical_replay_consumed" => false,
        "assurance_status" => M.ASSURANCE_STATUS,
        "solution_family_exhaustion_computed" => false,
        "solution_set_orbit_partition_computed" => false,
        "global_braiding_enumeration_computed" => false,
        "scientific_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    document = Dict{String,Any}(
        "schema" => M.C7_RESULT_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "result_id" => M._document_id(
            M._C7_PREFIX, M._C7_TAG, body),
        "body" => body)
    document
end

function mint_f_support(runtime_reference, adapter_reference, c7_reference,
                        ring_reference, semantic_reference)
    body = Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" => "receipt_backed_primary_only_support_no_admission",
        "level" => "F",
        "support_profile" =>
            "fusion-category-from-complete-scalar-presentation-validity-and-admitted-based-ring-context@candidate-v3",
        "compatibility_scope" => M.CONTEXT_COMPATIBILITY_SCOPE,
        "runtime_contract" => runtime_reference,
        "presentation_evidence" => adapter_reference,
        "direct_c7_result" => c7_reference,
        "context_compatibility_root" => fixture_reference(
            IR.LOGICAL_ROOT_SCHEMA, "support-context-root"),
        "semantic_parent" => ring_reference,
        "fusion_support" => nothing,
        "semantic_subject" => semantic_reference,
        "assurance_status" => M.ASSURANCE_STATUS,
        "complete_support_accounting" => true,
        "category_algebra_recomputed" => false,
        "independent_mathematical_replay_consumed" => false,
        "scientific_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    Dict{String,Any}(
        "schema" => M.SUPPORT_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "support_id" => M._document_id(
            M._SUPPORT_PREFIX, M._SUPPORT_TAG, body),
        "body" => body)
end

function mint_f_claim(runtime_reference, support_reference,
                      semantic_reference)
    body = Dict{String,Any}(
        "activation" => "release-candidate",
        "authority" =>
            "primary_receipt_backed_candidate_claim_no_admission",
        "claim_contract" => "successor-nfr-predicate-claims@candidate-v1",
        "level" => "F",
        "subject_kind" => "fusion_parent",
        "asserted_proposition" => "fusion_category",
        "asserted_value" => "PROVED",
        "equivalence_profile" => "equivalence@v1",
        "compatibility_scope" => M.CLAIM_COMPATIBILITY_SCOPE,
        "runtime_contract" => runtime_reference,
        "support_record" => support_reference,
        "semantic_subject" => semantic_reference,
        "semantic_claim_key_compatibility_root" => fixture_reference(
            IR.LOGICAL_ROOT_SCHEMA, "claim-key-root"),
        "required_parent_claim" => fixture_reference(
            IR.LOGICAL_ROOT_SCHEMA, "claim-parent-root"),
        "assurance_status" => M.ASSURANCE_STATUS,
        "record_is_scientific_claim" => true,
        "independent_mathematical_replay_consumed" => false,
        "complete_claim_support_accounting" => true,
        "scientific_authority" => false,
        "admission_authority" => false,
        "current_view_authority" => false,
        "released_authority" => false,
        "writer_authority" => false,
        "product_authority" => false)
    Dict{String,Any}(
        "schema" => M.CLAIM_SCHEMA,
        "canonicalizer" => "autotqft-exact-json@v1",
        "digest_algorithm" => "sha256",
        "claim_id" => M._document_id(
            M._CLAIM_PREFIX, M._CLAIM_TAG, body),
        "body" => body)
end

@testset "persisted layer-37 receipt is the exact terminal projection" begin
    receipt = load_candidate(
        "scalar_a1_release_independent_layer37_replay_v1_candidate.json")
    M.validate_layer37_receipt(receipt)
    @test receipt["receipt_id"] ==
        "scalar-a1-release-independent-layer37-replay-sha256-" *
        "eb336e46b8144bea5d1c9d51c1f0bd663d54fc879334d3853cc3ac26a86ebaa9"
    body = receipt["body"]
    @test body["layer_profile_count"] == 37
    @test body["layer_artifact_count"] == 904
    @test body["layer_occurrence_count"] == 822
    @test body["c7_kernel_mathematics_recomputed"] === false
    @test body["scientific_authority"] === false
    @test body["release_authority"] === false

    manifest = IR.validate_closure_manifest(load_candidate(
        "scalar_a1_release_direct_downstream_occurrence_observation_v1_candidate.json";
        text_newline=true))
    references = Dict(
        String(row["artifact_id"]) => row
        for row in manifest["body"]["artifact_index"])
    profiles = Set(String.(body["layer_profiles"]))
    expected_artifacts = sort(String[
        artifact_id for (artifact_id, row) in references
        if String(row["artifact_schema"]) in profiles])
    @test body["layer_artifact_ids"] == expected_artifacts
    expected_occurrences = sort([(
        String(row["dependent_artifact_id"]), String(row["occurrence"]),
        String(row["role"]), String(row["dependency_artifact_id"]))
        for row in manifest["body"]["dependency_occurrences"]
        if String(references[String(row["dependent_artifact_id"])][
            "artifact_schema"]) in profiles])
    actual_occurrences = [(
        String(row["dependent_artifact_id"]), String(row["occurrence"]),
        String(row["role"]), String(row["dependency_artifact_id"]))
        for row in body["layer_dependency_occurrences"]]
    @test actual_occurrences == expected_occurrences

    changed = deepcopy(receipt)
    changed["body"]["scientific_authority"] = true
    changed["receipt_id"] = M._RECEIPT_PREFIX * M._sha256(
        IR.canonical_stream_bytes(Any[M._RECEIPT_TAG, changed["body"]]))
    @test_throws M.Layer37ReplayRejected M.validate_layer37_receipt(changed)

    changed = deepcopy(receipt)
    changed["body"]["layer_dependency_occurrences"][1],
        changed["body"]["layer_dependency_occurrences"][2] =
        changed["body"]["layer_dependency_occurrences"][2],
        changed["body"]["layer_dependency_occurrences"][1]
    changed["receipt_id"] = M._RECEIPT_PREFIX * M._sha256(
        IR.canonical_stream_bytes(Any[M._RECEIPT_TAG, changed["body"]]))
    @test_throws M.Layer37ReplayRejected M.validate_layer37_receipt(changed)
end

@testset "fixed 30 plus seven registry and Runtime are exact" begin
    registry = load_candidate(
        "scalar_a1_release_profile_registry_v1_candidate.json";
        text_newline=true)
    M.validate_layer37_registry(registry)
    layer_registry = deepcopy(registry)
    layer_registry["body"]["profiles"] = [
        row for row in registry["body"]["profiles"]
        if row["artifact_schema"] in M._LAYER37_SCHEMAS]
    layer_registry["registry_id"] = IR._REGISTRY_PREFIX *
        IR._document_digest(
            IR._REGISTRY_TAG, IR.PROFILE_REGISTRY_SCHEMA,
            layer_registry["body"])
    @test layer_registry["registry_id"] == M.LAYER37_PROFILE_REGISTRY_ID
    M.validate_layer37_registry(
        layer_registry; allow_terminal_superset=false)

    runtime = load_candidate(
        "atlas_runtime_contract_v3_candidate.json"; text_newline=true)
    M._validate_runtime(runtime)
    @test length(M._runtime_occurrences(
        runtime, runtime["runtime_id"])) == 188
    changed = deepcopy(runtime)
    changed["body"]["scientific_authority"] = true
    remint!(changed, "runtime_id", M._RUNTIME_PREFIX, M._RUNTIME_TAG)
    @test_throws M.Layer37ReplayRejected M._validate_runtime(changed)
end

@testset "independent successor identities reject reminted semantics" begin
    rows = Any[
        Any["1", "1", "1", 1], Any["1", "2", "2", 1],
        Any["2", "1", "2", 1], Any["2", "2", "1", 1]]
    ring_payload = M._canonical_based_ring(["1", "2"], "1", rows)
    ring = CI.mint_identity(M._BASED_RING_DOMAIN, "BR", ring_payload)
    M._validate_based_ring_identity(ring)
    @test ring["id"] ==
        "BR2-sha256-194b1a4bb1e91895d8fd02dcf1069f0bb603090cd31ae7226490557d230f7b49"
    changed_ring_payload = deepcopy(ring_payload)
    changed_ring_payload["canonical_cell_vector"] = Any[1]
    changed_ring = CI.mint_identity(
        M._BASED_RING_DOMAIN, "BR", changed_ring_payload)
    @test_throws M.Layer37ReplayRejected M._validate_based_ring_identity(
        changed_ring)

    semantic, spine = mint_f_semantic_subject(ring)
    M._validate_semantic_subject(semantic)
    resolved = Dict{String,Any}(ring["id"] => ring)
    @test M._reconstruct_semantic_subject(semantic, resolved) == spine
    changed_semantic = deepcopy(semantic)
    changed_semantic["body"]["canonical_f_orbit_signature"] = "{}"
    remint!(changed_semantic, "semantic_subject_id",
            M._SEMANTIC_PREFIX, M._SEMANTIC_TAG)
    M._validate_semantic_subject(changed_semantic)
    @test_throws M.Layer37ReplayRejected M._reconstruct_semantic_subject(
        changed_semantic, resolved)

    adapter = mint_f_adapter()
    M._validate_adapter(adapter)
    @test length(M._adapter_occurrences(
        adapter, adapter["adapter_record_id"])) == 12
    changed_adapter = deepcopy(adapter)
    changed_adapter["canonical_identity"]["payload"]["source_role"] =
        "braided_child"
    changed_identity = CI.mint_identity(
        M._ADAPTER_DOMAIN, M._ADAPTER_NAMESPACE,
        changed_adapter["canonical_identity"]["payload"])
    changed_adapter["canonical_identity"] = changed_identity
    changed_adapter["adapter_record_id"] = changed_identity["id"]
    @test_throws M.Layer37ReplayRejected M._validate_adapter(changed_adapter)

    runtime = load_candidate(
        "atlas_runtime_contract_v3_candidate.json"; text_newline=true)
    runtime_reference = reference(
        runtime["runtime_id"], M.RUNTIME_SCHEMA;
        raw=IR.canonical_stream_bytes(runtime))
    adapter_reference = reference(
        adapter["adapter_record_id"], M.ADAPTER_SCHEMA;
        raw=IR.canonical_stream_bytes(adapter))
    ring_reference = reference(
        ring["id"], M.BASED_RING_IDENTITY_SCHEMA;
        raw=IR.canonical_stream_bytes(ring))
    semantic_reference = reference(
        semantic["semantic_subject_id"], M.SEMANTIC_SUBJECT_SCHEMA;
        raw=IR.canonical_stream_bytes(semantic))
    c7 = mint_f_c7(
        runtime_reference, adapter_reference, ring_reference,
        semantic_reference, spine)
    _validated, occurrences = M._validate_overlay_artifact(
        M.C7_RESULT_SCHEMA, c7, c7["result_id"])
    @test length(occurrences) == 5
    changed_c7 = deepcopy(c7)
    changed_c7["body"]["kernel_receipt"]["solver_invoked"] = true
    remint!(changed_c7, "result_id", M._C7_PREFIX, M._C7_TAG)
    @test_throws M.Layer37ReplayRejected M._validate_c7(changed_c7)

    c7_reference = reference(
        c7["result_id"], M.C7_RESULT_SCHEMA;
        raw=IR.canonical_stream_bytes(c7))
    support = mint_f_support(
        runtime_reference, adapter_reference, c7_reference,
        ring_reference, semantic_reference)
    _validated, occurrences = M._validate_overlay_artifact(
        M.SUPPORT_SCHEMA, support, support["support_id"])
    @test length(occurrences) == 6
    changed_support = deepcopy(support)
    changed_support["body"]["complete_support_accounting"] = false
    remint!(changed_support, "support_id", M._SUPPORT_PREFIX, M._SUPPORT_TAG)
    @test_throws M.Layer37ReplayRejected M._validate_support(changed_support)

    support_reference = reference(
        support["support_id"], M.SUPPORT_SCHEMA;
        raw=IR.canonical_stream_bytes(support))
    claim = mint_f_claim(
        runtime_reference, support_reference, semantic_reference)
    _validated, occurrences = M._validate_overlay_artifact(
        M.CLAIM_SCHEMA, claim, claim["claim_id"])
    @test length(occurrences) == 5
    changed_claim = deepcopy(claim)
    changed_claim["body"]["asserted_value"] = "UNRESOLVED"
    remint!(changed_claim, "claim_id", M._CLAIM_PREFIX, M._CLAIM_TAG)
    @test_throws M.Layer37ReplayRejected M._validate_claim(changed_claim)
end

println(
    "scalar_a1_release_independent_layer37_replay_test: exact 37-profile " *
    "projection, independent identities, route-bound adapter evidence, " *
    "Runtime, reminted-mutation rejection, and explicit no-authority PASS")
