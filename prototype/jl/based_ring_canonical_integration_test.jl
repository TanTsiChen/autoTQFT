#!/usr/bin/env julia

include(joinpath(@__DIR__, "src", "BasedRingCanonicalSAT.jl"))
include(joinpath(@__DIR__, "src", "BasedRingCanonicalIntegration.jl"))
using .BasedRingCanonicalSAT
using .BasedRingCanonicalIntegration

function expect_rejected(action)
    try
        action()
    catch
        return
    end
    error("invalid canonical integration behavior was accepted")
end

z3_rows = Any[
    ["1", "1", "1", 1],
    ["1", "a", "a", 1],
    ["1", "b", "b", 1],
    ["a", "1", "a", 1],
    ["b", "1", "b", 1],
    ["a", "a", "b", 1],
    ["a", "b", "1", 1],
    ["b", "a", "1", 1],
    ["b", "b", "a", 1],
]
problem = prepare_problem(["1", "a", "b"], "1", z3_rows)
minimizers = [Int[1, 2, 3], Int[1, 3, 2]]
candidate = cell_vector(problem, minimizers[1])
payload = canonical_payload(
    problem, candidate, minimizers[2], minimizers)

context = normalized_context(
    problem, candidate, minimizers;
    canonical_payload = payload)
context["selector"] == "legacy-exhaustive-primary@v1" ||
    error("legacy primary selector changed")
context["canonical_to_source_labels"] == ["1", "a", "b"] ||
    error("legacy primary does not reproduce exhaustive order")
context["canonical_label_image_permutations"] == [
    ["1", "2", "3"], ["1", "3", "2"]] ||
    error("complete canonical automorphism action changed")

# The evidence-local primary may be either minimizer; normalized context is
# independent of that choice because it is reconstructed from the full set.
for primary in minimizers
    canonical_payload(problem, candidate, primary, minimizers) == payload ||
        error("canonical payload depends on evidence-local primary")
end

# The complete list itself must remain canonical, so reordered input is
# rejected rather than allowing producer order to control normalization.
expect_rejected(() -> normalized_context(
    problem, candidate, reverse(minimizers);
    canonical_payload = payload))

expect_rejected(() -> normalized_context(
    problem, candidate, minimizers[1:1];
    canonical_payload = payload))

# The proposal-only Spine adapter consumes the normalized token without
# repeating either factorial sweep and must reproduce both current F and joint
# F/R orbit signatures byte-for-byte.
include(joinpath(@__DIR__, "src", "Spine.jl"))
using .Spine
include(joinpath(
    @__DIR__, "src", "BasedRingCanonicalSpineAdapter.jl"))
using .BasedRingCanonicalSpineAdapter
import Nemo

Q = Nemo.QQBarField()
z3_labels = ["1", "a", "b"]
z3_exponent = Dict("1" => 0, "a" => 1, "b" => 2)
z3_label(value) = z3_labels[mod(value, 3) + 1]
z3_F = Dict{NTuple{6,String},Nemo.QQBarFieldElem}()
for a in z3_labels[2:end], b in z3_labels[2:end], c in z3_labels[2:end]
    e = z3_label(z3_exponent[a] + z3_exponent[b])
    f = z3_label(z3_exponent[b] + z3_exponent[c])
    d = z3_label(
        z3_exponent[a] + z3_exponent[b] + z3_exponent[c])
    z3_F[(a, b, c, d, e, f)] = Q(1)
end
zeta3 = Nemo.root_of_unity(Q, 3)
z3_R = Dict{NTuple{3,String},Nemo.QQBarFieldElem}()
for a in z3_labels[2:end], b in z3_labels[2:end]
    c = z3_label(z3_exponent[a] + z3_exponent[b])
    z3_R[(a, b, c)] =
        zeta3^(z3_exponent[a] * z3_exponent[b])
end

exhaustive_context = Spine._canonical_orbit_context(
    z3_labels, "1", z3_rows)
normalized_spine_context =
    BasedRingCanonicalSpineAdapter.canonical_orbit_context_from_normalized(
        z3_labels,
        "1",
        z3_rows,
        payload,
        context["canonical_to_source_labels"],
        context["canonical_label_image_permutations"],
    )
keys(normalized_spine_context) == keys(exhaustive_context) ||
    error("normalized Spine context has drifted from the identity owner")
for field in keys(exhaustive_context)
    getproperty(normalized_spine_context, field) ==
        getproperty(exhaustive_context, field) ||
        error("normalized Spine context changed field $field")
end
normalized_spine_context.f_bases !== exhaustive_context.f_bases &&
    normalized_spine_context.joint_bases !== exhaustive_context.joint_bases ||
    error("independent exact-N operations share mutable kernel tables")
normalized_spine_context.canonical_to_source ==
    exhaustive_context.canonical_to_source ||
    error("normalized Spine pullback differs from exhaustive context")
Set(Tuple(sort(collect(automorphism); by = first))
    for automorphism in normalized_spine_context.automorphisms) ==
Set(Tuple(sort(collect(automorphism); by = first))
    for automorphism in exhaustive_context.automorphisms) ||
    error("normalized Spine Aut(N) differs from exhaustive context")
Spine._canonical_f_orbit_signature(z3_F, normalized_spine_context) ==
    Spine._canonical_f_orbit_signature(z3_F, exhaustive_context) ||
    error("normalized and exhaustive F signatures differ")
Spine._canonical_joint_fr_orbit_signature(
    z3_F, z3_R, normalized_spine_context) ==
    Spine._canonical_joint_fr_orbit_signature(
        z3_F, z3_R, exhaustive_context) ||
    error("normalized and exhaustive joint F/R signatures differ")
Spine._canonical_f_orbit_signature_v2(z3_F, normalized_spine_context) ==
    Spine._canonical_f_orbit_signature_v2(z3_F, exhaustive_context) ||
    error("normalized and exhaustive canonical-lattice F signatures differ")
Spine._canonical_joint_fr_orbit_signature_v2(
    z3_F, z3_R, normalized_spine_context) ==
    Spine._canonical_joint_fr_orbit_signature_v2(
        z3_F, z3_R, exhaustive_context) ||
    error(
        "normalized and exhaustive canonical-lattice joint F/R signatures differ")

expect_rejected(() ->
    BasedRingCanonicalSpineAdapter.canonical_orbit_context_from_normalized(
        z3_labels,
        "1",
        z3_rows,
        payload,
        context["canonical_to_source_labels"],
        context["canonical_label_image_permutations"][1:1],
    ))
expect_rejected(() ->
    BasedRingCanonicalSpineAdapter.canonical_orbit_context_from_normalized(
        z3_labels,
        "1",
        z3_rows,
        payload,
        ["1", "b", "a"],
        context["canonical_label_image_permutations"],
    ))

println("based-ring canonical integration independent Julia tests: PASS")
