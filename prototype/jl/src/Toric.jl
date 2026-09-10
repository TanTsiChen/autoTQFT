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
# `snf_with_transform` returns a square left transformation with one row and
# column per input binomial.  Above this many matrix entries, first choose a
# rationally independent row basis and retain every unchosen binomial as an
# ordinary generator.  That is an exact change of presentation, not a
# truncation: no equation is discarded, while the quadratic-width `U` matrix
# is never materialized.
const TORIC_SNF_FULL_ENTRY_LIMIT = 3_000_000

"""Canonical exact signature modulo a nonzero rational scalar.

The signature is the complete normalized term stream, not a digest.  Encoding it
as a `String` keeps the key type independent of the number of terms: constructing
an outer `Tuple` made Julia specialize `Set` membership on types such as
`NTuple{5040,...}` for large determinants, spending substantial compilation time
and memory without changing the mathematics.
"""
function _toric_generator_signature(p::Presolve.SP)
    terms = sort!(collect(p); by = t -> t[1])
    io = IOBuffer()
    print(io, "T", length(terms), "\n")
    isempty(terms) && return String(take!(io))
    c0 = terms[1][2]
    for (monomial, coefficient) in terms
        normalized = coefficient / c0
        print(
            io, "C", numerator(normalized), "/",
            denominator(normalized), "\nM", length(monomial))
        for (variable, exponent) in monomial
            print(io, ",", variable, ":", exponent)
        end
        print(io, "\n")
    end
    String(take!(io))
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
    seen = Set{String}()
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

"""Infer coordinate units in the quotient by the *complete* polynomial ideal.

For a relation a*m+x*q, a known unit monomial m makes x a unit:
x*(-q/(a*m)) = 1 in the quotient. Only variables common to every non-anchor
term are inferred; a sum being a unit does not make its summands units.
The default retains the historical binomial-only closure. With
`binomial_only=false`, the same implication also uses longer polynomials.
Start with the empty monomial (1), not assumed nonzero coordinates.
The finite closure uses no radicals or extra inverse variables. Dividing
generators by these proved units preserves the ideal, including nilpotents.
Rabinowitsch equations must precede inference for a localized input; derived
units are not assumptions of earlier presolve.
"""
function _localized_quotient_units(generators; binomial_only::Bool = true)
    relations = Vector{Presolve.SM}[]
    for p in generators
        all(!iszero, values(p)) || error("zero coefficient in sparse polynomial")
        all(v > 0 && e > 0 for m in keys(p) for (v, e) in m) ||
            error("unit inference requires ordinary polynomial exponents")
        (length(p) == 2 || (!binomial_only && length(p) > 2)) &&
            push!(relations, collect(keys(p)))
    end
    units = Set{Int}()
    changed = true
    while changed
        changed = false
        for monomials in relations
            anchors = findall(m -> all(v in units for (v, _) in m), monomials)
            # Two known-unit terms prevent any unknown coordinate from
            # dividing all the non-anchor terms.
            length(anchors) == 1 || continue
            rest = [m for (j, m) in enumerate(monomials) if j != only(anchors)]
            common = Set(v for (v, _) in first(rest))
            for m in Iterators.drop(rest, 1)
                intersect!(common, Set(v for (v, _) in m))
            end
            for v in setdiff(common, units)
                push!(units, v)
                changed = true
            end
        end
    end
    units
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

    seen = Set{String}()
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
        original_units::Set{Int};
        progress = (_event, _details) -> nothing)
    current = copy(factors)
    progress(
        "determinant_trace_start",
        (factors = length(current), trace_steps = length(trace)))
    for (trace_index, (i, dense_expression)) in enumerate(trace)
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
        if trace_index % 50 == 0 || trace_index == length(trace)
            progress(
                "determinant_trace_progress",
                (
                    completed = trace_index,
                    total = length(trace),
                    terms = sum(length, current; init = 0),
                    max_terms =
                        maximum((length(p) for p in current); init = 0)))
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
    progress(
        "determinant_trace_done",
        (
            factors = length(compact),
            terms = sum(length, compact; init = 0),
            max_terms =
                maximum((length(p) for p in compact); init = 0)))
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

"""Indices of an exact rational row basis, in caller-supplied priority order.

This is ordinary sparse Gaussian elimination over `QQ`.  It avoids asking FLINT
for the rank of the tall redundant matrix merely to decide which rows should be
sent to Smith normal form.  The unselected binomials remain ordinary generators,
so this helper changes only coordinates and never the localized ideal.
"""
function _toric_rational_row_basis_indices(rows, order)
    basis = Dict{Int,Dict{Int,Presolve.Q}}()
    pivots = Int[]
    selected = Int[]
    for row_index in order
        residual = Dict{Int,Presolve.Q}(
            column => Presolve.Q(value)
            for (column, value) in enumerate(rows[row_index].row)
            if !iszero(value))
        for pivot in pivots
            factor = get(residual, pivot, zero(Presolve.Q))
            iszero(factor) && continue
            for (column, value) in basis[pivot]
                updated =
                    get(residual, column, zero(Presolve.Q)) -
                    factor * value
                iszero(updated) ?
                    delete!(residual, column) :
                    (residual[column] = updated)
            end
        end
        isempty(residual) && continue
        pivot = minimum(keys(residual))
        scale = residual[pivot]
        for column in collect(keys(residual))
            residual[column] /= scale
        end
        basis[pivot] = residual
        push!(pivots, pivot)
        sort!(pivots)
        push!(selected, row_index)
    end
    selected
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
        transform_limit::Int = TORIC_SNF_TRANSFORM_LIMIT,
        full_snf_entry_limit::Int = TORIC_SNF_FULL_ENTRY_LIMIT,
        progress = (_event, _details) -> nothing)
    transform_limit > 0 ||
        error("toric Smith-transform limit must be positive")
    full_snf_entry_limit > 0 ||
        error("toric full-Smith entry limit must be positive")
    progress(
        "localized_compaction_start",
        (generators = length(generators), variables = nvars,
         units = length(units)))
    compact = _toric_compact_localized_generators(
        generators, units)
    compact_generator_count = length(compact)
    unit_variables = sort!(collect(units))
    nonunits = sort!(collect(setdiff(Set(1:nvars), units)))
    progress(
        "localized_compaction_done",
        (generators = length(compact), variables = nvars,
         units = length(unit_variables), nonunits = length(nonunits),
         terms = sum(length, compact; init = 0)))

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
    all_binomial_count = length(all_binomials)
    progress(
        "unit_binomials_done",
        (binomials = length(all_binomials),
         unit_variables = length(unit_variables)))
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

    full_transform_entries =
        BigInt(length(all_binomials))^2
    skip_full_transform =
        full_transform_entries > full_snf_entry_limit
    coefficient_cost(q) =
        ndigits(abs(numerator(q)); base = 2) +
        ndigits(denominator(q); base = 2)
    basis_order = sortperm(eachindex(all_binomials); by = i -> (
        sum(abs, all_binomials[i].row),
        count(!iszero, all_binomials[i].row),
        coefficient_cost(all_binomials[i].constant),
        all_binomials[i].generator_index))

    full_transform_maximum = BigInt(0)
    lattice_basis_fallback = skip_full_transform
    binomials = all_binomials
    if skip_full_transform
        progress(
            "smith_full_skipped",
            (rows = length(all_binomials),
             columns = length(unit_variables),
             transform_entries = string(full_transform_entries),
             entry_limit = full_snf_entry_limit))
        progress(
            "smith_basis_fallback_start",
            (rows = length(all_binomials), rank = "unknown"))
        selected = _toric_rational_row_basis_indices(
            all_binomials, basis_order)
        binomials = all_binomials[selected]
        full_rank = length(binomials)
        A = _toric_binomial_matrix(
            binomials, length(unit_variables))
        D, U, V = Nemo.snf_with_transform(A)
        U * A * V == D ||
            error("invalid fallback Smith-normal-form transformation")
        progress(
            "smith_basis_fallback_done",
            (rows = length(binomials),
             columns = length(unit_variables), rank = full_rank))
    else
        A = _toric_binomial_matrix(
            all_binomials, length(unit_variables))
        full_rank = Int(Nemo.rank(A))
        progress(
            "smith_full_start",
            (rows = Nemo.nrows(A), columns = Nemo.ncols(A),
             transform_entries = string(full_transform_entries)))
        D, U, V = Nemo.snf_with_transform(A)
        U * A * V == D ||
            error("invalid Smith-normal-form transformation")
        full_transform_maximum = maximum(
            abs(BigInt(U[i, j]))
            for i in 1:Nemo.nrows(U), j in 1:Nemo.ncols(U))
        progress(
            "smith_full_done",
            (rank = full_rank,
             transform_maximum = string(full_transform_maximum)))

        # Redundant rows can also create enormous entries in an otherwise
        # manageable U.  Use the same exact basis presentation in that case.
        if full_transform_maximum > transform_limit
            lattice_basis_fallback = true
            progress(
                "smith_basis_fallback_start",
                (rows = length(all_binomials), rank = full_rank))
            selected = _toric_rational_row_basis_indices(
                all_binomials, basis_order)
            length(selected) == full_rank ||
                error("failed to select a full-rank unit-binomial basis")
            binomials = all_binomials[selected]
            A = _toric_binomial_matrix(
                binomials, length(unit_variables))
            D, U, V = Nemo.snf_with_transform(A)
            U * A * V == D ||
                error("invalid fallback Smith-normal-form transformation")
            progress(
                "smith_basis_fallback_done",
                (rows = length(binomials),
                 columns = length(unit_variables), rank = full_rank))
        end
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
    maximum_coefficient_bits = maximum(
        (
            max(
                ndigits(abs(numerator(constant)); base = 2),
                ndigits(denominator(constant); base = 2))
            for constant in transformed_constants);
        init = 0)
    progress(
        "smith_coordinate_profile",
        (
            rank = rank,
            max_v_entry = string(maximum(
                (
                    abs(BigInt(V[i, j]))
                    for i in 1:Nemo.nrows(V),
                        j in 1:Nemo.ncols(V));
                init = BigInt(0))),
            max_character_constant_bits = maximum_coefficient_bits,
            torsion_invariants = [
                invariant for invariant in invariants
                if invariant > 1]))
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
    toric_units = Set(1:length(retained))
    progress(
        "smith_coordinate_transform_start",
        (generators = length(compact), retained_units = length(retained),
         nonunits = length(nonunits)))
    # Normalize and deduplicate each transformed polynomial immediately.  The
    # former two-vector implementation retained the complete raw transform and
    # then copied it again during localized compaction.  Streaming produces the
    # identical canonical list while allowing each no-longer-needed compact
    # input polynomial to be released as soon as it has been transformed.
    transformed = let seen = Set{String}(), output = Presolve.SP[]
        for generator_index in eachindex(compact)
            p = compact[generator_index]
            compact[generator_index] = Presolve.SP()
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
                                exponent0 *
                                Int(V[old_position, new_position])
                            exponent == 0 && continue
                            if new_position <= rank &&
                               invariants[new_position] == 1
                                coefficient *=
                                    transformed_constants[
                                        new_position]^exponent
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
                        transformed_constants[
                            new_position]^quotient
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
            isempty(q) && continue
            normalized = _toric_strip_unit_content(
                Presolve._clear_denoms(q), toric_units)
            isempty(normalized) && continue
            signature = _toric_generator_signature(normalized)
            signature in seen && continue
            push!(seen, signature)
            push!(output, normalized)
            if generator_index % 1000 == 0 ||
               generator_index == length(compact)
                progress(
                    "smith_coordinate_transform_progress",
                    (
                        completed = generator_index,
                        total = length(compact),
                        output_generators = length(output),
                        output_terms =
                            sum(length, output; init = 0)))
            end
        end
        output
    end
    intermediate_nvars = length(retained) + length(nonunits)
    progress(
        "smith_coordinate_transform_done",
        (generators = length(transformed),
         variables = intermediate_nvars, units = length(toric_units),
         terms = sum(length, transformed; init = 0)))

    progress(
        "toric_zero_presolve_start",
        (generators = length(transformed),
         variables = intermediate_nvars))
    transformed, zero_trace, post_inconsistent, post_finished =
        Presolve.presolve_sparse(
            transformed, intermediate_nvars;
            units = toric_units,
            solitary_linear_elimination = false,
            unit_binomial_elimination = false)
    post_finished ||
        error("unbounded toric zero presolve stopped early")
    progress(
        "toric_zero_presolve_done",
        (generators = length(transformed),
         eliminated = length(zero_trace),
         inconsistent = post_inconsistent))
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
    progress(
        "toric_output_done",
        (generators = length(compact_output),
         variables = length(toric_kept), units = length(output_units),
         nonunits = length(nonunits) - length(zero_trace),
         terms = sum(length, compact_output; init = 0)))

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
        compact_generators = compact_generator_count,
        transformed_generators = length(compact_output),
        unit_binomials = all_binomial_count,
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

"""Canonical polynomial presentation of one exact zero/nonzero toric branch.

Zero coordinates are substituted exactly.  Every declared nonzero coordinate is
then added to the independently known unit set, so common Laurent monomial
content may be removed without changing that branch's zero locus.  The returned
generators are ordinary polynomials and are the complete branch ideal used by
both certificate proposal and replay.
"""
function _toric_branch_presentation(
        toric, zero_variables, nonzero_variables)
    zeros = sort!(unique(collect(Int, zero_variables)))
    nonzeros = sort!(unique(collect(Int, nonzero_variables)))
    branch_variables = sort!(collect(
        setdiff(Set(1:toric.nvars), toric.units)))
    isempty(intersect(Set(zeros), Set(nonzeros))) ||
        error("toric branch declares a coordinate both zero and nonzero")
    sort!(vcat(copy(zeros), copy(nonzeros))) == branch_variables ||
        error("toric branch does not partition every nonunit coordinate")
    branch_generators = copy(toric.gens)
    for variable in zeros
        branch_generators = [
            Presolve._subst(p, variable, Presolve.SP())
            for p in branch_generators]
    end
    branch_units = union(toric.units, Set(nonzeros))
    (
        gens = _toric_compact_localized_generators(
            branch_generators, branch_units),
        nvars = toric.nvars,
        units = branch_units,
        zero_variables = zeros,
        nonzero_variables = nonzeros)
end

"""Exhaustively close every zero/nonzero branch of the remaining nonunits."""
function _toric_branch_analysis(
        toric;
        max_branch_variables::Int = TORIC_MAX_BRANCH_VARIABLES)
    0 <= max_branch_variables <= TORIC_MAX_BRANCH_VARIABLES ||
        error("toric branch limit exceeds the implementation-wide exact cap")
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
            survivors = big(2)^length(branch_variables),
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
        presentation = _toric_branch_presentation(
            toric, zero_variables, nonzero_variables)
        closure = _toric_character_contradiction(
            presentation.gens, toric.nvars, presentation.units)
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
        full_snf_entry_limit::Int = TORIC_SNF_FULL_ENTRY_LIMIT,
        max_branch_variables::Int = TORIC_MAX_BRANCH_VARIABLES,
        progress = (_event, _details) -> nothing)
    conditions = vcat(m1_conditions, determinant_conditions)
    progress(
        "localization_start",
        (generators = length(compact),
         m1_conditions = length(m1_conditions),
         determinant_conditions = length(determinant_conditions),
         variables = reduced_nvars, units = length(base_units)))
    localized = _toric_localize_conditions(
        compact, conditions, base_units, reduced_nvars)
    progress(
        "localization_done",
        (generators = length(localized.gens),
         variables = localized.nvars, units = length(localized.units),
         residual_factors = localized.residual_factor_count,
         terms = sum(length, localized.gens; init = 0)))
    toric = _toric_localized_sparse_system(
        localized.gens, localized.nvars, localized.units;
        transform_limit = transform_limit,
        full_snf_entry_limit = full_snf_entry_limit,
        progress = progress)
    progress(
        "branch_analysis_start",
        (variables = toric.nvars, units = length(toric.units),
         nonunits = toric.nonunit_variables,
         generators = length(toric.gens)))
    branches = _toric_branch_analysis(
        toric;
        max_branch_variables = max_branch_variables)
    progress(
        "branch_analysis_done",
        (closed = branches.closed, survivors = branches.survivors,
         certified = branches.certified))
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
        full_snf_entry_limit::Int = TORIC_SNF_FULL_ENTRY_LIMIT,
        max_branch_variables::Int = TORIC_MAX_BRANCH_VARIABLES,
        progress = (_event, _details) -> nothing)
    progress(
        "compact_reduced_start",
        (generators = length(red), variables = length(kept)))
    compact = _compact_reduced_generators(red, kept)
    progress(
        "compact_reduced_done",
        (generators = length(compact),
         terms = sum(length, compact; init = 0)))
    progress("m1_conditions_start", (units = length(original_units),))
    m1_conditions = _localized_m1_conditions(
        trace, kept, original_nvars, original_units)
    progress(
        "m1_conditions_done",
        (conditions = length(m1_conditions),
         terms = sum(length, m1_conditions; init = 0)))
    progress("determinant_build_start", (keys = length(keys),))
    determinant_data = _toric_associator_determinants(
        keys, labels, unit, Nc)
    progress(
        "determinant_build_done",
        (
            determinants = length(determinant_data.polynomials),
            block_sizes = sort!(collect(
                Dict(
                    size => count(==(size), determinant_data.block_sizes)
                    for size in unique(determinant_data.block_sizes)))),
            terms = sum(length, determinant_data.polynomials; init = 0),
            max_terms = maximum(
                (length(p) for p in determinant_data.polynomials);
                init = 0)))
    determinant_conditions = _toric_propagate_nonzero_conditions(
        determinant_data.polynomials, trace, kept,
        original_nvars, original_units;
        progress = progress)
    remap = Dict(old => new for (new, old) in enumerate(kept))
    base_units = Set(
        remap[i] for i in kept if i in original_units)
    analysis = _toric_full_determinant_from_compact(
        compact, m1_conditions, determinant_conditions,
        base_units, length(kept);
        transform_limit = transform_limit,
        full_snf_entry_limit = full_snf_entry_limit,
        max_branch_variables = max_branch_variables,
        progress = progress)
    merge(analysis, (determinants = determinant_data,))
end
