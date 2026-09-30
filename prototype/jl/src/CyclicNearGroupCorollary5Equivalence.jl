"""Exact source-invariant equivalence for cyclic near-group `G+|G|` systems.

This kernel applies only after both exact invariant artifacts have replayed the
Evans--Gannon equations (3.2)--(3.4).  Corollary 1 supplies completeness of the
numerical invariants up to gauge and group automorphism; the specialised normal
form and equivalence statement in Corollary 5 reduce that comparison to `c`,
the pairing, `a`, and `b`.
For `G = Z_n`, every automorphism is multiplication by one unit modulo `n`, so
the decision is a finite exact enumeration and never invokes a continuous
matrix-gauge solver.

This is independent source mathematics, not a second pair-result protocol.
Decoded-value witnesses and canonical orbits do not by themselves bind a
complete F presentation or positive category proof. The ordinary Python
identity owner binds original proofs and selected partitions.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1#corollary-5
"""
module CyclicNearGroupCorollary5Equivalence

using SHA

using ..CyclicNearGroupInvariantArtifact
using ..CyclicNearGroupInvariantTarget
using ..SpecIO

export matching_source_automorphisms,
       canonical_exact_invariant_orbit

const RULESET =
    "evans-gannon-corollary5-cyclic-automorphism-orbit@v1"
const Target = CyclicNearGroupInvariantTarget

"""Canonicalize the complete finite Corollary-5 orbit of one exact input.

The source equations are checked completely before orbit enumeration. This
normal form classifies the cyclic n'=n C*-source tuples of Corollary 5, not an
unrelated F presentation. A category consumer must separately bind complete F
construction and a positive qualified verifier receipt. Compare the returned
canonical tuple itself when deduplicating; its digest is only an index.
The optional coefficient arithmetic is passed to the complete source checker;
it does not change the orbit or reuse a previous validation result.
"""
function canonical_exact_invariant_orbit(
        document; progress=nothing, coefficient_arithmetic=:qqbar)
    validated = CyclicNearGroupInvariantArtifact.validate_exact_invariant_artifact(
        document; progress=progress, coefficient_arithmetic=coefficient_arithmetic)
    body = validated.document["body"]
    order = validated.invariants.order
    multipliers = Target.cyclic_automorphism_multipliers(order)
    # Canonical exact literals were reopened above. Reordering their whole
    # values needs no algebraic serialization or source-equation replay for
    # each automorphism. The pairing parameter determines every matrix entry.
    members = Dict{String,Dict{String,Any}}()
    for multiplier in multipliers
        indices = Target.cyclic_automorphism_indices(order, multiplier) .+ 1
        member = Dict{String,Any}(
            "normal_form" => RULESET,
            "family" => body["family"],
            "equation_profile" => body["equation_profile"],
            "order" => order,
            "multiplicity" => order,
            "pairing_parameter" => Int(mod(
                BigInt(body["pairing_parameter"]) * multiplier * multiplier, order)),
            "c" => deepcopy(body["c"]),
            "a" => deepcopy(body["a"][indices]),
            "b" => deepcopy(body["b"][indices]),
        )
        members[SpecIO.canonical_json(member)] = member
    end
    canonical = minimum(keys(members))
    (
        canonical_tuple = members[canonical],
        canonical_sha256 = bytes2hex(SHA.sha256(canonical)),
        automorphism_denominator = length(multipliers),
        orbit_size = length(members),
    )
end

"""Return every multiplier phi with right = left pulled back along phi.

This checks decoded exact values, independently of canonical tuple ordering.
Both complete cyclic source systems are checked first. Identical mathematical
inputs are allowed; source record identity and ordering do not define this
question. Source/backend errors propagate without becoming a negative result.
No result envelope, saved verdict or category-equivalence receipt is emitted.
"""
function matching_source_automorphisms(first_document, second_document;
        progress=nothing, coefficient_arithmetic=:qqbar)
    validated = [CyclicNearGroupInvariantArtifact.validate_exact_invariant_artifact(
        document; progress=progress, coefficient_arithmetic=coefficient_arithmetic)
        for document in (first_document, second_document)]
    all(row -> row.document["body"]["family"] == "cyclic_near_group_n_equals_order",
        validated) || throw(ArgumentError("source comparison requires cyclic groups"))
    left, right = (row.invariants for row in validated)
    left.order == right.order ||
        throw(ArgumentError("source comparison requires one group order"))
    matches = Int[]
    for multiplier in Target.cyclic_automorphism_multipliers(left.order)
        indices = Target.cyclic_automorphism_indices(left.order, multiplier) .+ 1
        if left.c == right.c && left.pairing[indices, indices] == right.pairing &&
                left.a[indices] == right.a && left.b[indices] == right.b
            push!(matches, multiplier)
        end
    end
    matches
end

end
