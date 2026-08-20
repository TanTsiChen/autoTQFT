#!/usr/bin/env julia

# Independent structural and content-address replay of the flat current
# candidate.  This path has no numbered Python predecessor dependency.
include(joinpath(@__DIR__, "src", "CanonicalIdentity.jl"))
include(joinpath(@__DIR__, "src", "IdentityDomainRegistry.jl"))
using .CanonicalIdentity
using .IdentityDomainRegistry
import SHA

const EXPECTED_SHA256 =
    "696021679b18967047b9a53cefe379a0df094558882462cd79bc3ef7f7dd41d7"
const EXPECTED_VERSION =
    "autotqft-identity-domains@current-candidate-1"
const EXPECTED_COUNT = 125

function rejects(f)
    try
        f()
    catch
        return true
    end
    false
end

path = normpath(joinpath(
    @__DIR__, "..", "identity_domain_registry_current_candidate.json"))
raw = read(path)
registry = IdentityDomainRegistry.load_registry(
    path; expected_sha256 = EXPECTED_SHA256)
@assert SHA.bytes2hex(SHA.sha256(raw)) == EXPECTED_SHA256
@assert raw == IdentityDomainRegistry.registry_file_bytes(registry)
@assert registry["registry_version"] == EXPECTED_VERSION
@assert registry["activation"] == "proposal-only"
@assert length(registry["entries"]) == EXPECTED_COUNT

base = IdentityDomainRegistry.resolve_profile(
    registry;
    object_kind = "based_ring",
    identity_profile = "based-ring-canonical-key@v1",
    equivalence_ruleset = "unit-duality-layout-lexmin@v1",
    expected_registry_sha256 = EXPECTED_SHA256)
@assert (base["namespace"], base["domain"]) ==
    ("BR", "autotqft.based-ring@isomorphism-v1")
latest = IdentityDomainRegistry.resolve_profile(
    registry;
    object_kind =
        "scientific_category_release_membership_proposal_origin_support",
    identity_profile =
        "scientific-category-release-membership-proposal-origin-support-body@v1",
    equivalence_ruleset =
        "exact-route-selected-proposal-origin-set-body-equality@v1",
    expected_registry_sha256 = EXPECTED_SHA256)
@assert (latest["namespace"], latest["domain"]) == (
    "ROS",
    "autotqft.category.release-membership-proposal-origin-support@candidate-v1")

missing = deepcopy(registry)
pop!(missing["entries"])
@assert IdentityDomainRegistry.validate_registry(missing) === missing
@assert rejects(() ->
    IdentityDomainRegistry.validate_registry_binding(missing, EXPECTED_SHA256))
duplicate = deepcopy(registry)
push!(duplicate["entries"], deepcopy(last(duplicate["entries"])))
@assert rejects(() -> IdentityDomainRegistry.validate_registry(duplicate))
@assert rejects(() ->
    IdentityDomainRegistry.validate_registry(registry; require_released = true))

println(
    "identity_domain_registry_current_candidate_test.jl: independently " *
    "validated the exact 125-entry flat artifact, base/latest resolution, " *
    "binding mutation rejection, duplicate rejection, and proposal-only " *
    "authority boundary")
