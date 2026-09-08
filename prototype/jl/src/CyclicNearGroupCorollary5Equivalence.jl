"""Exact source-invariant equivalence for cyclic near-group `G+|G|` systems.

This kernel applies only after both exact invariant artifacts have replayed the
Evans--Gannon equations (3.2)--(3.4).  Corollary 1 supplies completeness of the
numerical invariants up to gauge and group automorphism; the specialised normal
form and equivalence statement in Corollary 5 reduce that comparison to `c`,
the pairing, `a`, and `b`.
For `G = Z_n`, every automorphism is multiplication by one unit modulo `n`, so
the decision is a finite exact enumeration and never invokes a continuous
matrix-gauge solver.

The returned object is a theorem-kernel result only.  It does not by itself
bind a compiled F presentation, a positive category-verification receipt, a
selected inventory, a category-v2 disposition, or any lifecycle authority.

scientific-ref:Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1#corollary-5
"""
module CyclicNearGroupCorollary5Equivalence

using SHA

using ..CyclicNearGroupInvariantArtifact
using ..CyclicNearGroupInvariantTarget
using ..Verify

export SCHEMA,
       decide_exact_invariant_pair,
       validate_exact_invariant_pair_result,
       canonical_exact_invariant_orbit

const SCHEMA =
    "cyclic-near-group-corollary5-equivalence@v1-candidate"
const RULESET =
    "evans-gannon-corollary5-cyclic-automorphism-orbit@v1"
const THEOREM =
    "Evans_Gannon_neargroup_cuntz@arxiv_1208_1500v1#corollary-5"
const ID_PREFIX =
    "cyclic-near-group-corollary5-equivalence-sha256-"
const _DOMAIN = Vector{UInt8}(codeunits(
    "autoTQFT\0cyclic-near-group-corollary5-equivalence@v1\0"))
const _FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
    "category_validity_authority",
    "category_identity_authority",
    "global_quotient_authority",
    "census_authority",
    "external_comparison_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)
const Target = CyclicNearGroupInvariantTarget

struct Corollary5EquivalenceRejected <: Exception
    message::String
end
Base.showerror(io::IO, error::Corollary5EquivalenceRejected) =
    print(io, "cyclic near-group Corollary-5 equivalence: ", error.message)

reject(message) = throw(Corollary5EquivalenceRejected(String(message)))

_canonical_bytes(value) = Vector{UInt8}(codeunits(Verify.SpecIO.canonical_json(value)))

function _result_id(body)
    ID_PREFIX * bytes2hex(SHA.sha256(vcat(_DOMAIN, _canonical_bytes(body))))
end

_false_authorities() =
    Dict{String,Any}(field => false for field in _FALSE_AUTHORITIES)

function _pairing_parameter_matches(left_body, right_body, multiplier, order)
    if order == 1
        return left_body["pairing_parameter"] == 0 &&
               right_body["pairing_parameter"] == 0
    end
    right_body["pairing_parameter"] == Int(mod(
        BigInt(left_body["pairing_parameter"]) * multiplier * multiplier,
        order))
end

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
        members[Verify.SpecIO.canonical_json(member)] = member
    end
    canonical = minimum(keys(members))
    (
        canonical_tuple = members[canonical],
        canonical_sha256 = bytes2hex(SHA.sha256(canonical)),
        automorphism_denominator = length(multipliers),
        orbit_size = length(members),
    )
end

function _automorphism_row(
        left, right, left_body, right_body, multiplier, order, c_equal)
    object_map = Target.cyclic_automorphism_indices(order, multiplier)
    pairing_equal = all(
        right.pairing[g + 1, h + 1] ==
            left.pairing[object_map[g + 1] + 1,
                         object_map[h + 1] + 1]
        for g in 0:(order - 1), h in 0:(order - 1))
    a_equal = all(
        right.a[x + 1] == left.a[object_map[x + 1] + 1]
        for x in 0:(order - 1))
    b_equal = all(
        right.b[x + 1] == left.b[object_map[x + 1] + 1]
        for x in 0:(order - 1))
    parameter_equal = _pairing_parameter_matches(
        left_body, right_body, multiplier, order)
    tuple_equal =
        c_equal && parameter_equal && pairing_equal && a_equal && b_equal
    Dict{String,Any}(
        "automorphism_multiplier" => multiplier,
        "object_map" => object_map,
        "c_equal" => c_equal,
        "pairing_parameter_equal" => parameter_equal,
        "pairing_all_entries_equal" => pairing_equal,
        "a_all_entries_equal" => a_equal,
        "b_all_entries_equal" => b_equal,
        "corollary5_tuple_equal" => tuple_equal,
    )
end

function _canonical_validated_pair(first_document, second_document)
    first = try
        CyclicNearGroupInvariantArtifact.validate_exact_invariant_artifact(
            first_document)
    catch error
        error isa InterruptException && rethrow()
        reject("first exact invariant artifact did not validate: " *
               sprint(showerror, error))
    end
    second = try
        CyclicNearGroupInvariantArtifact.validate_exact_invariant_artifact(
            second_document)
    catch error
        error isa InterruptException && rethrow()
        reject("second exact invariant artifact did not validate: " *
               sprint(showerror, error))
    end
    first.document["artifact_id"] != second.document["artifact_id"] ||
        reject("equivalence pair repeats one exact invariant artifact")
    ordered = sort([first, second]; by=row -> row.document["artifact_id"])
    left, right = ordered
    left.invariants.order == right.invariants.order ||
        reject("Corollary-5 pair must use one cyclic group order")
    left.invariants.multiplicity == left.invariants.order &&
        right.invariants.multiplicity == right.invariants.order ||
        reject("Corollary-5 pair left the n-prime-equals-order profile")
    left, right
end

function _decision_body(first_document, second_document)
    left, right = _canonical_validated_pair(first_document, second_document)
    left_body = left.document["body"]
    right_body = right.document["body"]
    order = left.invariants.order
    multipliers = Target.cyclic_automorphism_multipliers(order)
    c_equal = left.invariants.c == right.invariants.c
    rows = [
        _automorphism_row(
            left.invariants, right.invariants, left_body, right_body,
            multiplier, order, c_equal)
        for multiplier in multipliers]
    matches = [
        row for row in rows if row["corollary5_tuple_equal"] === true]
    outcome = isempty(matches) ? "DISTINCT" : "EQUIVALENT"
    proof_kind = isempty(matches) ?
        "EXACT_EVANS_GANNON_COROLLARY5_AUTOMORPHISM_ORBIT_EXHAUSTION" :
        "EXACT_EVANS_GANNON_COROLLARY5_AUTOMORPHISM_ORBIT_MATCH"
    witness = isempty(matches) ? nothing :
        matches[1]["automorphism_multiplier"]
    Dict{String,Any}(
        "ruleset" => RULESET,
        "theorem" => THEOREM,
        "source_artifact_ids" => [
            left.document["artifact_id"], right.document["artifact_id"]],
        "family" => left_body["family"],
        "equation_profile" => left_body["equation_profile"],
        "cyclic_group_order" => order,
        "fusion_multiplicity" => left.invariants.multiplicity,
        "theorem_hypotheses" => Dict{String,Any}(
            "both_exact_invariant_artifacts_validated" => true,
            "both_equation_3_2_through_3_4_systems_replayed" => true,
            "both_profiles_have_multiplicity_equal_to_group_order" => true,
            "group_is_cyclic" => true,
            "cyclic_group_second_cohomology_hypothesis_satisfied" => true,
        ),
        "automorphism_group_model" => "units-modulo-cyclic-order",
        "automorphism_denominator" => length(multipliers),
        "automorphism_multipliers" => multipliers,
        "automorphism_rows" => rows,
        "all_automorphisms_exhausted" => true,
        "matching_automorphism_count" => length(matches),
        "selected_witness_multiplier" => witness,
        "outcome" => outcome,
        "proof_kind" => proof_kind,
        "scope" =>
            "source_exact_invariant_pair_only_no_compiled_f_or_category_v2_authority",
        "authorities" => _false_authorities(),
    )
end

"""Decide one validated cyclic near-group invariant pair exactly."""
function decide_exact_invariant_pair(first_document, second_document)
    body = _decision_body(first_document, second_document)
    Dict{String,Any}(
        "schema" => SCHEMA,
        "result_id" => _result_id(body),
        "body" => body,
    )
end

"""Replay a result from both complete exact invariant artifacts."""
function validate_exact_invariant_pair_result(
        result, first_document, second_document)
    result isa AbstractDict || reject("result must be an object")
    Set(keys(result)) == Set(["schema", "result_id", "body"]) ||
        reject("result field set changed")
    result["schema"] == SCHEMA || reject("result schema changed")
    expected_body = _decision_body(first_document, second_document)
    result["body"] == expected_body ||
        reject("result differs from exact Corollary-5 replay")
    result["result_id"] == _result_id(expected_body) ||
        reject("result identity changed")
    result
end

end
