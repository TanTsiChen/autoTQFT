"""Exact full-ideal child charts for global positive-F coverage.

The fast positive-completeness route proves that every zero stratum of one
preferred gauge chart is empty.  This file implements the general fallback:
a deterministic support-rank decision tree covers every nondegenerate point by
full-rank gauge charts, while any rank-deficient residual leaf must itself be
proved empty.  Every nonempty chart is solved over the complete Pentagon ideal
localized at every associator-block determinant, and every zero-dimensional
count is independently replayed.

There are deliberately no chart, branch, time, memory, degree, or solution
caps in this mathematical layer.  An outer operational stop may interrupt the
calculation, but it cannot change the proposition or the admission threshold.
"""

const FULL_IDEAL_CHART_TREE_VERSION = "support_rank_atlas@v1"
const FULL_IDEAL_NONDEGENERACY_MODEL =
    "all_associator_block_determinants_rabinowitsch@v1"
const FULL_IDEAL_POINT_COUNT_MODEL =
    "scheme_length_plus_trace_form_distinct_points_char0@v1"

const FULL_IDEAL_DEFAULT_LEX_GROEBNER_METHOD =
    :exact_stdfglm_then_direct_lex

"""Emit one atlas observation without giving the observer control authority."""
function _full_ideal_emit_progress(progress, event::String; details...)
    progress === nothing && return nothing
    try
        progress(event, (; details...))
    catch
        nothing
    end
    nothing
end

abstract type FullIdealAtlasOutcome end

"""A replayed algebraic atlas.  The tables still require the terminal exact
fusion-category verifier and one shared Aut(N)-by-Gauge quotient."""
struct FullIdealAtlasSolved <: FullIdealAtlasOutcome
    solutions::Vector{FTable}
    origins::Vector{String}
    certificate::Dict{String,Any}
end

"""No completeness claim was obtained.  The failure is operational or marks a
genuine remaining mathematical case; it never narrows the covered variety."""
struct FullIdealAtlasUnresolved <: FullIdealAtlasOutcome
    reason::String
    evidence::Dict{String,Any}
end

_chart_rank(M, rows::Vector{Int}) =
    isempty(rows) ? 0 : Int(Nemo.rank(M[rows, :]))

"""Build the exact zero/nonzero support decision tree for a character matrix.

`initial` contains globally nonzero independent character rows.  At a node,
the first undecided row that raises their exact rational rank is branched on.
The nonzero branch adds the row to the chart basis; the zero branch records its
vanishing equation.  A full-rank leaf is a gauge chart.  If no remaining row
raises rank, the leaf is a rank-deficient residual obligation.

The construction has no search cap.  Non-increasing rows can be skipped
permanently because a row in the current span remains in every enlarged span.
"""
function _character_chart_tree(M, initial, candidate_order)
    nrows = size(M, 1)
    initial_declared = collect(Int, initial)
    initial_rows = sort!(unique(copy(initial_declared)))
    candidates = collect(Int, candidate_order)
    all(i -> 1 <= i <= nrows, initial_rows) ||
        error("initial chart row is out of range")
    all(i -> 1 <= i <= nrows, candidates) ||
        error("candidate chart row is out of range")
    length(initial_rows) == length(initial_declared) ||
        error("initial chart rows contain duplicates")
    length(candidates) == length(unique(candidates)) ||
        error("candidate chart rows contain duplicates")
    isempty(intersect(Set(initial_rows), Set(candidates))) ||
        error("initial and candidate chart rows overlap")
    initial_rank = _chart_rank(M, initial_rows)
    initial_rank == length(initial_rows) ||
        error("initial chart rows are not independent")
    full_rank = Int(Nemo.rank(M))

    states = Any[(
        active = initial_rows,
        zeros = Int[],
        decisions = Tuple{Int,Bool}[])]
    leaves = Dict{String,Any}[]
    while !isempty(states)
        state = pop!(states)
        active = state.active
        zeros = state.zeros
        decisions = state.decisions
        rank_now = _chart_rank(M, active)
        if rank_now == full_rank
            push!(leaves, Dict{String,Any}(
                "kind" => "full_rank",
                "fixed_indices" => copy(active),
                "zero_indices" => copy(zeros),
                "decision_path" => [
                    Dict{String,Any}(
                        "pivot_index" => pivot,
                        "nonzero" => nonzero)
                    for (pivot, nonzero) in decisions]))
            continue
        end

        decided = union(Set(active), Set(zeros))
        pivot = findfirst(
            i -> !(i in decided) &&
                 _chart_rank(M, sort!(vcat(copy(active), [i]))) ==
                    rank_now + 1,
            candidates)
        if pivot === nothing
            push!(leaves, Dict{String,Any}(
                "kind" => "rank_deficient",
                "fixed_indices" => copy(active),
                "zero_indices" => copy(zeros),
                "decision_path" => [
                    Dict{String,Any}(
                        "pivot_index" => row,
                        "nonzero" => nonzero)
                    for (row, nonzero) in decisions]))
            continue
        end
        row = candidates[pivot]

        # LIFO order: push the zero branch first so the preferred all-nonzero
        # chart is processed and serialized first.
        push!(states, (
            active = copy(active),
            zeros = sort!(vcat(copy(zeros), [row])),
            decisions = vcat(decisions, [(row, false)])))
        push!(states, (
            active = sort!(vcat(copy(active), [row])),
            zeros = copy(zeros),
            decisions = vcat(decisions, [(row, true)])))
    end
    for (i, leaf) in enumerate(leaves)
        leaf["leaf_id"] = "leaf-" * lpad(string(i), 6, '0')
    end
    (
        leaves = leaves,
        full_rank = full_rank,
        initial_rank = initial_rank,
        candidate_order = candidates)
end

"""Reconstruct the deterministic chart tree from a fusion ring and an optional
preferred non-M1 complement."""
function _full_ideal_chart_tree(
        keys, labels, unit, Nc; preferred_complement = Int[])
    units = m1_unit_keys(keys)
    initial = m1_gauge_fixed_keys(keys, labels, unit, Nc)
    preferred = collect(Int, preferred_complement)
    length(preferred) == length(unique(preferred)) ||
        error("preferred child-chart complement contains duplicates")
    all(i -> i in eachindex(keys), preferred) ||
        error("preferred child-chart complement index is out of range")
    all(i -> !(i in units), preferred) ||
        error("preferred child-chart complement contains an M1 row")
    candidates = vcat(
        preferred,
        [i for i in eachindex(keys)
         if !(i in units) && !(i in preferred)])
    tree = _character_chart_tree(
        _gauge_action_matrix(keys, labels, unit, Nc),
        initial, candidates)
    merge(tree, (
        initial = initial,
        preferred_complement = preferred))
end

"""The exact open-set factors not already forced to one by a chart.

Every unfixed size-one block coordinate is inverted separately.  Every
distinct larger F-block determinant is also inverted separately.  Separate
Rabinowitsch variables preserve the localized scheme without expanding a
large product.
"""
function _full_ideal_chart_conditions(
        keys, labels, unit, Nc, fixed;
        determinant_data = nothing)
    fixed_set = Set(collect(Int, fixed))
    conditions = Presolve.SP[]
    for i in sort!(collect(m1_unit_keys(keys)))
        i in fixed_set && continue
        push!(conditions, Presolve.SP(
            Presolve.SM([(i, 1)]) => one(Presolve.Q)))
    end
    m1_count = length(conditions)
    determinants = determinant_data === nothing ?
        _toric_associator_determinants(
            keys, labels, unit, Nc) :
        determinant_data
    append!(conditions, determinants.polynomials)
    (
        conditions = conditions,
        m1_count = m1_count,
        determinant_count =
            length(determinants.polynomials))
end

"""Build one complete localized chart ideal over QQ."""
function _full_ideal_chart_system(
        labels, unit, Nc, leaf; ordering::Symbol = :lex,
        determinant_data = nothing)
    keys = pentagon_keys(labels, unit, Nc)
    isempty(keys) && error("the trivial Pentagon system needs no child atlas")
    fixed = Int.(leaf["fixed_indices"])
    zeros = Int.(leaf["zero_indices"])
    condition_data =
        _full_ideal_chart_conditions(
            keys, labels, unit, Nc, fixed;
            determinant_data = determinant_data)
    original_nvars = length(keys)
    total_nvars = original_nvars + length(condition_data.conditions)
    names = vcat(
        ["x$i" for i in 1:original_nvars],
        ["z$j" for j in eachindex(condition_data.conditions)])
    R, vars = Singular.polynomial_ring(
        Singular.QQ, names; ordering = ordering)
    _, generators = _pentagon_gens(
        labels, unit, Nc, keys, fixed, vars,
        zero(R), one(R))
    append!(generators, [vars[i] for i in zeros])
    for (j, condition) in enumerate(condition_data.conditions)
        polynomial = _singular_sparse_poly(
            R, condition, total_nvars)
        push!(
            generators,
            vars[original_nvars + j] * polynomial - one(R))
    end
    (
        ring = R,
        variables = vars,
        generators = generators,
        keys = keys,
        original_nvars = original_nvars,
        total_nvars = total_nvars,
        conditions = condition_data.conditions,
        m1_count = condition_data.m1_count,
        determinant_count = condition_data.determinant_count)
end

"""Compute a lexicographic Groebner basis of one complete child-chart ideal.

`stdfglm` is an exact standard-basis/FGLM algorithm for a zero-dimensional
ideal in the same lexicographic polynomial ring.  It changes neither the
generators nor the ideal.  Positive-dimensional inputs and backend failures
fall through to the exact direct-lex standard basis, so this routing choice
cannot turn an operational miss into a mathematical result.  `:direct_lex`
is retained solely for exact differential controls and backend fallback; it
is not a scientific truncation or a user-facing search bound.

The returned basis remains untrusted until the ordinary full-ideal witness
has reduced and lifted it against every original generator and the independent
replayer has checked both ideal inclusions and Buchberger's criterion.
"""
function _full_ideal_lex_groebner(
        I; method::Symbol =
            FULL_IDEAL_DEFAULT_LEX_GROEBNER_METHOD,
        progress = nothing)
    method in (
        :exact_stdfglm_then_direct_lex,
        :direct_lex) ||
        error("unsupported full-ideal lex Groebner method: $method")
    input_count = Singular.ngens(I)
    direct_basis(stage) = progress === nothing ?
        Singular.std(I) :
        _c4_progress_std(
            I, progress, stage, input_count;
            completeness_scope = "full_ideal_child_chart")
    method == :direct_lex && return (
        basis = direct_basis("groebner_direct_lex"),
        route = :direct_lex)
    started = progress === nothing ? 0 : time_ns()
    _c4_emit_progress(
        progress, "groebner_stdfglm_start", 1,
        input_count, 0, 0;
        input_count = input_count,
        basis_engine = "stdfglm",
        completeness_scope = "full_ideal_child_chart")
    try
        basis = progress === nothing ?
            Singular.LibStandard.stdfglm(I) :
            _c4_observed_stdfglm(I, progress)
        # Singular library procedures return a plain ideal even though
        # stdfglm has computed a lexicographic Groebner basis.  Marking that
        # exact fact avoids an unnecessary recomputation by downstream
        # Singular operations; witness emission independently reduces and
        # certifies the basis before it can support a result.
        basis.isGB = true
        _c4_emit_progress(
            progress, "groebner_stdfglm_returned", 1,
            input_count, Singular.ngens(basis), 0;
            input_count = input_count,
            basis_engine = "stdfglm",
            completeness_scope = "full_ideal_child_chart",
            duration_nanoseconds = time_ns() - started)
        return (basis = basis, route = :stdfglm)
    catch err
        _c4_emit_progress(
            progress, "groebner_stdfglm_failed", 1,
            input_count, 0, 0;
            input_count = input_count,
            basis_engine = "stdfglm",
            completeness_scope = "full_ideal_child_chart",
            duration_nanoseconds = time_ns() - started,
            error_type = String(nameof(typeof(err))))
        return (
            basis = direct_basis("groebner_direct_lex_fallback"),
            route = :direct_lex_fallback)
    end
end

function _eval_presolve_at_assignment(p::Presolve.SP, values)
    total = QQBAR(0)
    for (monomial, coefficient) in p
        term = QQBAR(Nemo.QQ(coefficient))
        for (variable, exponent) in monomial
            term *= get(values, variable, QQBAR(0))^exponent
        end
        total += term
    end
    total
end

"""Check an extracted extended-ring point against the mathematical chart
premises using exact QQBar arithmetic."""
function _validate_full_ideal_chart_assignment(
        labels, unit, Nc, leaf, system, assignment)
    original = Dict{Int,Nemo.QQBarFieldElem}(
        i => get(assignment, i, QQBAR(0))
        for i in 1:system.original_nvars)
    values = [original[i] for i in 1:system.original_nvars]
    _, residues = _pentagon_gens(
        labels, unit, Nc, system.keys,
        Int.(leaf["fixed_indices"]), values,
        QQBAR(0), QQBAR(1))
    all(iszero, residues) || return false
    all(i -> iszero(original[i]), Int.(leaf["zero_indices"])) ||
        return false
    for (j, condition) in enumerate(system.conditions)
        value = _eval_presolve_at_assignment(condition, original)
        iszero(value) && return false
        inverse_value = get(
            assignment, system.original_nvars + j, QQBAR(0))
        inverse_value * value == QQBAR(1) || return false
    end
    true
end

function _full_ideal_chart_context(tree, leaf, system)
    Dict{String,Any}(
        "tree_version" => FULL_IDEAL_CHART_TREE_VERSION,
        "leaf_id" => String(leaf["leaf_id"]),
        "leaf_kind" => String(leaf["kind"]),
        "preferred_complement_indices" =>
            tree.preferred_complement,
        "fixed_indices" => Int.(leaf["fixed_indices"]),
        "zero_indices" => Int.(leaf["zero_indices"]),
        "decision_path" => leaf["decision_path"],
        "original_nvars" => system.original_nvars,
        "m1_condition_count" => system.m1_count,
        "determinant_count" => system.determinant_count,
        "nondegeneracy_model" =>
            FULL_IDEAL_NONDEGENERACY_MODEL,
        "point_count_model" =>
            FULL_IDEAL_POINT_COUNT_MODEL)
end

function _atlas_public_ref(proofdir, ref)
    Dict{String,Any}(
        "file" => joinpath(
            basename(proofdir), String(ref["file"])),
        "kind" => String(ref["kind"]),
        "sha256" => String(ref["sha256"]))
end

"""Validate the point-count semantics of one independently replayed atlas leaf.

The return value is the number of distinct extracted points that contributes
to atlas accounting.  In particular, a nonreduced leaf contributes the
trace-form rank, never its quotient scheme length.  `nothing` is fail-closed:
the caller must reject the atlas rather than guess a count.
"""
function _replayed_child_leaf_count(row, replay)
    get(replay, "replayed", false) || return nothing
    counts = try
        (
            vdim = Int(row["vdim"]),
            distinct_points =
                Int(row["distinct_points"]),
            extracted = Int(row["extracted"]))
    catch
        return nothing
    end
    counts.vdim >= 0 &&
        counts.distinct_points >= 0 &&
        counts.extracted >= 0 ||
        return nothing
    checks =
        get(replay, "checks", Dict{String,Any}())
    get(checks, "standard_monomials", -1) ==
        counts.vdim ||
        return nothing
    method = String(get(row, "point_count_method", ""))
    if method == "scheme_length_equals_extracted@v1"
        counts.vdim ==
            counts.distinct_points ==
            counts.extracted ||
            return nothing
    elseif method == "trace_form_rank_char0"
        get(checks, "trace_form_rank", -1) ==
            counts.distinct_points ||
            return nothing
        counts.distinct_points == counts.extracted ||
            return nothing
    else
        return nothing
    end
    counts.extracted
end

"""Independently replay every leaf count and the exact deterministic cover."""
function replay_full_ideal_child_atlas(
        certificate::Dict{String,Any},
        labels, unit, Nc, proofdir::String;
        progress = nothing)
    checks = Dict{String,Any}()
    out(ok) = Dict{String,Any}(
        "replayed" => ok, "checks" => checks)
    checks["binding_tree_version"] =
        get(certificate, "tree_version", "") ==
        FULL_IDEAL_CHART_TREE_VERSION
    checks["binding_nondegeneracy_model"] =
        get(certificate, "nondegeneracy_model", "") ==
        FULL_IDEAL_NONDEGENERACY_MODEL
    checks["binding_point_count_model"] =
        get(certificate, "point_count_model", "") ==
        FULL_IDEAL_POINT_COUNT_MODEL
    (checks["binding_tree_version"] &&
     checks["binding_nondegeneracy_model"] &&
     checks["binding_point_count_model"]) || return out(false)

    keys = pentagon_keys(labels, unit, Nc)
    preferred = try
        Int.(certificate["preferred_complement_indices"])
    catch
        return out(false)
    end
    tree = try
        _full_ideal_chart_tree(
            keys, labels, unit, Nc;
            preferred_complement = preferred)
    catch
        return out(false)
    end
    rows = get(certificate, "leaves", Any[])
    checks["binding_tree_ranks"] =
        Int(get(certificate, "full_gauge_rank", -1)) ==
            tree.full_rank &&
        Int(get(certificate, "m1_gauge_rank", -1)) ==
            tree.initial_rank
    checks["binding_leaf_cardinality"] =
        length(rows) == length(tree.leaves) &&
        Int(get(certificate, "n_leaves", -1)) ==
            length(tree.leaves)
    (checks["binding_tree_ranks"] &&
     checks["binding_leaf_cardinality"]) || return out(false)

    raw_count = 0
    leaf_replays = Any[]
    for (position, (expected, row)) in
            enumerate(zip(tree.leaves, rows))
        _full_ideal_emit_progress(
            progress, "atlas_replay_leaf_start";
            position = position,
            total = length(tree.leaves),
            leaf_id = String(expected["leaf_id"]),
            kind = String(expected["kind"]))
        metadata_ok =
            String(get(row, "leaf_id", "")) ==
                String(expected["leaf_id"]) &&
            String(get(row, "kind", "")) ==
                String(expected["kind"]) &&
            Int.(get(row, "fixed_indices", Int[])) ==
                Int.(expected["fixed_indices"]) &&
            Int.(get(row, "zero_indices", Int[])) ==
                Int.(expected["zero_indices"]) &&
            get(row, "decision_path", Any[]) ==
                expected["decision_path"]
        if !metadata_ok
            checks["binding_leaf_metadata"] = false
            return out(false)
        end
        ref = get(row, "witness", nothing)
        ref isa Dict || return out(false)
        path = joinpath(proofdir, basename(String(ref["file"])))
        reference_bound = try
            String(ref["kind"]) == "vdim" &&
                Witness.file_sha256(path) ==
                    String(ref["sha256"])
        catch
            false
        end
        reference_bound || return out(false)
        replay = try
            Witness.replay_pentagon(path, labels, unit, Nc; progress = progress)
        catch
            Dict{String,Any}("replayed" => false)
        end
        extracted =
            _replayed_child_leaf_count(row, replay)
        extracted === nothing && return out(false)
        row["replay"] = replay
        push!(leaf_replays, replay)
        row["kind"] == "full_rank" && (raw_count += extracted)
        row["kind"] == "rank_deficient" && extracted != 0 &&
            return out(false)
        _full_ideal_emit_progress(
            progress, "atlas_replay_leaf_returned";
            position = position,
            total = length(tree.leaves),
            leaf_id = String(expected["leaf_id"]),
            kind = String(expected["kind"]),
            extracted = extracted)
    end
    checks["binding_leaf_metadata"] = true
    checks["all_leaf_witnesses"] =
        length(leaf_replays) == length(rows)
    checks["binding_raw_count"] =
        raw_count == Int(get(certificate, "raw_extracted", -1))
    out(all(values(checks)))
end

"""Enumerate and replay the complete full-ideal positive-F atlas.

Full-rank leaves may be empty or zero-dimensional.  A nonradical
zero-dimensional quotient is counted by the characteristic-zero trace-form
rank, then matched against the independently extracted distinct exact points.
A positive-dimensional leaf, a failed trace-form replay, a failed exact
candidate check, or a nonempty rank-deficient residual leaves the entire
result unresolved.  No partial atlas is returned as global coverage.
"""
function enumerate_full_ideal_child_atlas(
        labels, unit, Nc, proofdir::String;
        preferred_complement = Int[],
        lex_groebner_method::Symbol =
            FULL_IDEAL_DEFAULT_LEX_GROEBNER_METHOD,
        progress = nothing)
    keys = pentagon_keys(labels, unit, Nc)
    isempty(keys) && return FullIdealAtlasSolved(
        FTable[FTable()], ["trivial"],
        Dict{String,Any}(
            "tree_version" => FULL_IDEAL_CHART_TREE_VERSION,
            "nondegeneracy_model" =>
                FULL_IDEAL_NONDEGENERACY_MODEL,
            "point_count_model" =>
                FULL_IDEAL_POINT_COUNT_MODEL,
            "algebra_certified" => true,
            "trivial" => true,
            "raw_extracted" => 1,
            "distinct_extracted" => 1))
    _full_ideal_emit_progress(
        progress, "tree_start";
        f_coordinate_count = length(keys),
        preferred_complement_count = length(preferred_complement))
    tree = try
        _full_ideal_chart_tree(
            keys, labels, unit, Nc;
            preferred_complement = preferred_complement)
    catch err
        return FullIdealAtlasUnresolved(
            "full-ideal chart tree construction failed",
            Dict{String,Any}(
                "stage" => "tree",
                "error_type" => String(nameof(typeof(err)))))
    end
    _full_ideal_emit_progress(
        progress, "tree_returned";
        f_coordinate_count = length(keys),
        preferred_complement_count = length(preferred_complement),
        leaf_count = length(tree.leaves),
        full_gauge_rank = tree.full_rank,
        initial_gauge_rank = tree.initial_rank)
    mkpath(proofdir)
    _full_ideal_emit_progress(
        progress, "determinants_start";
        f_coordinate_count = length(keys))
    determinant_data = try
        _toric_associator_determinants(
            keys, labels, unit, Nc)
    catch err
        return FullIdealAtlasUnresolved(
            "full-ideal associator determinants failed",
            Dict{String,Any}(
                "stage" => "determinants",
                "error_type" =>
                    String(nameof(typeof(err)))))
    end
    _full_ideal_emit_progress(
        progress, "determinants_returned";
        f_coordinate_count = length(keys),
        determinant_count = length(determinant_data.polynomials))
    rows = Dict{String,Any}[]
    all_tables = FTable[]
    origins = String[]

    for (position, leaf) in enumerate(tree.leaves)
        _full_ideal_emit_progress(
            progress, "leaf_start";
            position = position,
            total = length(tree.leaves),
            leaf_id = String(leaf["leaf_id"]),
            kind = String(leaf["kind"]))
        _full_ideal_emit_progress(
            progress, "leaf_system_start";
            position = position,
            total = length(tree.leaves),
            leaf_id = String(leaf["leaf_id"]),
            kind = String(leaf["kind"]),
            fixed_count = length(leaf["fixed_indices"]),
            zero_count = length(leaf["zero_indices"]))
        system = try
            _full_ideal_chart_system(
                labels, unit, Nc, leaf;
                ordering = :lex,
                determinant_data = determinant_data)
        catch err
            return FullIdealAtlasUnresolved(
                "full-ideal chart construction failed",
                Dict{String,Any}(
                    "stage" => "system",
                    "leaf_id" => leaf["leaf_id"],
                    "error_type" => String(nameof(typeof(err)))))
        end
        _full_ideal_emit_progress(
            progress, "leaf_system_returned";
            position = position,
            total = length(tree.leaves),
            leaf_id = String(leaf["leaf_id"]),
            kind = String(leaf["kind"]),
            variable_count = system.total_nvars,
            generator_count = length(system.generators),
            localization_condition_count = length(system.conditions))
        leaf_progress = progress === nothing ? nothing :
            (event, iteration, selected, basis_size, remaining;
             details...) -> _full_ideal_emit_progress(
                progress, "leaf_" * String(event);
                position = position,
                total = length(tree.leaves),
                leaf_id = String(leaf["leaf_id"]),
                kind = String(leaf["kind"]),
                iteration = iteration,
                selected = selected,
                basis_size = basis_size,
                remaining = remaining,
                details...)
        groebner_result = try
            _full_ideal_lex_groebner(
                Singular.Ideal(
                    system.ring, system.generators);
                method = lex_groebner_method,
                progress = leaf_progress)
        catch err
            return FullIdealAtlasUnresolved(
                "full-ideal chart Groebner solve failed",
                Dict{String,Any}(
                    "stage" => "groebner",
                    "leaf_id" => leaf["leaf_id"],
                    "error_type" => String(nameof(typeof(err)))))
        end
        G = groebner_result.basis
        _full_ideal_emit_progress(
            progress, "leaf_dimension_start";
            position = position,
            total = length(tree.leaves),
            leaf_id = String(leaf["leaf_id"]),
            kind = String(leaf["kind"]),
            basis_size = Singular.ngens(G),
            groebner_route = String(groebner_result.route))
        dimension = try
            Int(Singular.dimension(G))
        catch err
            return FullIdealAtlasUnresolved(
                "full-ideal chart dimension failed",
                Dict{String,Any}(
                    "stage" => "dimension",
                    "leaf_id" => leaf["leaf_id"],
                    "error_type" => String(nameof(typeof(err)))))
        end
        _full_ideal_emit_progress(
            progress, "leaf_dimension_returned";
            position = position,
            total = length(tree.leaves),
            leaf_id = String(leaf["leaf_id"]),
            kind = String(leaf["kind"]),
            basis_size = Singular.ngens(G),
            groebner_route = String(groebner_result.route),
            dimension = dimension)
        leaf["kind"] == "rank_deficient" && dimension != -1 &&
            return FullIdealAtlasUnresolved(
                "a rank-deficient nondegenerate residual leaf is nonempty",
                Dict{String,Any}(
                    "stage" => "rank_deficient_residual",
                    "leaf_id" => leaf["leaf_id"],
                    "dimension" => dimension))
        dimension in (-1, 0) ||
            return FullIdealAtlasUnresolved(
                "a full-rank child chart is positive-dimensional",
                Dict{String,Any}(
                    "stage" => "positive_dimension",
                    "leaf_id" => leaf["leaf_id"],
                    "dimension" => dimension))

        extracted_assignments =
            Dict{Int,Nemo.QQBarFieldElem}[]
        vdim = 0
        distinct_points = 0
        point_count_method =
            "scheme_length_equals_extracted@v1"
        if dimension == 0
            vdim = try
                Int(Singular.vdim(G))
            catch err
                return FullIdealAtlasUnresolved(
                    "full-ideal chart vdim failed",
                    Dict{String,Any}(
                        "stage" => "vdim",
                        "leaf_id" => leaf["leaf_id"],
                        "error_type" =>
                            String(nameof(typeof(err)))))
            end
            _full_ideal_emit_progress(
                progress, "leaf_root_extraction_start";
                position = position,
                total = length(tree.leaves),
                leaf_id = String(leaf["leaf_id"]),
                kind = String(leaf["kind"]),
                variable_count = system.total_nvars,
                quotient_dimension = vdim,
                route = "triangular_then_triang_fallback")
            raw = solutions_from_gb(G, system.total_nvars)
            if raw === nothing
                _full_ideal_emit_progress(
                    progress, "leaf_root_extraction_fallback_start";
                    position = position,
                    total = length(tree.leaves),
                    leaf_id = String(leaf["leaf_id"]),
                    kind = String(leaf["kind"]),
                    variable_count = system.total_nvars,
                    quotient_dimension = vdim,
                    route = "triang_lib")
                raw = solutions_via_triang(
                    G, system.total_nvars;
                    progress = leaf_progress)
                _full_ideal_emit_progress(
                    progress, "leaf_root_extraction_fallback_returned";
                    position = position,
                    total = length(tree.leaves),
                    leaf_id = String(leaf["leaf_id"]),
                    kind = String(leaf["kind"]),
                    variable_count = system.total_nvars,
                    quotient_dimension = vdim,
                    route = "triang_lib",
                    returned = raw !== nothing)
            end
            raw === nothing &&
                return FullIdealAtlasUnresolved(
                    "a zero-dimensional child chart resisted exact root extraction",
                    Dict{String,Any}(
                        "stage" => "root_extraction",
                        "leaf_id" => leaf["leaf_id"],
                        "vdim" => vdim))
            extracted_assignments =
                _dedup_assignments(raw, system.total_nvars)
            distinct_points =
                length(extracted_assignments)
            _full_ideal_emit_progress(
                progress, "leaf_root_extraction_returned";
                position = position,
                total = length(tree.leaves),
                leaf_id = String(leaf["leaf_id"]),
                kind = String(leaf["kind"]),
                variable_count = system.total_nvars,
                quotient_dimension = vdim,
                extracted = distinct_points)
            if distinct_points != vdim
                _full_ideal_emit_progress(
                    progress, "leaf_trace_form_start";
                    position = position,
                    total = length(tree.leaves),
                    leaf_id = String(leaf["leaf_id"]),
                    kind = String(leaf["kind"]),
                    quotient_dimension = vdim,
                    extracted = distinct_points)
                trace_rank = try
                    Witness.trace_form_rank_singular(
                        G; ordering = :lex,
                        progress = leaf_progress)
                catch err
                    return FullIdealAtlasUnresolved(
                        "child-chart trace-form point count failed",
                        Dict{String,Any}(
                            "stage" => "trace_form_count",
                            "leaf_id" => leaf["leaf_id"],
                            "vdim" => vdim,
                            "extracted" => distinct_points,
                            "error_type" =>
                                String(nameof(typeof(err)))))
                end
                _full_ideal_emit_progress(
                    progress, "leaf_trace_form_returned";
                    position = position,
                    total = length(tree.leaves),
                    leaf_id = String(leaf["leaf_id"]),
                    kind = String(leaf["kind"]),
                    quotient_dimension = vdim,
                    extracted = distinct_points,
                    trace_form_rank = trace_rank)
                trace_rank === nothing &&
                    return FullIdealAtlasUnresolved(
                        "child-chart trace-form point count was unavailable",
                        Dict{String,Any}(
                            "stage" => "trace_form_count",
                            "leaf_id" => leaf["leaf_id"],
                            "vdim" => vdim,
                            "extracted" =>
                                distinct_points))
                trace_rank == distinct_points ||
                    return FullIdealAtlasUnresolved(
                        "child-chart extraction does not exhaust the exact distinct points",
                        Dict{String,Any}(
                            "stage" => "distinct_point_count",
                            "leaf_id" => leaf["leaf_id"],
                            "vdim" => vdim,
                            "trace_form_rank" => trace_rank,
                            "extracted" =>
                                distinct_points))
                point_count_method =
                    "trace_form_rank_char0"
            end
            _full_ideal_emit_progress(
                progress, "leaf_exact_point_check_start";
                position = position,
                total = length(tree.leaves),
                leaf_id = String(leaf["leaf_id"]),
                kind = String(leaf["kind"]),
                point_count = distinct_points)
            all(
                assignment ->
                    _validate_full_ideal_chart_assignment(
                        labels, unit, Nc, leaf, system,
                        assignment),
                extracted_assignments) ||
                return FullIdealAtlasUnresolved(
                    "an extracted child-chart point failed exact chart equations",
                    Dict{String,Any}(
                        "stage" => "exact_point_check",
                        "leaf_id" => leaf["leaf_id"]))
            _full_ideal_emit_progress(
                progress, "leaf_exact_point_check_returned";
                position = position,
                total = length(tree.leaves),
                leaf_id = String(leaf["leaf_id"]),
                kind = String(leaf["kind"]),
                point_count = distinct_points)
        end

        chart_tables = FTable[
            Dict(
                keys[i] =>
                    get(assignment, i, QQBAR(0))
                for i in eachindex(keys))
            for assignment in extracted_assignments]
        length(_dedup_assignments(
            [Dict(
                i => table[keys[i]]
                for i in eachindex(keys))
             for table in chart_tables],
            length(keys))) == length(chart_tables) ||
            return FullIdealAtlasUnresolved(
                "extended chart points did not project injectively",
                Dict{String,Any}(
                    "stage" => "projection",
                    "leaf_id" => leaf["leaf_id"]))

        witness_path = joinpath(
            proofdir,
            replace(String(leaf["leaf_id"]), "-" => "_") *
                "_vdim.json")
        witness_ref = try
            claim = Dict{String,Any}("vdim" => vdim)
            if point_count_method ==
               "trace_form_rank_char0"
                claim["distinct_points"] =
                    distinct_points
                claim["point_count_method"] =
                    point_count_method
            end
            Witness.emit_gb(
                witness_path,
                system.ring,
                system.generators,
                claim;
                ordering = :lex,
                system = "pentagon_full_ideal_chart",
                gauge_fixed =
                    !isempty(leaf["fixed_indices"]),
                basis = G,
                context_extra =
                    _full_ideal_chart_context(
                        tree, leaf, system),
                progress = leaf_progress)
        catch err
            return FullIdealAtlasUnresolved(
                "child-chart witness emission failed",
                Dict{String,Any}(
                    "stage" => "witness_emit",
                    "leaf_id" => leaf["leaf_id"],
                    "error_type" => String(nameof(typeof(err)))))
        end
        row = Dict{String,Any}(
            "leaf_id" => String(leaf["leaf_id"]),
            "kind" => String(leaf["kind"]),
            "fixed_indices" =>
                Int.(leaf["fixed_indices"]),
            "zero_indices" =>
                Int.(leaf["zero_indices"]),
            "decision_path" => leaf["decision_path"],
            "dimension" => dimension,
            "vdim" => vdim,
            "distinct_points" => distinct_points,
            "point_count_method" =>
                point_count_method,
            "extracted" => distinct_points,
            "witness" =>
                _atlas_public_ref(
                    proofdir, witness_ref))
        push!(rows, row)
        if leaf["kind"] == "full_rank"
            append!(all_tables, chart_tables)
            append!(
                origins,
                fill(String(leaf["leaf_id"]),
                     length(chart_tables)))
        end
        _full_ideal_emit_progress(
            progress, "leaf_done";
            position = position,
            total = length(tree.leaves),
            leaf_id = String(leaf["leaf_id"]),
            kind = String(leaf["kind"]),
            groebner_route = String(groebner_result.route),
            extracted = distinct_points)
    end

    # Support-tree leaves are disjoint.  An exact duplicate across two leaves
    # would expose a cover-construction bug and therefore fails closed.
    assignments = [
        Dict(i => table[keys[i]] for i in eachindex(keys))
        for table in all_tables]
    distinct = _dedup_assignments(assignments, length(keys))
    length(distinct) == length(all_tables) ||
        return FullIdealAtlasUnresolved(
            "full-ideal chart leaves produced overlapping exact points",
            Dict{String,Any}(
                "stage" => "cover_disjointness",
                "raw" => length(all_tables),
                "distinct" => length(distinct)))

    certificate = Dict{String,Any}(
        "tree_version" => FULL_IDEAL_CHART_TREE_VERSION,
        "nondegeneracy_model" =>
            FULL_IDEAL_NONDEGENERACY_MODEL,
        "point_count_model" =>
            FULL_IDEAL_POINT_COUNT_MODEL,
        "algebra_certified" => true,
        "preferred_complement_indices" =>
            tree.preferred_complement,
        "candidate_order" => tree.candidate_order,
        "full_gauge_rank" => tree.full_rank,
        "m1_gauge_rank" => tree.initial_rank,
        "n_leaves" => length(rows),
        "n_full_rank_charts" =>
            count(row -> row["kind"] == "full_rank", rows),
        "n_rank_deficient_residuals" =>
            count(
                row -> row["kind"] == "rank_deficient",
                rows),
        "raw_extracted" => length(all_tables),
        "distinct_extracted" => length(all_tables),
        "leaves" => rows)
    # This is the sole producer-side algebra replay.  It replays every
    # hash-bound leaf witness, validates the same per-leaf count semantics,
    # writes each replay receipt into `rows`, and additionally rechecks the
    # deterministic cover and total count.  Replaying each witness immediately
    # after emission would duplicate this exact work without adding an
    # independent implementation or process boundary.  The release-facing
    # braided-result replayer still repeats the complete atlas in a fresh
    # process.
    _full_ideal_emit_progress(
        progress, "atlas_replay_start";
        leaf_count = length(rows),
        raw_extracted = length(all_tables))
    atlas_replay = replay_full_ideal_child_atlas(
        certificate, labels, unit, Nc, proofdir;
        progress = progress)
    get(atlas_replay, "replayed", false) ||
        return FullIdealAtlasUnresolved(
            "the full child-chart cover did not independently replay",
            Dict{String,Any}("stage" => "atlas_replay"))
    _full_ideal_emit_progress(
        progress, "atlas_replay_returned";
        leaf_count = length(rows),
        raw_extracted = length(all_tables),
        replayed = true)
    certificate["replay"] = atlas_replay
    FullIdealAtlasSolved(
        all_tables, origins, certificate)
end

const FULL_IDEAL_ATLAS_R4_ROUTE =
    "full_ideal_atlas_preferred_chart"
const FULL_IDEAL_ATLAS_R4_METHOD =
    "replayed determinant-nondegenerate preferred full-ideal chart count"

"""Project the preferred main-chart leaf of a replayed full atlas to R4.

The atlas processes the all-nonzero branch first.  Its first full-rank leaf
therefore fixes the same M1 rows and preferred non-M1 gauge complement used by
the proposer, while localizing every associator-block determinant required of
a fusion category.  Reusing that already replayed leaf preserves a precise
determinant-open main-chart completeness certificate without independently
rebuilding the solver's larger algebraic main slice.  The two ideals are not
asserted to be equal.

This is only a local, determinant-nondegenerate chart statement.  Global F
coverage continues to rest on the complete atlas replay, terminal verification
of every extracted point, and the exact Aut(N)-by-Gauge quotient.
"""
function full_ideal_atlas_preferred_r4(
        atlas::FullIdealAtlasSolved)
    certificate = atlas.certificate
    get(certificate, "algebra_certified", false) ||
        error("cannot derive R4 from an uncertified full-ideal atlas")
    atlas_replay = get(certificate, "replay", nothing)
    atlas_replay isa Dict &&
        get(atlas_replay, "replayed", false) ||
        error("cannot derive R4 from an unreplayed full-ideal atlas")
    rows = get(certificate, "leaves", Any[])
    preferred = [
        row for row in rows
        if String(get(row, "kind", "")) == "full_rank" &&
           isempty(get(row, "zero_indices", Any[])) &&
           all(
               decision -> get(decision, "nonzero", false) === true,
               get(row, "decision_path", Any[]))]
    length(preferred) == 1 ||
        error("full-ideal atlas lacks one unique preferred main chart")
    row = only(preferred)
    String(get(row, "leaf_id", "")) == "leaf-000001" ||
        error("preferred full-ideal atlas chart is not the first leaf")
    decisions = get(row, "decision_path", Any[])
    decision_pivots = Int[
        Int(decision["pivot_index"])
        for decision in decisions]
    decision_pivots == Int.(get(
        certificate, "preferred_complement_indices", Int[])) ||
        error("preferred full-ideal atlas chart does not use its declared complement")
    length(get(row, "fixed_indices", Any[])) ==
        Int(get(certificate, "full_gauge_rank", -1)) ||
        error("preferred full-ideal atlas chart does not fix the full gauge rank")
    length(decision_pivots) ==
        Int(get(certificate, "full_gauge_rank", -1)) -
        Int(get(certificate, "m1_gauge_rank", -1)) ||
        error("preferred full-ideal atlas complement has the wrong rank")
    replay = get(row, "replay", nothing)
    _replayed_child_leaf_count(row, replay) === nothing &&
        error("preferred full-ideal atlas chart lacks an exact point-count replay")

    result = Dict{String,Any}(
        "scope" => "main_gauge_slice",
        "route" => FULL_IDEAL_ATLAS_R4_ROUTE,
        "atlas_leaf_id" => String(row["leaf_id"]),
        "dim" => Int(row["dimension"]),
        "vdim" => Int(row["vdim"]),
        "extracted" => Int(row["extracted"]),
        "certified" => true,
        "method" => FULL_IDEAL_ATLAS_R4_METHOD,
        "trust" => "witnessed",
        "witness" => row["witness"],
        "replay" => replay)
    if String(row["point_count_method"]) ==
       "trace_form_rank_char0"
        result["vdim_radical"] =
            Int(row["distinct_points"])
    end
    result
end

"""Bind a replayed algebraic atlas to terminal exact-verifier accounting.

Every atlas point lies on the determinant-nonzero open set, so a negative
terminal verdict is a contradiction between the algebraic reconstruction and
the category checker, not an ignorable extra point.  Coverage is admitted only
when every extracted point is proved and the manifest cardinality agrees.
"""
function certify_full_ideal_child_atlas(
        atlas::FullIdealAtlasSolved,
        terminal_verifier::Dict{String,Any})
    scope = "all_nondegenerate_gauge_orbits"
    local_only(reason) = Dict{String,Any}(
        "scope" => scope,
        "certified" => false,
        "route" => "main_slice_only",
        "reason" => reason)
    total = Int(get(terminal_verifier, "total", -1))
    proved = Int(get(terminal_verifier, "proved", -1))
    disproved = Int(get(terminal_verifier, "disproved", -1))
    unresolved = Int(get(terminal_verifier, "unresolved", -1))
    (total >= 0 && proved >= 0 && disproved >= 0 &&
     unresolved >= 0 &&
     total == proved + disproved + unresolved) ||
        return local_only(
            "invalid terminal-verifier accounting for the child atlas")
    total == length(atlas.solutions) ||
        return local_only(
            "the child-atlas count is not bound to the verifier manifest")
    unresolved == 0 ||
        return local_only(
            "at least one child-atlas point lacks a terminal exact-verifier verdict")
    disproved == 0 && proved == total ||
        return local_only(
            "a determinant-nonzero child-atlas point failed the exact category checker")
    get(atlas.certificate, "algebra_certified", false) ||
        return local_only(
            "the full-ideal child atlas lacks replayed algebraic coverage")
    get(
        get(
            atlas.certificate, "replay",
            Dict{String,Any}()),
        "replayed",
        get(atlas.certificate, "trivial", false)) ||
        return local_only(
            "the full-ideal child atlas did not independently replay")
    if get(atlas.certificate, "trivial", false)
        total == 1 ||
            return local_only(
                "the trivial child atlas is not bound to one exact table")
        return Dict{String,Any}(
            "scope" => scope,
            "certified" => true,
            "route" => "trivial",
            "reason" =>
                "the unique trivial associator covers the unique gauge orbit")
    end
    origins = [
        Dict{String,Any}(
            "k" => i, "leaf_id" => atlas.origins[i])
        for i in eachindex(atlas.origins)]
    certificate = deepcopy(atlas.certificate)
    certificate["solution_origins"] = origins
    Dict{String,Any}(
        "scope" => scope,
        "certified" => true,
        "route" => "full_ideal_child_chart_atlas",
        "reason" =>
            "the replayed full-ideal chart tree covers every nondegenerate gauge orbit",
        "atlas" => certificate)
end
