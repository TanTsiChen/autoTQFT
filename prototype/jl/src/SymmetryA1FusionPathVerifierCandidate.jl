"""Unactivated exact A1 fusion-path verifier candidate.

This module is deliberately disjoint from `Verify.jl`.  It retains the
scalar verifier's validation, rigidity, invertibility, verdict, traversal,
and failure-message contracts while omitting only rows and summands proved to
be structural zeros by the frozen A1 scheduler qualification.  The public
differential entry point still invokes the dense verifier independently.

This is a performance candidate, not a released verifier.  It cannot mint a
scientific, construction, equivalence, admission, or release capability.
"""
module SymmetryA1FusionPathVerifierCandidate

using Nemo
using SHA
using ..Verify

export candidate_contract,
       verify_closed_a1_path_candidate,
       differential_closed_a1_path_candidate

const RESULT_SCHEMA =
    "symmetry-a1-fusion-path-verifier-differential@v1-candidate"
const VERIFY_SOURCE_SHA256 =
    "343cbdc2c5faedf758b2a174756ad6cb238a5af18b6291c2f62ceb1f7ff82ba6"
const SCHEDULER_QUALIFICATION_ID =
    "symmetry-a1-fusion-path-scheduler-qualification-sha256:" *
    "a27ad1d878a2a38015508f372724ed8e304a5e37e9b17071a2dc0e4a4ca2496d"
const SCHEDULER_QUALIFICATION_SHA256 =
    "8d452452ccf607332a32dba421b812b9012e0d0b0c156c42ca198745272cadf6"
const QUALIFIED_LEVELS = Tuple(5:14)
const CANDIDATE_ACTIVATED = false
const VERIFY_PATH = joinpath(@__DIR__, "Verify.jl")
const SCHEDULER_QUALIFICATION_PATH = normpath(joinpath(
    @__DIR__, "..", "..", "campaigns",
    "symmetry_a1_fusion_path_scheduler_qualification_v1.json"))

const AUTHORITY_BOUNDARIES = (
    production_verifier_change_authority = false,
    construction_execution_authority = false,
    local_validity_authority = false,
    category_identity_authority = false,
    category_equivalence_authority = false,
    external_database_comparison_authority = false,
    novelty_authority = false,
    admission_authority = false,
    release_authority = false,
    product_authority = false,
)

candidate_contract() = (
    schema = RESULT_SCHEMA,
    candidate_activated = CANDIDATE_ACTIVATED,
    exact_a1_levels = QUALIFIED_LEVELS,
    verify_source_sha256 = VERIFY_SOURCE_SHA256,
    scheduler_qualification_id = SCHEDULER_QUALIFICATION_ID,
    scheduler_qualification_sha256 = SCHEDULER_QUALIFICATION_SHA256,
    dense_traversal_order_preserved = true,
    first_failure_coordinate_and_message_preserved = true,
    sample_or_cap_used = false,
    timeout_used = false,
    authority_boundaries = AUTHORITY_BOUNDARIES,
)

function _verify_source_gate()
    bytes2hex(sha256(read(VERIFY_PATH))) == VERIFY_SOURCE_SHA256 ||
        error("dense Verify.jl differs from the scheduler-qualified source")
    bytes2hex(sha256(read(SCHEDULER_QUALIFICATION_PATH))) ==
        SCHEDULER_QUALIFICATION_SHA256 ||
        error("A1 scheduler qualification differs from its frozen artifact")
    nothing
end

function _a1_fuses(level::Int, left::Int, right::Int, target::Int)
    lower = abs(left - right)
    upper = min(left + right, 2 * level - left - right)
    lower <= target <= upper && iseven(target - lower)
end

function _exact_a1_domain_gate(loaded, level::Int)
    level in QUALIFIED_LEVELS ||
        return (:UNSUPPORTED,
                "fusion-path candidate is qualified only for A1 levels 5 through 14")
    labels, unit, Nd, _, _ = loaded.data
    expected_labels = string.(0:level)
    labels == expected_labels ||
        return (:UNSUPPORTED,
                "fusion-path candidate requires canonical ordered A1 labels 0 through $level")
    unit == "0" ||
        return (:UNSUPPORTED,
                "fusion-path candidate requires canonical A1 unit label 0")
    for left in 0:level, right in 0:level, target in 0:level
        expected = _a1_fuses(level, left, right, target) ? 1 : 0
        actual = get(
            Nd,
            (string(left), string(right), string(target)),
            0)
        actual == expected ||
            return (:UNSUPPORTED,
                    "fusion-path candidate requires the complete exact A1 level-$level fusion rule")
    end
    nothing
end

function _verify_fusion_category_path_loaded(loaded, level::Int)
    metadata_error = Verify._scalar_metadata_gate(loaded)
    metadata_error === nothing || return metadata_error
    a1_error = _exact_a1_domain_gate(loaded, level)
    a1_error === nothing || return a1_error

    labels, unit, Nd, Ftab, _ = loaded.data
    certified = Verify._certify_scalar_based_ring_loaded(loaded)
    certified.object === nothing && return certified.verdict
    any(n > 1 for n in values(Nd)) &&
        return (:UNSUPPORTED,
                "scalar checker does not support fusion multiplicity N>1")

    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, allowed, Z, O = Verify.fk_closure(labels, unit, Nc, Ftab)

    # Preserve the dense verifier's compact-table validation exactly.
    for (key, value) in Ftab
        a, b, c, d, e, f = key
        all(x in labels for x in key) ||
            return (:INPUT_INVALID,
                    "F-symbol key $(join(key, '|')) contains a label outside the basis")
        expected = !allowed(a, b, c, d, e, f) ? Z :
                   a == unit ? ((e == b && f == d) ? O : Z) :
                   b == unit ? ((e == a && f == c) ? O : Z) :
                   c == unit ? ((e == d && f == b) ? O : Z) : nothing
        expected === nothing && continue
        value == expected ||
            return (:INPUT_INVALID,
                    "redundant F-symbol $(join(key, '|')) contradicts its canonical value")
    end
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in nonunit,
        d in labels, e in labels, f in labels
        allowed(a, b, c, d, e, f) || continue
        haskey(Ftab, (a, b, c, d, e, f)) ||
            return (:INPUT_INCOMPLETE,
                    "missing F-symbol ($a|$b|$c|$d|$e|$f)")
    end

    for a in labels
        a == unit && continue
        duals = [b for b in labels if Nc(a, b, unit)]
        length(duals) == 1 ||
            return (:DISPROVED,
                    "rigidity: $a does not have a unique simple dual")
        iszero(FK(a, only(duals), a, a, unit, unit)) &&
            return (:DISPROVED, "rigidity: zero F-bubble for $a")
    end

    for a in labels, b in labels, c in labels, d in labels
        es = [e for e in labels if Nc(a, b, e) && Nc(e, c, d)]
        fs = [f for f in labels if Nc(b, c, f) && Nc(a, f, d)]
        (isempty(es) || length(es) != length(fs)) && continue
        Mx = matrix(
            Verify.QQBAR,
            [FK(a, b, c, d, e, f) for e in es, f in fs])
        iszero(det(Mx)) &&
            return (:DISPROVED,
                    "associator not invertible: [F^{$a,$b,$c}_$d] singular")
    end

    # This remains the dense lexicographic traversal with qualified structural
    # zeros removed.  Every retained row and retained h term keeps its original
    # relative order and exact failure coordinate.
    for a in labels, b in labels, c in labels,
        d in labels, e in labels, f in labels
        Nc(a, b, f) || continue
        for g in labels
            (Nc(g, d, e) && Nc(f, c, g)) || continue
            for k in labels
                Nc(a, k, e) || continue
                for l in labels
                    (Nc(c, d, l) && Nc(b, l, k)) || continue
                    lhs = FK(f, c, d, e, g, l) *
                          FK(a, b, l, e, f, k)
                    rhs = Z
                    for h in labels
                        (Nc(b, c, h) && Nc(a, h, g) && Nc(h, d, k)) ||
                            continue
                        rhs += FK(a, b, c, g, f, h) *
                               FK(a, h, d, e, g, k) *
                               FK(b, c, d, k, h, l)
                    end
                    iszero(lhs - rhs) ||
                        return (:DISPROVED,
                                "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l)")
                end
            end
        end
    end
    (:PROVED, "all pentagon equations hold")
end

function _verify_braided_after_fusion_path_loaded(loaded)
    labels, unit, Nd, Ftab, Rtab = loaded.data
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, _, Z, O = Verify.fk_closure(labels, unit, Nc, Ftab)

    # The added hexagon support constraints use this commutativity fact, so it
    # deliberately remains ahead of every scheduled hexagon row.
    for a in labels, b in labels, c in labels
        get(Nd, (a, b, c), 0) == get(Nd, (b, a, c), 0) ||
            return (:DISPROVED,
                    "braided commutativity: N[$a,$b,$c]=$(get(Nd,(a,b,c),0)) != " *
                    "N[$b,$a,$c]=$(get(Nd,(b,a,c),0))")
    end
    R(a, b, c) = !Nc(a, b, c) ? Z :
                 (a == unit || b == unit) ? O :
                 get(Rtab, (a, b, c), Z)
    Rinv(a, b, c) = (value = R(a, b, c);
                     iszero(value) ? Z : O / value)

    for (key, value) in Rtab
        a, b, c = key
        all(x in labels for x in key) ||
            return (:INPUT_INVALID,
                    "R-symbol key $(join(key, '|')) contains a label outside the basis")
        expected = !Nc(a, b, c) ? Z :
                   (a == unit || b == unit) ? O : nothing
        expected === nothing && continue
        value == expected ||
            return (:INPUT_INVALID,
                    "redundant R-symbol $(join(key, '|')) contradicts its canonical value")
    end
    nonunit = [x for x in labels if x != unit]
    for a in nonunit, b in nonunit, c in labels
        Nc(a, b, c) || continue
        haskey(Rtab, (a, b, c)) ||
            return (:INPUT_INCOMPLETE, "missing R-symbol ($a|$b|$c)")
        iszero(Rtab[(a, b, c)]) &&
            return (:DISPROVED, "degenerate R-symbol ($a|$b|$c)")
    end

    for a in labels, b in labels, c in labels, d in labels, e in labels
        (Nc(e, b, d) && Nc(a, c, e)) || continue
        for g in labels
            (Nc(a, g, d) && Nc(c, b, g)) || continue
            F0 = FK(a, c, b, d, e, g)
            lhs1 = R(c, a, e) * F0 * R(c, b, g)
            lhs2 = Rinv(a, c, e) * F0 * Rinv(b, c, g)
            rhs1 = Z
            rhs2 = Z
            for f in labels
                (Nc(a, b, f) && Nc(f, c, d)) || continue
                fac = FK(c, a, b, d, e, f) *
                      FK(a, b, c, d, f, g)
                iszero(fac) && continue
                rhs1 += fac * R(c, f, d)
                rhs2 += fac * Rinv(f, c, d)
            end
            iszero(lhs1 - rhs1) ||
                return (:DISPROVED,
                        "hexR ($a,$b,$c,$d,$e,$g)")
            iszero(lhs2 - rhs2) ||
                return (:DISPROVED,
                        "hexRinv ($a,$b,$c,$d,$e,$g)")
        end
    end
    (:PROVED, "both hexagon equations hold")
end

function _verify_closed_a1_path_loaded(loaded, level::Int)
    fusion = _verify_fusion_category_path_loaded(loaded, level)
    fusion[1] == :PROVED || return (
        scope = "single_exact_scalar_presentation",
        fusion = fusion,
        braided = nothing,
        classification = nothing,
    )

    labels, unit, _, _, Rtab = loaded.data
    has_nonunit = any(label != unit for label in labels)
    braided_applicable = !(isempty(Rtab) && has_nonunit)
    braided = braided_applicable ?
        _verify_braided_after_fusion_path_loaded(loaded) : nothing
    braided !== nothing && braided[1] != :PROVED && return (
        scope = "single_exact_scalar_presentation",
        fusion = fusion,
        braided = braided,
        classification = nothing,
    )

    (
        scope = "single_exact_scalar_presentation",
        fusion = fusion,
        braided = braided,
        classification = Verify._classify_modular_after_lower_loaded(loaded),
    )
end

function verify_closed_a1_path_candidate(path, level::Int)
    _verify_source_gate()
    loaded, input_error =
        Verify._safe_load(Verify._load_scalar_spec_envelope, path)
    input_error === nothing || return (
        scope = "single_exact_scalar_presentation",
        fusion = input_error,
        braided = nothing,
        classification = nothing,
    )
    _verify_closed_a1_path_loaded(loaded, level)
end

function _verdict_summary(verdict)
    verdict === nothing && return nothing
    Dict(
        "status" => string(verdict[1]),
        "message" => string(verdict[2]),
    )
end

function _verification_summary(verification)
    Dict(
        "scope" => verification.scope,
        "fusion" => _verdict_summary(verification.fusion),
        "braided" => _verdict_summary(verification.braided),
        "classification" => _verdict_summary(verification.classification),
    )
end

function _first_equation_failure(verification)
    for (rung, verdict) in (
            ("fusion", verification.fusion),
            ("braided", verification.braided))
        verdict === nothing && continue
        verdict[1] == :PROVED && continue
        return Dict(
            "rung" => rung,
            "status" => string(verdict[1]),
            "message" => string(verdict[2]),
        )
    end
    nothing
end

"""Run one dense and one path-scheduled verifier invocation independently."""
function differential_closed_a1_path_candidate(path, level::Int)
    _verify_source_gate()
    dense_started_ns = time_ns()
    dense = Verify.verify_closed_scalar_object(path)
    dense_elapsed_ns = time_ns() - dense_started_ns
    println(
        stderr,
        "AUTOTQFT_ORDERED_NONISOLATED_DENSE_ELAPSED_NS ",
        dense_elapsed_ns)
    flush(stderr)
    candidate_started_ns = time_ns()
    candidate = verify_closed_a1_path_candidate(path, level)
    candidate_elapsed_ns = time_ns() - candidate_started_ns
    println(
        stderr,
        "AUTOTQFT_ORDERED_NONISOLATED_PATH_ELAPSED_NS ",
        candidate_elapsed_ns)
    flush(stderr)
    dense_failure = _first_equation_failure(dense)
    candidate_failure = _first_equation_failure(candidate)
    exact_equal = dense == candidate

    Dict{String,Any}(
        "schema" => RESULT_SCHEMA,
        "level" => level,
        "candidate_activated" => CANDIDATE_ACTIVATED,
        "verify_source_sha256" => VERIFY_SOURCE_SHA256,
        "scheduler_qualification_id" => SCHEDULER_QUALIFICATION_ID,
        "scheduler_qualification_sha256" =>
            SCHEDULER_QUALIFICATION_SHA256,
        "dense_full_verifier_invocation_count" => 1,
        "path_candidate_invocation_count" => 1,
        "dense_and_path_verdicts_exactly_equal" => exact_equal,
        "first_failure_coordinate_and_message_equal" =>
            dense_failure == candidate_failure,
        "dense_first_equation_failure" => dense_failure,
        "path_first_equation_failure" => candidate_failure,
        "dense" => _verification_summary(dense),
        "path_candidate" => _verification_summary(candidate),
        "full_pentagon_equation_set_semantics" => true,
        "both_full_hexagon_equation_sets_semantics" => true,
        "preserves_dense_label_traversal_order" => true,
        "sample_or_cap_used" => false,
        "timeout_used" => false,
        "authority_boundaries" => Dict(
            string(key) => value for (key, value) in pairs(AUTHORITY_BOUNDARIES)),
    )
end

end # module
