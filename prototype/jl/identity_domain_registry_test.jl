#!/usr/bin/env julia

# Independent Julia replay of the proposal-only ADR 0023 domain registry.
include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "IdentityDomainRegistry.jl"))
using .CanonicalIdentity
using .IdentityDomainRegistry
import SHA

const EXPECTED_SHA256 =
    "59630fd7729056299c6cf48e0031178b" *
    "5c5a1212344720b841e708db63d67439"

const EXPECTED = Dict(
    (
        "based_ring",
        "based-ring-canonical-key@v1",
        "unit-duality-layout-lexmin@v1",
    ) => (
        "autotqft.based-ring@isomorphism-v1",
        "BR",
    ),
    (
        "categorical_refinement_child",
        "balanced-refinement-child-key@v1",
        "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1",
    ) => (
        "autotqft.refinement.child.balanced@equivalence-v1-joint-fr-parent-stabilizer",
        "CH",
    ),
    (
        "categorical_refinement_child",
        "pivotal-refinement-child-key@v1",
        "equivalence@v1-parent-stabilizer@v1",
    ) => (
        "autotqft.refinement.child.pivotal@equivalence-v1-parent-stabilizer",
        "CH",
    ),
    (
        "categorical_spine",
        "spine-canonical-key@v3",
        "autotqft-rules@0.2",
    ) => (
        "autotqft.spine.nocat@autotqft-rules-0.2",
        "SP",
    ),
    (
        "categorical_spine",
        "spine-canonical-key@v3",
        "equivalence@v1",
    ) => (
        "autotqft.spine.f@equivalence-v1",
        "SP",
    ),
    (
        "categorical_spine",
        "spine-canonical-key@v3",
        "equivalence@v1-joint-fr-gauge@2",
    ) => (
        "autotqft.spine.r@equivalence-v1-joint-fr-gauge-2",
        "SP",
    ),
    (
        "evidence_validity_event",
        "kb-evidence-validity-event-body@v3",
        "exact-event-body-equality@v3",
    ) => (
        "autotqft.kb.evidence-validity-event@v3-exact-subject-envelope",
        "EV",
    ),
    (
        "migration_root_scan",
        "migration-root-scan-body@v1",
        "complete-file-classification-and-exact-item-scan@v1",
    ) => (
        "autotqft.migration.root-scan@v1",
        "MRS",
    ),
    (
        "migration_surface_registry",
        "migration-surface-registry-body@v1",
        "exact-surface-and-scanner-registry@v1",
    ) => (
        "autotqft.migration.surface-registry@v1",
        "MSR",
    ),
    (
        "migration_universe_item",
        "migration-universe-item-body@v1",
        "exact-scanner-item-content@v1",
    ) => (
        "autotqft.migration.universe-item@v1",
        "MUI",
    ),
    (
        "migration_universe_manifest",
        "migration-universe-manifest-body@v1",
        "all-root-exact-snapshot-and-scan@v1",
    ) => (
        "autotqft.migration.universe-manifest@v1",
        "MUM",
    ),
    (
        "realization_correspondence_edge",
        "realization-correspondence-edge-body@v1",
        "exact-evidence-bound-edge@v1",
    ) => (
        "autotqft.edge.realization-correspondence@v1",
        "RC",
    ),
    (
        "refinement_completeness_artifact",
        "scalar-refinement-completeness-body@v1",
        "exact-refinement-completeness-body@v1",
    ) => (
        "autotqft.refinement.completeness.scalar@v1",
        "RF",
    ),
    (
        "refinement_lineage_edge",
        "balanced-induced-pivotal-lineage-edge-body@v1",
        "exact-parent-child-bound-lineage@v1",
    ) => (
        "autotqft.refinement.lineage.balanced-to-pivotal@v1",
        "LI",
    ),
    (
        "spine_membership_edge",
        "spine-membership-edge-body@v1",
        "exact-evidence-bound-edge@v1",
    ) => (
        "autotqft.edge.spine-membership@v1",
        "MB",
    ),
    (
        "spine_origin_edge",
        "spine-origin-edge-body@v1",
        "validated-origin-edge@v1",
    ) => (
        "autotqft.edge.spine-origin@v1",
        "OR",
    ),
    (
        "spine_provenance_edge",
        "spine-provenance-edge-body@v1",
        "exact-evidence-bound-edge@v1",
    ) => (
        "autotqft.edge.spine-provenance@v1",
        "PV",
    ),
    (
        "spine_record_revision",
        "spine-record-body@v1",
        "normalized-immutable-edge-assembly@v1",
    ) => (
        "autotqft.record.spine@normalized-edges-v1",
        "SR",
    ),
    (
        "spine_relation_edge",
        "spine-relation-edge-body@v1",
        "exact-evidence-bound-edge@v1",
    ) => (
        "autotqft.edge.spine-relation@v1",
        "RL",
    ),
)

function rejects(f, message)
    try
        f()
    catch exception
        occursin(message, sprint(showerror, exception)) ||
            rethrow()
        return true
    end
    false
end

function load_raw(raw; expected_sha256 = nothing, require_released = false)
    mktempdir() do directory
        path = joinpath(directory, "registry.json")
        write(path, raw)
        IdentityDomainRegistry.load_registry(
            path;
            expected_sha256 = expected_sha256,
            require_released = require_released)
    end
end

path = normpath(joinpath(
    @__DIR__, "..", "identity_domain_registry_proposal.json"))
raw = read(path)
registry = IdentityDomainRegistry.load_registry(
    path; expected_sha256 = EXPECTED_SHA256)
@assert IdentityDomainRegistry.registry_sha256(registry) ==
    EXPECTED_SHA256
@assert bytes2hex(SHA.sha256(raw)) == EXPECTED_SHA256
@assert raw ==
    IdentityDomainRegistry.registry_file_bytes(registry)

for (profile, expected) in EXPECTED
    entry = IdentityDomainRegistry.resolve_profile(
        registry;
        object_kind = profile[1],
        identity_profile = profile[2],
        equivalence_ruleset = profile[3])
    @assert (entry["domain"], entry["namespace"]) == expected
end

based_ring_profile = (
    object_kind = "based_ring",
    identity_profile = "based-ring-canonical-key@v1",
    equivalence_ruleset = "unit-duality-layout-lexmin@v1",
    canonicalizer = CanonicalIdentity.CANONICALIZER,
)
payload = Dict{String,Any}(
    "schema" => "based-ring-canonical-key@v1",
    "control" => Any[BigInt(1), "exact"],
)
identity = IdentityDomainRegistry.mint_registered_identity(
    registry,
    based_ring_profile,
    payload;
    expected_registry_sha256 = EXPECTED_SHA256)
@assert identity["domain"] ==
    EXPECTED[(
        "based_ring",
        "based-ring-canonical-key@v1",
        "unit-duality-layout-lexmin@v1",
    )][1]
@assert identity["namespace"] == "BR"
@assert IdentityDomainRegistry.validate_registered_identity(
    registry,
    based_ring_profile,
    identity;
    expected_registry_sha256 = EXPECTED_SHA256) === identity

@assert rejects(
    () -> IdentityDomainRegistry.resolve_profile(
        registry;
        object_kind = "based_ring",
        identity_profile = "caller-selected-profile",
        equivalence_ruleset =
            "unit-duality-layout-lexmin@v1"),
    "does not resolve exactly once")
arbitrary = CanonicalIdentity.mint_identity(
    "autotqft.caller-selected-domain@v1",
    "BR",
    payload)
@assert rejects(
    () -> IdentityDomainRegistry.validate_registered_identity(
        registry, based_ring_profile, arbitrary),
    "domain mismatch")
changed_in_memory = deepcopy(registry)
changed_in_memory["entries"][1]["namespace"] = "ZZ"
@assert rejects(
    () -> IdentityDomainRegistry.mint_registered_identity(
        changed_in_memory,
        based_ring_profile,
        payload;
        expected_registry_sha256 = EXPECTED_SHA256),
    "in-memory identity-domain registry differs")
@assert rejects(
    () -> IdentityDomainRegistry.load_registry(
        path;
        expected_sha256 = EXPECTED_SHA256,
        require_released = true),
    "no product authority")
@assert rejects(
    () -> IdentityDomainRegistry.load_registry(
        path; expected_sha256 = repeat("0", 64)),
    "bound digest")
@assert rejects(
    () -> load_raw(vcat(UInt8(' '), raw)),
    "not canonical exact JSON line")
@assert rejects(
    () -> load_raw(raw[1:(end - 1)]),
    "not canonical exact JSON line")
@assert rejects(
    () -> load_raw(Vector{UInt8}(codeunits(
        "{\"activation\":\"proposal-only\"," *
        "\"activation\":\"released\"}\n"))),
    "duplicate JSON key")

unordered = deepcopy(registry)
unordered["entries"][1], unordered["entries"][2] =
    unordered["entries"][2], unordered["entries"][1]
@assert rejects(
    () -> load_raw(vcat(
        CanonicalIdentity.canonical_bytes(unordered),
        UInt8('\n'))),
    "duplicated or unordered")

duplicate_domain = deepcopy(registry)
duplicate_domain["entries"][end]["domain"] =
    duplicate_domain["entries"][1]["domain"]
@assert rejects(
    () -> load_raw(vcat(
        CanonicalIdentity.canonical_bytes(duplicate_domain),
        UInt8('\n'))),
    "multiple scientific profiles")

duplicate_profile = deepcopy(registry)
duplicate = deepcopy(duplicate_profile["entries"][1])
duplicate["domain"] = "autotqft.duplicate-profile-control@v1"
insert!(duplicate_profile["entries"], 2, duplicate)
@assert rejects(
    () -> load_raw(vcat(
        CanonicalIdentity.canonical_bytes(duplicate_profile),
        UInt8('\n'))),
    "duplicated or unordered")

println(
    "IDENTITY DOMAIN REGISTRY TEST PASS: ",
    length(EXPECTED),
    " content-bound proposal profiles")
