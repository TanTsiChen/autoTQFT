# Exact toric reduction for multiplicity-free pentagon systems.
#
# This file is included inside module Solve after the generic presolve and
# all-M1 localization helpers.  It contains no database writer and assigns no
# scientific verdict by itself.  Its branch result becomes proof evidence only
# after Witness reconstructs the full pentagon system from N, validates the
# presolve trace, rebuilds every associator determinant, and repeats this exact
# analysis.

const TORIC_SNF_TRANSFORM_LIMIT = 4096
const TORIC_MAX_BRANCH_VARIABLES = 12

"""Canonical exact signature modulo a nonzero rational scalar."""
function _toric_generator_signature(p::Presolve.SP)
    terms = sort!(collect(p); by = t -> t[1])
    isempty(terms) && return ()
    c0 = terms[1][2]
    Tuple((Tuple(m), c / c0) for (m, c) in terms)
end

"""Remove a common monomial supported on known units and normalize the scalar."""
function _toric_strip_unit_content(p::Presolve.SP, units::Set{Int})
    terms = sort!(collect(p); by = t -> t[1])
    isempty(terms) && return Presolve.SP()
    common = Dict{Int,Int}()
    for (v, exponent) in terms[1][1]
        v in units && (common[v] = exponent)
    end
    for (monomial, _) in Iterators.drop(terms, 1)
        exponents = Dict(monomial)
        for v in collect(keys(common))
            common[v] = min(common[v], get(exponents, v, 0))
        end
    end
    first_coefficient = terms[1][2]
    out = Presolve.SP()
    for (monomial, coefficient) in terms
        reduced = Presolve.SM([
            (v, exponent - get(common, v, 0))
            for (v, exponent) in monomial
            if exponent - get(common, v, 0) != 0])
        Presolve._padd!(
            out, reduced, coefficient / first_coefficient)
    end
    out
end

"""Remove zero, scalar-duplicate and known-unit-content generators."""
function _toric_compact_localized_generators(
        generators, units::Set{Int})
    seen = Set{Any}()
    out = Presolve.SP[]
    for p in generators
        isempty(p) && continue
        q = _toric_strip_unit_content(p, units)
        isempty(q) && continue
        signature = _toric_generator_signature(q)
        signature in seen && continue
        push!(seen, signature)
        push!(out, q)
    end
    out
end

function _toric_scaled_add!(out, p, scale)
    for (monomial, coefficient) in p
        Presolve._padd!(out, monomial, scale * coefficient)
    end
    out
end

"""Exact determinant over the sparse rational-polynomial representation."""
function _toric_sparse_determinant(entries)
    n, m = size(entries)
    n == m || error("associator determinant requires a square block")
    n == 0 &&
        return Presolve.SP(Presolve.SM() => one(Presolve.Q))
    n == 1 && return copy(entries[1, 1])
    out = Presolve.SP()
    for j in 1:n
        minor = entries[2:n, [k for k in 1:n if k != j]]
        term = Presolve._pmul(
            entries[1, j], _toric_sparse_determinant(minor))
        _toric_scaled_add!(out, term, isodd(1 + j) ? -1 : 1)
    end
    out
end

"""Construct every distinct nontrivial multiplicity-free F-block determinant.

Rows, columns and unit-slot identities match Verify.verify_fusion_category.
Size-one determinants are represented by the independently reconstructed M1
conditions and are omitted here.
"""
function _toric_associator_determinants(keys, labels, unit, Nc)
    key_index = Dict(key => i for (i, key) in enumerate(keys))
    zero_sp() = Presolve.SP()
    one_sp() = Presolve.SP(
        Presolve.SM() => one(Presolve.Q))
    variable_sp(i) = Presolve.SP(
        Presolve.SM([(i, 1)]) => one(Presolve.Q))
    function F(a, b, c, d, e, f)
        (Nc(a, b, e) && Nc(e, c, d) &&
         Nc(b, c, f) && Nc(a, f, d)) || return zero_sp()
        a == unit && return e == b && f == d ? one_sp() : zero_sp()
        b == unit && return e == a && f == c ? one_sp() : zero_sp()
        c == unit && return e == d && f == b ? one_sp() : zero_sp()
        index = get(key_index, (a, b, c, d, e, f), 0)
        index == 0 ? zero_sp() : variable_sp(index)
    end

    seen = Set{Any}()
    determinants = Presolve.SP[]
    block_sizes = Int[]
    block_labels = NTuple{4,String}[]
    for a in labels, b in labels, c in labels, d in labels
        rows = [e for e in labels if Nc(a, b, e) && Nc(e, c, d)]
        columns = [f for f in labels if Nc(b, c, f) && Nc(a, f, d)]
        isempty(rows) && continue
        length(rows) == length(columns) ||
            error("fusion associativity produced a nonsquare F block")
        length(rows) > 1 || continue
        entries = Matrix{Presolve.SP}(
            undef, length(rows), length(columns))
        for i in eachindex(rows), j in eachindex(columns)
            entries[i, j] =
                F(a, b, c, d, rows[i], columns[j])
        end
        determinant = _toric_sparse_determinant(entries)
        signature = _toric_generator_signature(determinant)
        signature in seen && continue
        push!(seen, signature)
        push!(determinants, determinant)
        push!(block_sizes, length(rows))
        push!(block_labels, (a, b, c, d))
    end
    (
        polynomials = determinants,
        block_sizes = block_sizes,
        block_labels = block_labels)
end

"""Push original-coordinate nonzero conditions through a validated trace."""
function _toric_propagate_nonzero_conditions(
        factors, trace, kept::Vector{Int}, original_nvars::Int,
        original_units::Set{Int})
    current = copy(factors)
    for (i, dense_expression) in trace
        expression = Presolve._to_sparse(dense_expression)
        for (monomial, _) in expression, (v, exponent) in monomial
            exponent < 0 && !(v in original_units) &&
                error("condition trace denominator is not an M1 unit")
        end
        for j in eachindex(current)
            p = current[j]
            i in Presolve._vars_of(p) || continue
            any(m -> _sm_exp(m, i) < 0, keys(p)) &&
                error("condition retained a negative eliminated-variable power")
            current[j] = Presolve._clear_denoms(
                Presolve._subst(p, i, expression))
        end
    end

    remap = Dict(old => new for (new, old) in enumerate(kept))
    compact = Presolve.SP[]
    for p in current
        q = Presolve.SP()
        for (monomial, coefficient) in p
            all(haskey(remap, v) for (v, _) in monomial) ||
                error("condition still contains an eliminated variable")
            Presolve._padd!(
                q,
                Presolve.SM([
                    (remap[v], exponent)
                    for (v, exponent) in monomial]),
                coefficient)
        end
        push!(compact, q)
    end
    compact
end

"""Encode nonzero conditions by monomial localization and Rabinowitsch equations."""
function _toric_localize_conditions(
        compact, conditions, base_units::Set{Int}, reduced_nvars::Int)
    all(i -> 1 <= i <= reduced_nvars, base_units) ||
        error("base localization unit is outside the compact variable range")
    localized_units = copy(base_units)
    residuals = Dict{Any,Presolve.SP}()
    impossible = false
    for p in conditions
        if isempty(p)
            impossible = true
            continue
        end
        support, residual = _normalize_nonzero_condition(p)
        union!(localized_units, support)
        isempty(residual) && (impossible = true; continue)
        if length(residual) == 1 && isempty(first(keys(residual)))
            continue
        end
        residuals[_sparse_poly_signature(residual)] = residual
    end
    ordered_residuals = [
        residuals[signature]
        for signature in sort!(collect(keys(residuals)); by = repr)
    ]
    promoted_monomial_units =
        length(setdiff(localized_units, base_units))
    extended = copy(compact)
    if impossible
        push!(extended, Presolve.SP(
            Presolve.SM() => one(Presolve.Q)))
    end
    for (j, p) in enumerate(ordered_residuals)
        inverse_variable = reduced_nvars + j
        q = Presolve.SP()
        for (monomial, coefficient) in p
            Presolve._padd!(
                q,
                Presolve._mmul(
                    monomial,
                    Presolve.SM([(inverse_variable, 1)])),
                coefficient)
        end
        Presolve._padd!(
            q, Presolve.SM(), -one(Presolve.Q))
        push!(extended, q)
        push!(localized_units, inverse_variable)
    end
    total_nvars = reduced_nvars + length(ordered_residuals)
    (
        gens = extended,
        nvars = total_nvars,
        units = localized_units,
        factor_count = length(conditions),
        residual_factor_count = length(ordered_residuals),
        monomial_unit_variables = promoted_monomial_units,
        impossible_condition = impossible)
end

function _toric_binomial_matrix(rows, unit_count::Int)
    matrix = Nemo.zero_matrix(Nemo.ZZ, length(rows), unit_count)
    for i in eachindex(rows), j in 1:unit_count
        matrix[i, j] = rows[i].row[j]
    end
    matrix
end

function _toric_unit_binomials(
        generators, unit_variables::Vector{Int})
    unit_position = Dict(v => j for (j, v) in enumerate(unit_variables))
    unit_set = Set(unit_variables)
    binomials = NamedTuple[]
    for (generator_index, p) in enumerate(generators)
        terms = sort!(collect(p); by = t -> t[1])
        length(terms) == 2 || continue
        support = Set(
            v for (monomial, _) in terms
            for (v, exponent) in monomial if exponent != 0)
        issubset(support, unit_set) || continue
        row = zeros(Int, length(unit_variables))
        for (v, exponent) in terms[1][1]
            row[unit_position[v]] += exponent
        end
        for (v, exponent) in terms[2][1]
            row[unit_position[v]] -= exponent
        end
        constant = -terms[2][2] / terms[1][2]
        iszero(constant) &&
            error("unit-binomial character constant must be nonzero")
        push!(binomials, (
            generator_index = generator_index,
            row = row,
            constant = constant))
    end
    binomials
end

function _toric_inconsistent_result(;
        reason, compact_generators, unit_binomials, unit_variables,
        nonunit_variables, lattice_rows = 0,
        lattice_basis_fallback = false,
        full_transform_maximum = BigInt(0))
    (
        applicable = true,
        inconsistent = true,
        inconsistency_reason = reason,
        gens = Presolve.SP[],
        nvars = unit_variables + nonunit_variables,
        units = Set{Int}(),
        pullback = Presolve.SP[],
        compact_generators = compact_generators,
        transformed_generators = 0,
        unit_binomials = unit_binomials,
        lattice_rows = lattice_rows,
        lattice_basis_fallback = lattice_basis_fallback,
        full_transform_maximum = full_transform_maximum,
        unit_rank = 0,
        unit_variables = unit_variables,
        input_nonunit_variables = nonunit_variables,
        nonunit_variables = nonunit_variables,
        zero_eliminations = 0,
        post_toric_inconsistent_flag = true,
        torsion_invariants = Int[],
        free_unit_variables = unit_variables,
        structural_indices = Int[])
end

"""Exact Smith-coordinate reduction of a localized sparse system."""
function _toric_localized_sparse_system(
        generators, nvars::Int, units::Set{Int};
        transform_limit::Int = TORIC_SNF_TRANSFORM_LIMIT)
    transform_limit > 0 ||
        error("toric Smith-transform limit must be positive")
    compact = _toric_compact_localized_generators(
        generators, units)
    unit_variables = sort!(collect(units))
    nonunits = sort!(collect(setdiff(Set(1:nvars), units)))

    # A nonzero monomial in units cannot vanish.
    for p in compact
        if length(p) == 1 &&
           all(v in units for (v, _) in first(keys(p)))
            return _toric_inconsistent_result(
                reason = "unit_monomial",
                compact_generators = length(compact),
                unit_binomials = 0,
                unit_variables = length(unit_variables),
                nonunit_variables = length(nonunits))
        end
    end

    all_binomials = _toric_unit_binomials(
        compact, unit_variables)
    if isempty(all_binomials)
        return (
            applicable = false,
            inconsistent = false,
            inconsistency_reason = nothing,
            gens = compact,
            nvars = nvars,
            units = units,
            pullback = Presolve.SP[],
            compact_generators = length(compact),
            transformed_generators = length(compact),
            unit_binomials = 0,
            lattice_rows = 0,
            lattice_basis_fallback = false,
            full_transform_maximum = BigInt(0),
            unit_rank = 0,
            unit_variables = length(unit_variables),
            input_nonunit_variables = length(nonunits),
            nonunit_variables = length(nonunits),
            zero_eliminations = 0,
            post_toric_inconsistent_flag = false,
            torsion_invariants = Int[],
            free_unit_variables = length(unit_variables),
            structural_indices = Int[])
    end

    A = _toric_binomial_matrix(
        all_binomials, length(unit_variables))
    D, U, V = Nemo.snf_with_transform(A)
    U * A * V == D ||
        error("invalid Smith-normal-form transformation")
    full_rank = Int(Nemo.rank(A))
    full_transform_maximum = maximum(
        abs(BigInt(U[i, j]))
        for i in 1:Nemo.nrows(U), j in 1:Nemo.ncols(U))

    # Redundant rows can create enormous U entries.  Select a cheap rationally
    # independent row basis, transform only that equivalent subsystem, and
    # retain every unused binomial as an ordinary generator.
    lattice_basis_fallback =
        full_transform_maximum > transform_limit
    binomials = all_binomials
    if lattice_basis_fallback
        coefficient_cost(q) =
            ndigits(abs(numerator(q)); base = 2) +
            ndigits(denominator(q); base = 2)
        order = sortperm(eachindex(all_binomials); by = i -> (
            sum(abs, all_binomials[i].row),
            count(!iszero, all_binomials[i].row),
            coefficient_cost(all_binomials[i].constant),
            all_binomials[i].generator_index))
        selected = Int[]
        selected_rank = 0
        for i in order
            trial = all_binomials[vcat(selected, i)]
            trial_rank = Int(Nemo.rank(_toric_binomial_matrix(
                trial, length(unit_variables))))
            if trial_rank > selected_rank
                push!(selected, i)
                selected_rank = trial_rank
                selected_rank == full_rank && break
            end
        end
        selected_rank == full_rank ||
            error("failed to select a full-rank unit-binomial basis")
        binomials = all_binomials[selected]
        A = _toric_binomial_matrix(
            binomials, length(unit_variables))
        D, U, V = Nemo.snf_with_transform(A)
        U * A * V == D ||
            error("invalid fallback Smith-normal-form transformation")
    end
    rank = Int(Nemo.rank(A))
    rank == full_rank ||
        error("Smith fallback changed character rank")
    transformed_constants = Rational{BigInt}[]
    for i in eachindex(binomials)
        constant = one(Rational{BigInt})
        for j in eachindex(binomials)
            exponent = Int(U[i, j])
            exponent == 0 ||
                (constant *= binomials[j].constant^exponent)
        end
        push!(transformed_constants, constant)
    end
    if !all(i -> transformed_constants[i] == 1,
            (rank + 1):length(binomials))
        return _toric_inconsistent_result(
            reason = "character_relation",
            compact_generators = length(compact),
            unit_binomials = length(all_binomials),
            unit_variables = length(unit_variables),
            nonunit_variables = length(nonunits),
            lattice_rows = length(binomials),
            lattice_basis_fallback = lattice_basis_fallback,
            full_transform_maximum = full_transform_maximum)
    end

    invariants = [Int(D[i, i]) for i in 1:rank]
    all(>(0), invariants) ||
        error("invalid nonpositive Smith invariant")
    retained = vcat(
        [i for i in 1:rank if invariants[i] > 1],
        collect((rank + 1):length(unit_variables)))
    retained_position =
        Dict(k => j for (j, k) in enumerate(retained))
    unit_position =
        Dict(v => j for (j, v) in enumerate(unit_variables))
    nonunit_position = Dict(
        v => length(retained) + j
        for (j, v) in enumerate(nonunits))
    replaced_binomial_indices = Set(
        binomial.generator_index for binomial in binomials)
    transformed = Presolve.SP[]
    for (generator_index, p) in enumerate(compact)
        generator_index in replaced_binomial_indices &&
            continue
        q = Presolve.SP()
        for (monomial, coefficient0) in p
            coefficient = coefficient0
            exponents = Dict{Int,Int}()
            for (v, exponent0) in monomial
                if haskey(unit_position, v)
                    old_position = unit_position[v]
                    for new_position in eachindex(unit_variables)
                        exponent =
                            exponent0 * Int(V[old_position, new_position])
                        exponent == 0 && continue
                        if new_position <= rank &&
                           invariants[new_position] == 1
                            coefficient *=
                                transformed_constants[new_position]^exponent
                        else
                            target = retained_position[new_position]
                            exponents[target] =
                                get(exponents, target, 0) + exponent
                        end
                    end
                else
                    target = get(nonunit_position, v, 0)
                    target != 0 ||
                        error("toric transform saw an unknown variable")
                    exponents[target] =
                        get(exponents, target, 0) + exponent0
                end
            end
            for new_position in 1:rank
                invariants[new_position] > 1 || continue
                target = retained_position[new_position]
                exponent = get(exponents, target, 0)
                quotient, remainder =
                    fldmod(exponent, invariants[new_position])
                coefficient *=
                    transformed_constants[new_position]^quotient
                remainder == 0 ?
                    delete!(exponents, target) :
                    (exponents[target] = remainder)
            end
            monomial2 = Presolve.SM(sort!([
                (v, exponent)
                for (v, exponent) in exponents
                if exponent != 0]))
            Presolve._padd!(q, monomial2, coefficient)
        end
        isempty(q) ||
            push!(transformed, Presolve._clear_denoms(q))
    end
    toric_units = Set(1:length(retained))
    transformed = _toric_compact_localized_generators(
        transformed, toric_units)
    intermediate_nvars = length(retained) + length(nonunits)

    transformed, zero_trace, post_inconsistent, post_finished =
        Presolve.presolve_sparse(
            transformed, intermediate_nvars;
            units = toric_units,
            solitary_linear_elimination = false,
            unit_binomial_elimination = false)
    post_finished ||
        error("unbounded toric zero presolve stopped early")
    all(i -> !(i in toric_units), first.(zero_trace)) ||
        error("toric zero presolve eliminated a unit coordinate")
    all(iszero(expression) for (_, expression) in zero_trace) ||
        error("toric zero presolve emitted a nonzero substitution")
    eliminated = Set(first.(zero_trace))
    toric_kept = sort!(collect(
        setdiff(Set(1:intermediate_nvars), eliminated)))
    transformed = _toric_compact_localized_generators(
        transformed, toric_units)
    structural_start = length(transformed) + 1
    for i in 1:rank
        invariants[i] > 1 || continue
        position = retained_position[i]
        push!(transformed, Presolve.SP(
            Presolve.SM([(position, invariants[i])]) =>
                one(Presolve.Q),
            Presolve.SM() => -transformed_constants[i]))
    end

    output_position =
        Dict(old => new for (new, old) in enumerate(toric_kept))
    compact_output = Presolve.SP[]
    for p in transformed
        q = Presolve.SP()
        for (monomial, coefficient) in p
            all(haskey(output_position, v) for (v, _) in monomial) ||
                error("toric output retained an eliminated variable")
            Presolve._padd!(
                q,
                Presolve.SM([
                    (output_position[v], exponent)
                    for (v, exponent) in monomial]),
                coefficient)
        end
        isempty(q) || push!(compact_output, q)
    end
    output_units = Set(
        output_position[v]
        for v in toric_kept if v in toric_units)

    pullback = Presolve.SP[]
    for input_variable in 1:nvars
        if haskey(unit_position, input_variable)
            old_position = unit_position[input_variable]
            coefficient = one(Presolve.Q)
            exponents = Dict{Int,Int}()
            for new_position in eachindex(unit_variables)
                exponent = Int(V[old_position, new_position])
                exponent == 0 && continue
                if new_position <= rank &&
                   invariants[new_position] == 1
                    coefficient *=
                        transformed_constants[new_position]^exponent
                else
                    intermediate = retained_position[new_position]
                    exponents[intermediate] =
                        get(exponents, intermediate, 0) + exponent
                end
            end
            for new_position in 1:rank
                invariants[new_position] > 1 || continue
                intermediate = retained_position[new_position]
                exponent = get(exponents, intermediate, 0)
                quotient, remainder =
                    fldmod(exponent, invariants[new_position])
                coefficient *=
                    transformed_constants[new_position]^quotient
                remainder == 0 ?
                    delete!(exponents, intermediate) :
                    (exponents[intermediate] = remainder)
            end
            monomial = Presolve.SM(sort!([
                (output_position[v], exponent)
                for (v, exponent) in exponents
                if exponent != 0]))
            push!(pullback, Presolve.SP(
                monomial => coefficient))
        else
            intermediate = nonunit_position[input_variable]
            if intermediate in eliminated
                push!(pullback, Presolve.SP())
            else
                push!(pullback, Presolve.SP(
                    Presolve.SM([
                        (output_position[intermediate], 1)]) =>
                    one(Presolve.Q)))
            end
        end
    end
    (
        applicable = true,
        inconsistent = post_inconsistent,
        inconsistency_reason =
            post_inconsistent ? "zero_presolve_constant" : nothing,
        gens = compact_output,
        nvars = length(toric_kept),
        units = output_units,
        pullback = pullback,
        compact_generators = length(compact),
        transformed_generators = length(compact_output),
        unit_binomials = length(all_binomials),
        lattice_rows = length(binomials),
        lattice_basis_fallback = lattice_basis_fallback,
        full_transform_maximum = full_transform_maximum,
        unit_rank = rank,
        unit_variables = length(unit_variables),
        input_nonunit_variables = length(nonunits),
        nonunit_variables =
            length(nonunits) - length(zero_trace),
        zero_eliminations = length(zero_trace),
        post_toric_inconsistent_flag = post_inconsistent,
        torsion_invariants = [
            invariant for invariant in invariants
            if invariant > 1],
        free_unit_variables = length(unit_variables) - rank,
        structural_indices =
            collect(structural_start:length(compact_output)))
end

"""Find an exact contradiction in a system whose surviving variables are units."""
function _toric_character_contradiction(
        generators, nvars::Int, units::Set{Int})
    compact = _toric_compact_localized_generators(
        generators, units)
    for (generator_index, p) in enumerate(compact)
        support = Set(
            v for (monomial, _) in p for (v, _) in monomial)
        issubset(support, units) || continue
        if length(p) == 1
            return (
                closed = true,
                method = "unit_monomial",
                generator_indices = [generator_index],
                relation = Pair{Int,String}[],
                relation_constant = "0")
        end
    end
    unit_variables = sort!(collect(units))
    binomials = _toric_unit_binomials(
        compact, unit_variables)
    isempty(binomials) &&
        return (
            closed = false, method = nothing,
            generator_indices = Int[],
            relation = Pair{Int,String}[],
            relation_constant = nothing)
    A = _toric_binomial_matrix(
        binomials, length(unit_variables))
    D, U, V = Nemo.snf_with_transform(A)
    U * A * V == D ||
        error("invalid branch character Smith transformation")
    rank = Int(Nemo.rank(A))
    for i in (rank + 1):length(binomials)
        constant = one(Presolve.Q)
        relation = Pair{Int,String}[]
        for j in eachindex(binomials)
            exponent = Int(U[i, j])
            exponent == 0 && continue
            constant *= binomials[j].constant^exponent
            push!(
                relation,
                binomials[j].generator_index => string(exponent))
        end
        constant == 1 && continue
        return (
            closed = true,
            method = "character_relation",
            generator_indices = sort!([
                binomials[j].generator_index
                for j in eachindex(binomials)
                if !iszero(U[i, j])]),
            relation = relation,
            relation_constant =
                string(numerator(constant), "/",
                       denominator(constant)))
    end
    (
        closed = false, method = nothing,
        generator_indices = Int[],
        relation = Pair{Int,String}[],
        relation_constant = nothing)
end

"""Exhaustively close every zero/nonzero branch of the remaining nonunits."""
function _toric_branch_analysis(
        toric;
        max_branch_variables::Int = TORIC_MAX_BRANCH_VARIABLES)
    toric.applicable ||
        return (
            certified = false,
            branch_variables = Int[],
            branches = NamedTuple[],
            closed = 0,
            survivors = 0,
            reason = "toric reduction is not applicable")
    toric.inconsistent &&
        return (
            certified = true,
            branch_variables = Int[],
            branches = [(
                mask = "",
                zero_variables = Int[],
                nonzero_variables = Int[],
                closed = true,
                method = toric.inconsistency_reason,
                generator_indices = Int[],
                relation = Pair{Int,String}[],
                relation_constant = nothing)],
            closed = 1,
            survivors = 0,
            reason = "base localized toric system is inconsistent")
    branch_variables = sort!(collect(
        setdiff(Set(1:toric.nvars), toric.units)))
    length(branch_variables) <= max_branch_variables ||
        return (
            certified = false,
            branch_variables = branch_variables,
            branches = NamedTuple[],
            closed = 0,
            survivors = 2^length(branch_variables),
            reason = "branch count exceeds the declared exact limit")
    branch_count = 1 << length(branch_variables)
    rows = NamedTuple[]
    closed_count = 0
    survivor_count = 0
    for mask_value in 0:(branch_count - 1)
        nonzero_variables = [
            branch_variables[j]
            for j in eachindex(branch_variables)
            if !iszero(mask_value & (1 << (j - 1)))]
        zero_variables = [
            variable for variable in branch_variables
            if !(variable in Set(nonzero_variables))]
        branch_generators = copy(toric.gens)
        for variable in zero_variables
            branch_generators = [
                Presolve._subst(p, variable, Presolve.SP())
                for p in branch_generators]
        end
        branch_units = union(
            toric.units, Set(nonzero_variables))
        closure = _toric_character_contradiction(
            branch_generators, toric.nvars, branch_units)
        closure.closed ?
            (closed_count += 1) : (survivor_count += 1)
        push!(rows, (
            mask = join([
                variable in Set(nonzero_variables) ? "1" : "0"
                for variable in branch_variables]),
            zero_variables = zero_variables,
            nonzero_variables = nonzero_variables,
            closed = closure.closed,
            method = closure.method,
            generator_indices = closure.generator_indices,
            relation = closure.relation,
            relation_constant = closure.relation_constant))
    end
    (
        certified = survivor_count == 0,
        branch_variables = branch_variables,
        branches = rows,
        closed = closed_count,
        survivors = survivor_count,
        reason = survivor_count == 0 ?
                 "every zero/nonzero branch has an exact contradiction" :
                 "at least one branch survives the exact contradiction tests")
end

"""Analyze a compact full-determinant localization."""
function _toric_full_determinant_from_compact(
        compact, m1_conditions, determinant_conditions,
        base_units::Set{Int}, reduced_nvars::Int;
        transform_limit::Int = TORIC_SNF_TRANSFORM_LIMIT,
        max_branch_variables::Int = TORIC_MAX_BRANCH_VARIABLES)
    conditions = vcat(m1_conditions, determinant_conditions)
    localized = _toric_localize_conditions(
        compact, conditions, base_units, reduced_nvars)
    toric = _toric_localized_sparse_system(
        localized.gens, localized.nvars, localized.units;
        transform_limit = transform_limit)
    branches = _toric_branch_analysis(
        toric;
        max_branch_variables = max_branch_variables)
    (
        certified = branches.certified,
        localized = localized,
        toric = toric,
        branches = branches,
        m1_factor_count = length(m1_conditions),
        determinant_factor_count = length(determinant_conditions))
end

"""Proposer-side full construction from a presolved pentagon slice."""
function _toric_full_determinant_analysis(
        red, trace, kept::Vector{Int}, original_nvars::Int,
        original_units::Set{Int}, keys, labels, unit, Nc;
        transform_limit::Int = TORIC_SNF_TRANSFORM_LIMIT,
        max_branch_variables::Int = TORIC_MAX_BRANCH_VARIABLES)
    compact = _compact_reduced_generators(red, kept)
    m1_conditions = _localized_m1_conditions(
        trace, kept, original_nvars, original_units)
    determinant_data = _toric_associator_determinants(
        keys, labels, unit, Nc)
    determinant_conditions = _toric_propagate_nonzero_conditions(
        determinant_data.polynomials, trace, kept,
        original_nvars, original_units)
    remap = Dict(old => new for (new, old) in enumerate(kept))
    base_units = Set(
        remap[i] for i in kept if i in original_units)
    analysis = _toric_full_determinant_from_compact(
        compact, m1_conditions, determinant_conditions,
        base_units, length(kept);
        transform_limit = transform_limit,
        max_branch_variables = max_branch_variables)
    merge(analysis, (determinants = determinant_data,))
end
