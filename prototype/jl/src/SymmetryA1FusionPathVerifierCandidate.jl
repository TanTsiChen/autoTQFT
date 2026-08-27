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
    "d839ab89832fccbc7da98030f8f587161d04aea30299c1ab830cbc2cae8981e4"
const SCHEDULER_QUALIFICATION_ID =
    "symmetry-a1-fusion-path-scheduler-qualification-sha256:" *
    "9cf5f3f92efcc7a31ead4fc0b2ebf105d55273fac950c217554557787328220e"
const SCHEDULER_QUALIFICATION_SHA256 =
    "b459e9d583219c81f8f34dae5b6fda6129f5829a820c521154d0e609593d7225"
const QUALIFIED_LEVELS = Tuple(5:14)
const PATH_PENTAGON_ROW_COUNTS = (
    13_328,
    42_048,
    117_072,
    294_525,
    681_472,
    1_470_040,
    2_987_920,
    5_770_583,
    10_661_600,
    18_948_608,
)
const PATH_HEXAGON_ROW_COUNTS = (
    784,
    1_680,
    3_312,
    6_105,
    10_648,
    17_732,
    28_392,
    43_953,
    66_080,
    96_832,
)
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

function _verify_fusion_category_path_loaded(
        loaded, level::Int; progress = nothing)
    preparation_progress = Verify._start_equation_progress(
        progress, "PATH_FUSION_PREPARATION", () -> 4)
    metadata_error = Verify._scalar_metadata_gate(loaded)
    if metadata_error !== nothing
        Verify._fail_equation_progress!(
            preparation_progress, ("scalar-metadata",))
        return metadata_error
    end
    Verify._advance_equation_progress!(
        preparation_progress, ("scalar-metadata",))
    a1_error = _exact_a1_domain_gate(loaded, level)
    if a1_error !== nothing
        Verify._fail_equation_progress!(
            preparation_progress, ("a1-domain",))
        return a1_error
    end
    Verify._advance_equation_progress!(
        preparation_progress, ("a1-domain",))

    labels, unit, Nd, Ftab, _ = loaded.data
    certified = Verify._certify_scalar_based_ring_loaded(loaded)
    if certified.object === nothing
        Verify._fail_equation_progress!(
            preparation_progress, ("based-ring",))
        return certified.verdict
    end
    Verify._advance_equation_progress!(
        preparation_progress, ("based-ring",))
    if any(n > 1 for n in values(Nd))
        Verify._fail_equation_progress!(
            preparation_progress, ("scalar-multiplicity",))
        return (
            :UNSUPPORTED,
            "scalar checker does not support fusion multiplicity N>1")
    end

    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    FK, allowed, Z, O = Verify.fk_closure(labels, unit, Nc, Ftab)
    Verify._advance_equation_progress!(
        preparation_progress, ("fusion-closure",))
    Verify._finish_equation_progress!(preparation_progress)

    # Preserve the dense verifier's compact-table validation exactly.
    nonunit = [x for x in labels if x != unit]
    table_progress = Verify._start_equation_progress(
        progress, "PATH_F_TABLE_CLOSURE",
        () -> length(Ftab) +
            length(nonunit)^3 * length(labels)^3)
    for (key, value) in Ftab
        a, b, c, d, e, f = key
        if !all(x in labels for x in key)
            Verify._fail_equation_progress!(table_progress, key)
            return (:INPUT_INVALID,
                    "F-symbol key $(join(key, '|')) contains a label outside the basis")
        end
        expected = !allowed(a, b, c, d, e, f) ? Z :
                   a == unit ? ((e == b && f == d) ? O : Z) :
                   b == unit ? ((e == a && f == c) ? O : Z) :
                   c == unit ? ((e == d && f == b) ? O : Z) : nothing
        if expected !== nothing && value != expected
            Verify._fail_equation_progress!(table_progress, key)
            return (:INPUT_INVALID,
                    "redundant F-symbol $(join(key, '|')) contradicts its canonical value")
        end
        Verify._advance_equation_progress!(table_progress, key)
    end
    for a in nonunit, b in nonunit, c in nonunit,
        d in labels, e in labels, f in labels
        coordinate = (a, b, c, d, e, f)
        if allowed(a, b, c, d, e, f) && !haskey(Ftab, coordinate)
            Verify._fail_equation_progress!(table_progress, coordinate)
            return (
                :INPUT_INCOMPLETE,
                "missing F-symbol ($a|$b|$c|$d|$e|$f)")
        end
        Verify._advance_equation_progress!(table_progress, coordinate)
    end
    Verify._finish_equation_progress!(table_progress)

    rigidity_progress = Verify._start_equation_progress(
        progress, "PATH_RIGIDITY", () -> length(nonunit))
    for a in labels
        a == unit && continue
        duals = [b for b in labels if Nc(a, b, unit)]
        if length(duals) != 1
            Verify._fail_equation_progress!(rigidity_progress, (a,))
            return (:DISPROVED,
                    "rigidity: $a does not have a unique simple dual")
        end
        if iszero(FK(a, only(duals), a, a, unit, unit))
            Verify._fail_equation_progress!(rigidity_progress, (a,))
            return (:DISPROVED, "rigidity: zero F-bubble for $a")
        end
        Verify._advance_equation_progress!(rigidity_progress, (a,))
    end
    Verify._finish_equation_progress!(rigidity_progress)

    associator_progress = Verify._start_equation_progress(
        progress, "PATH_ASSOCIATOR_INVERTIBILITY",
        () -> length(labels)^4)
    for a in labels, b in labels, c in labels, d in labels
        es = [e for e in labels if Nc(a, b, e) && Nc(e, c, d)]
        fs = [f for f in labels if Nc(b, c, f) && Nc(a, f, d)]
        if !(isempty(es) || length(es) != length(fs))
            Mx = matrix(
                Verify.QQBAR,
                [FK(a, b, c, d, e, f) for e in es, f in fs])
            if iszero(det(Mx))
                Verify._fail_equation_progress!(
                    associator_progress, (a, b, c, d))
                return (
                    :DISPROVED,
                    "associator not invertible: [F^{$a,$b,$c}_$d] singular")
            end
        end
        Verify._advance_equation_progress!(
            associator_progress, (a, b, c, d))
    end
    Verify._finish_equation_progress!(associator_progress)

    pentagon_progress = Verify._start_equation_progress(
        progress, "PATH_PENTAGON",
        () -> PATH_PENTAGON_ROW_COUNTS[level - 4])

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
                    if !iszero(lhs - rhs)
                        pentagon_progress === nothing ||
                            Verify._fail_equation_progress!(
                                pentagon_progress,
                                (a, b, c, d, e, f, g, k, l))
                        return (
                            :DISPROVED,
                            "pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l)")
                    end
                    pentagon_progress === nothing ||
                        Verify._advance_equation_progress!(
                            pentagon_progress,
                            (a, b, c, d, e, f, g, k, l))
                end
            end
        end
    end
    Verify._finish_equation_progress!(pentagon_progress)
    (:PROVED, "all pentagon equations hold")
end

function _verify_braided_after_fusion_path_loaded(
        loaded, level::Int; progress = nothing)
    labels, unit, Nd, Ftab, Rtab = loaded.data
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    braided_preparation_progress = Verify._start_equation_progress(
        progress, "PATH_BRAIDED_PREPARATION", () -> 1)
    FK, _, Z, O = Verify.fk_closure(labels, unit, Nc, Ftab)
    Verify._advance_equation_progress!(
        braided_preparation_progress, ("fusion-closure",))
    Verify._finish_equation_progress!(braided_preparation_progress)

    # The added hexagon support constraints use this commutativity fact, so it
    # deliberately remains ahead of every scheduled hexagon row.
    commutativity_progress = Verify._start_equation_progress(
        progress, "PATH_BRAIDED_COMMUTATIVITY",
        () -> length(labels)^3)
    for a in labels, b in labels, c in labels
        if get(Nd, (a, b, c), 0) != get(Nd, (b, a, c), 0)
            Verify._fail_equation_progress!(
                commutativity_progress, (a, b, c))
            return (:DISPROVED,
                    "braided commutativity: N[$a,$b,$c]=$(get(Nd,(a,b,c),0)) != " *
                    "N[$b,$a,$c]=$(get(Nd,(b,a,c),0))")
        end
        Verify._advance_equation_progress!(
            commutativity_progress, (a, b, c))
    end
    Verify._finish_equation_progress!(commutativity_progress)
    R(a, b, c) = !Nc(a, b, c) ? Z :
                 (a == unit || b == unit) ? O :
                 get(Rtab, (a, b, c), Z)

    nonunit = [x for x in labels if x != unit]
    # This is a call-local arithmetic cache, populated only after each exact
    # nonzero check below.  It is neither persisted nor accepted as input.
    Rinvtab = Dict{NTuple{3,String},typeof(O)}()
    r_table_progress = Verify._start_equation_progress(
        progress, "PATH_R_TABLE_INVERTIBILITY",
        () -> length(Rtab) + length(nonunit)^2 * length(labels))
    for (key, value) in Rtab
        a, b, c = key
        if !all(x in labels for x in key)
            Verify._fail_equation_progress!(r_table_progress, key)
            return (:INPUT_INVALID,
                    "R-symbol key $(join(key, '|')) contains a label outside the basis")
        end
        expected = !Nc(a, b, c) ? Z :
                   (a == unit || b == unit) ? O : nothing
        if expected !== nothing && value != expected
            Verify._fail_equation_progress!(r_table_progress, key)
            return (:INPUT_INVALID,
                    "redundant R-symbol $(join(key, '|')) contradicts its canonical value")
        end
        Verify._advance_equation_progress!(r_table_progress, key)
    end
    for a in nonunit, b in nonunit, c in labels
        coordinate = (a, b, c)
        if Nc(a, b, c)
            if !haskey(Rtab, coordinate)
                Verify._fail_equation_progress!(
                    r_table_progress, coordinate)
                return (:INPUT_INCOMPLETE, "missing R-symbol ($a|$b|$c)")
            end
            if iszero(Rtab[coordinate])
                Verify._fail_equation_progress!(
                    r_table_progress, coordinate)
                return (:DISPROVED, "degenerate R-symbol ($a|$b|$c)")
            end
            Rinvtab[coordinate] = O / Rtab[coordinate]
        end
        Verify._advance_equation_progress!(r_table_progress, coordinate)
    end
    Verify._finish_equation_progress!(r_table_progress)
    Rinv(a, b, c) = !Nc(a, b, c) ? Z :
                    (a == unit || b == unit) ? O :
                    Rinvtab[(a, b, c)]

    hexagon_progress = Verify._start_equation_progress(
        progress, "PATH_HEXAGON",
        () -> 2 * PATH_HEXAGON_ROW_COUNTS[level - 4])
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
            if !iszero(lhs1 - rhs1)
                hexagon_progress === nothing ||
                    Verify._fail_equation_progress!(
                        hexagon_progress, (a, b, c, d, e, g);
                        orientation = "hexR")
                return (:DISPROVED,
                        "hexR ($a,$b,$c,$d,$e,$g)")
            end
            hexagon_progress === nothing ||
                Verify._advance_equation_progress!(
                    hexagon_progress, (a, b, c, d, e, g);
                    orientation = "hexR")
            if !iszero(lhs2 - rhs2)
                hexagon_progress === nothing ||
                    Verify._fail_equation_progress!(
                        hexagon_progress, (a, b, c, d, e, g);
                        orientation = "hexRinv")
                return (:DISPROVED,
                        "hexRinv ($a,$b,$c,$d,$e,$g)")
            end
            hexagon_progress === nothing ||
                Verify._advance_equation_progress!(
                    hexagon_progress, (a, b, c, d, e, g);
                    orientation = "hexRinv")
        end
    end
    Verify._finish_equation_progress!(hexagon_progress)
    (:PROVED, "both hexagon equations hold")
end

function _verify_closed_a1_path_loaded(
        loaded, level::Int; progress = nothing)
    fusion = _verify_fusion_category_path_loaded(
        loaded, level; progress = progress)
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
        _verify_braided_after_fusion_path_loaded(
            loaded, level; progress = progress) : nothing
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

function verify_closed_a1_path_candidate(
        path, level::Int; progress = nothing)
    input_progress = Verify._start_equation_progress(
        progress, "PATH_INPUT_LOAD", () -> 1)
    _verify_source_gate()
    loaded, input_error = Verify._safe_load(
        input_path -> Verify._load_scalar_spec_envelope(
            input_path; progress = progress),
        path)
    if input_error !== nothing
        Verify._fail_equation_progress!(input_progress, ("input",))
        return (
            scope = "single_exact_scalar_presentation",
            fusion = input_error,
            braided = nothing,
            classification = nothing,
        )
    end
    Verify._advance_equation_progress!(input_progress, ("input",))
    Verify._finish_equation_progress!(input_progress)
    _verify_closed_a1_path_loaded(
        loaded, level; progress = progress)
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
function differential_closed_a1_path_candidate(
        path, level::Int;
        dense_progress = nothing, path_progress = nothing)
    _verify_source_gate()
    dense_started_ns = time_ns()
    dense = Verify.verify_closed_scalar_object(
        path; progress = dense_progress)
    dense_elapsed_ns = time_ns() - dense_started_ns
    println(
        stderr,
        "AUTOTQFT_ORDERED_NONISOLATED_DENSE_ELAPSED_NS ",
        dense_elapsed_ns)
    flush(stderr)
    candidate_started_ns = time_ns()
    candidate = verify_closed_a1_path_candidate(
        path, level; progress = path_progress)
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
