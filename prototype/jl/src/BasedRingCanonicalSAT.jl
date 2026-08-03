module BasedRingCanonicalSAT

export RelabelingProblem, prepare_problem, admissible, cell_vector,
       strictly_smaller_clauses, minimizer_completeness_clauses,
       strictly_smaller_num_vars, minimizer_completeness_num_vars,
       compact_strictly_smaller_clauses,
       compact_minimizer_completeness_clauses,
       compact_strictly_smaller_num_vars,
       compact_minimizer_completeness_num_vars,
       canonical_payload, dimacs_bytes, check_drup_naive, check_drup

# DRUP grammar and the RUP redundancy condition.  This implementation derives
# the complete mathematical CNF independently from the Python proposer.
# scientific-ref: Wetzler_Heule_Hunt_DRAT_trim@doi_10.1007_978-3-319-09284-3_31

"""Independent proposal-side model of the finite based-ring relabeling set.

This module neither calls a SAT solver nor mints a scientific identity.  It
reconstructs the complete ``unit-duality-layout-lexmin@v1`` challenge and
replays DRUP additions exactly.  The materialized implementation is currently
a differential checker; release use still requires a scalable admitted
certificate path.
"""
struct RelabelingProblem
    labels::Vector{String}
    unit_index::Int
    coefficients::Dict{NTuple{3,Int},BigInt}
    dual::Vector{Int}
    target_dual::Vector{Int}
    source_domains::Vector{Vector{Int}}
end

rank(problem::RelabelingProblem) = length(problem.labels)
vector_length(problem::RelabelingProblem) = (rank(problem) - 1)^3
coefficient(problem::RelabelingProblem, left, right, target) =
    get(problem.coefficients, (left, right, target), BigInt(0))
strictly_smaller_num_vars(problem::RelabelingProblem) =
    rank(problem)^2 + 2 * vector_length(problem) + 1
minimizer_completeness_num_vars(problem::RelabelingProblem) =
    rank(problem)^2

function permutation_variable(problem::RelabelingProblem, target, source)
    1 <= target <= rank(problem) &&
        1 <= source <= rank(problem) ||
        error("permutation-variable index is out of range")
    (target - 1) * rank(problem) + source
end

function prepare_problem(labels, unit, Nrows)
    labels isa AbstractVector && !isempty(labels) &&
        all(label isa AbstractString && !isempty(label)
            for label in labels) &&
        length(Set(labels)) == length(labels) &&
        unit isa AbstractString && unit in labels &&
        Nrows isa AbstractVector ||
        error("invalid based-ring relabeling input")
    labels = String.(labels)
    unit = String(unit)
    label_index = Dict(
        label => index for (index, label) in enumerate(labels))
    coefficients = Dict{NTuple{3,Int},BigInt}()
    for row in Nrows
        row isa AbstractVector && length(row) == 4 &&
            all(row[index] isa AbstractString for index in 1:3) &&
            all(String(row[index]) in labels for index in 1:3) &&
            row[4] isa Integer && !(row[4] isa Bool) &&
            row[4] > 0 ||
            error("based-ring relabeling requires positive sparse N rows")
        key = ntuple(
            index -> label_index[String(row[index])], 3)
        haskey(coefficients, key) &&
            error("duplicate fusion coefficient")
        coefficients[key] = BigInt(row[4])
    end

    unit_index = label_index[unit]
    ring_rank = length(labels)
    value(left, right, target) =
        get(coefficients, (left, right, target), BigInt(0))
    for left in 1:ring_rank, target in 1:ring_rank
        expected = left == target ? 1 : 0
        value(unit_index, left, target) == expected ||
            error("left-unit fusion rows are invalid")
        value(left, unit_index, target) == expected ||
            error("right-unit fusion rows are invalid")
    end

    dual = Int[]
    for left in 1:ring_rank
        partners = Int[
            right for right in 1:ring_rank
            if value(left, right, unit_index) == 1
        ]
        length(partners) == 1 &&
            all(value(left, right, unit_index) in (0, 1)
                for right in 1:ring_rank) ||
            error("fusion-unit pairing does not define a simple dual")
        push!(dual, only(partners))
    end
    dual[unit_index] == unit_index &&
        all(dual[dual[index]] == index for index in 1:ring_rank) ||
        error("fusion-unit pairing is not an involution")

    self_dual = Int[
        index for index in 1:ring_rank
        if index != unit_index && dual[index] == index
    ]
    nonself_dual = Int[
        index for index in 1:ring_rank
        if index != unit_index && dual[index] != index
    ]
    iseven(length(nonself_dual)) ||
        error("dual-pair source count is odd")
    target_dual = Int[1]
    append!(target_dual, collect(2:(1 + length(self_dual))))
    first_pair = 2 + length(self_dual)
    for pair_index in 0:(div(length(nonself_dual), 2) - 1)
        left = first_pair + 2pair_index
        append!(target_dual, (left + 1, left))
    end
    length(target_dual) == ring_rank ||
        error("target dual layout is incomplete")

    source_domains = Vector{Vector{Int}}()
    push!(source_domains, [unit_index])
    for _ in self_dual
        push!(source_domains, copy(self_dual))
    end
    for _ in nonself_dual
        push!(source_domains, copy(nonself_dual))
    end
    RelabelingProblem(
        labels,
        unit_index,
        coefficients,
        dual,
        target_dual,
        source_domains,
    )
end

function admissible(problem::RelabelingProblem, target_to_source)
    mapping = Int.(target_to_source)
    length(mapping) == rank(problem) &&
        Set(mapping) == Set(1:rank(problem)) &&
        mapping[1] == problem.unit_index &&
        all(
            mapping[problem.target_dual[target]] ==
                problem.dual[mapping[target]]
            for target in 1:rank(problem))
end

function cell_vector(problem::RelabelingProblem, target_to_source)
    mapping = Int.(target_to_source)
    admissible(problem, mapping) ||
        error("target-to-source relabeling is not unit/duality compatible")
    BigInt[
        coefficient(
            problem,
            mapping[left],
            mapping[right],
            mapping[target])
        for left in 2:rank(problem)
        for right in 2:rank(problem)
        for target in 2:rank(problem)
    ]
end

function _normalize_clause(literals)
    seen = Set{Int}()
    clause = Int[]
    for literal in literals
        literal isa Integer && !(literal isa Bool) && literal != 0 ||
            error("CNF literals must be nonzero exact integers")
        value = Int(literal)
        -value in seen && return nothing
        if !(value in seen)
            push!(seen, value)
            push!(clause, value)
        end
    end
    clause
end

function _source_assignments(
        problem::RelabelingProblem,
        targets::NTuple{3,Int})
    assignments = NTuple{3,Int}[]
    for first in problem.source_domains[targets[1]],
            second in problem.source_domains[targets[2]],
            third in problem.source_domains[targets[3]]
        sources = (first, second, third)
        valid = all(
            (targets[left] == targets[right]) ==
                (sources[left] == sources[right])
            for left in 1:3 for right in 1:3)
        valid && push!(assignments, sources)
    end
    assignments
end

function _negative_assignment(
        problem::RelabelingProblem,
        targets::NTuple{3,Int},
        sources::NTuple{3,Int})
    Int[
        -permutation_variable(problem, target, source)
        for (target, source) in zip(targets, sources)
    ]
end

function _permutation_clauses(problem::RelabelingProblem)
    clauses = Vector{Vector{Int}}()
    ring_rank = rank(problem)
    for target in 1:ring_rank
        domain = problem.source_domains[target]
        push!(clauses, Int[
            permutation_variable(problem, target, source)
            for source in domain
        ])
        for left_index in eachindex(domain)
            for right in domain[(left_index + 1):end]
                push!(clauses, [
                    -permutation_variable(
                        problem, target, domain[left_index]),
                    -permutation_variable(problem, target, right),
                ])
            end
        end
        for source in setdiff(collect(1:ring_rank), domain)
            push!(clauses, [
                -permutation_variable(problem, target, source)])
        end
    end

    for source in 1:ring_rank
        domain = Int[
            target for target in 1:ring_rank
            if source in problem.source_domains[target]
        ]
        push!(clauses, Int[
            permutation_variable(problem, target, source)
            for target in domain
        ])
        for left_index in eachindex(domain)
            for right in domain[(left_index + 1):end]
                push!(clauses, [
                    -permutation_variable(
                        problem, domain[left_index], source),
                    -permutation_variable(problem, right, source),
                ])
            end
        end
    end

    for target in 1:ring_rank
        for source in problem.source_domains[target]
            push!(clauses, [
                -permutation_variable(problem, target, source),
                permutation_variable(
                    problem,
                    problem.target_dual[target],
                    problem.dual[source]),
            ])
        end
    end
    clauses
end

function _candidate(problem::RelabelingProblem, candidate)
    values = BigInt.(candidate)
    length(values) == vector_length(problem) &&
        all(value >= 0 for value in values) ||
        error("invalid canonical-cell-vector candidate")
    values
end

function strictly_smaller_clauses(
        problem::RelabelingProblem, candidate)
    candidate = _candidate(problem, candidate)
    clauses = _permutation_clauses(problem)
    length_vector = vector_length(problem)
    prefix_base = rank(problem)^2 + 1
    prefix(index) = prefix_base + index
    hit_base = prefix_base + length_vector + 1
    hit(index) = hit_base + index
    push!(clauses, [prefix(0)])
    hits = Int[]
    index = 0
    for left in 2:rank(problem),
            right in 2:rank(problem),
            target in 2:rank(problem)
        targets = (left, right, target)
        value_candidate = candidate[index + 1]
        push!(hits, hit(index))
        push!(clauses, [-prefix(index + 1), prefix(index)])
        push!(clauses, [-hit(index), prefix(index)])
        for sources in _source_assignments(problem, targets)
            value = coefficient(problem, sources...)
            negative = _negative_assignment(problem, targets, sources)
            clause = if value == value_candidate
                _normalize_clause([
                    -prefix(index); negative; prefix(index + 1)])
            else
                _normalize_clause([-prefix(index + 1); negative])
            end
            clause === nothing || push!(clauses, clause)
            if value >= value_candidate
                clause = _normalize_clause([-hit(index); negative])
                clause === nothing || push!(clauses, clause)
            end
        end
        index += 1
    end
    push!(clauses, hits)
    clauses
end

function minimizer_completeness_clauses(
        problem::RelabelingProblem,
        candidate,
        listed_mappings)
    candidate = _candidate(problem, candidate)
    mappings = [Int.(mapping) for mapping in listed_mappings]
    mappings == sort!(unique(mappings)) ||
        error("listed minimizer mappings must be unique canonical order")
    all(cell_vector(problem, mapping) == candidate
        for mapping in mappings) ||
        error("listed mapping does not realize the candidate")
    clauses = _permutation_clauses(problem)
    index = 1
    for left in 2:rank(problem),
            right in 2:rank(problem),
            target in 2:rank(problem)
        targets = (left, right, target)
        for sources in _source_assignments(problem, targets)
            coefficient(problem, sources...) == candidate[index] &&
                continue
            clause = _normalize_clause(
                _negative_assignment(problem, targets, sources))
            clause === nothing || push!(clauses, clause)
        end
        index += 1
    end
    for mapping in mappings
        push!(clauses, Int[
            -permutation_variable(problem, target, source)
            for (target, source) in enumerate(mapping)
        ])
    end
    clauses
end

"""Shared exact bit circuit for the relabeled non-unit fusion tensor.

This implementation reconstructs the compact proposition independently of
the Python proposer.  It changes only the Boolean representation: the
admissible relabeling domain and the ordered integer tensor are unchanged.
"""
struct CompactRelabeledTensorCircuit
    problem::RelabelingProblem
    bit_width::Int
    source_nonunit::Vector{Int}

    function CompactRelabeledTensorCircuit(problem, bit_width)
        bit_width isa Integer && !(bit_width isa Bool) && bit_width > 0 ||
            error("compact tensor-circuit bit width is invalid")
        new(
            problem,
            Int(bit_width),
            Int[
                source for source in 1:rank(problem)
                if source != problem.unit_index
            ],
        )
    end
end

function _compact_bit_width(problem::RelabelingProblem, candidate = BigInt[])
    candidate = BigInt.(candidate)
    all(value >= 0 for value in candidate) ||
        error("compact tensor circuit requires nonnegative integers")
    largest = maximum(
        Iterators.flatten((values(problem.coefficients), candidate));
        init = BigInt(0))
    max(1, ndigits(largest; base = 2))
end

_nonunit_count(circuit::CompactRelabeledTensorCircuit) =
    rank(circuit.problem) - 1
_stage_variable_count(circuit::CompactRelabeledTensorCircuit) =
    _nonunit_count(circuit)^3 * circuit.bit_width
_u_variable_base(circuit::CompactRelabeledTensorCircuit) =
    rank(circuit.problem)^2 + 1
_v_variable_base(circuit::CompactRelabeledTensorCircuit) =
    _u_variable_base(circuit) + _stage_variable_count(circuit)
_w_variable_base(circuit::CompactRelabeledTensorCircuit) =
    _v_variable_base(circuit) + _stage_variable_count(circuit)
_compact_circuit_num_vars(circuit::CompactRelabeledTensorCircuit) =
    _w_variable_base(circuit) + _stage_variable_count(circuit) - 1

function _target_slot(circuit::CompactRelabeledTensorCircuit, target)
    2 <= target <= rank(circuit.problem) ||
        error("compact-circuit target must be non-unit")
    target - 2
end

function _source_slot(circuit::CompactRelabeledTensorCircuit, source)
    1 <= source <= rank(circuit.problem) &&
        source != circuit.problem.unit_index ||
        error("compact-circuit source must be non-unit")
    source < circuit.problem.unit_index ? source - 1 : source - 2
end

function _stage_offset(circuit, first, second, third, bit)
    0 <= bit < circuit.bit_width ||
        error("compact-circuit bit is out of range")
    count_nonunit = _nonunit_count(circuit)
    (((first * count_nonunit + second) * count_nonunit + third) *
        circuit.bit_width + bit)
end

function _u_variable(circuit, target, middle_source, target_source, bit)
    _u_variable_base(circuit) + _stage_offset(
        circuit,
        _target_slot(circuit, target),
        _source_slot(circuit, middle_source),
        _source_slot(circuit, target_source),
        bit,
    )
end

function _v_variable(circuit, left, right, target_source, bit)
    _v_variable_base(circuit) + _stage_offset(
        circuit,
        _target_slot(circuit, left),
        _target_slot(circuit, right),
        _source_slot(circuit, target_source),
        bit,
    )
end

function _w_variable(circuit, left, right, target, bit)
    _w_variable_base(circuit) + _stage_offset(
        circuit,
        _target_slot(circuit, left),
        _target_slot(circuit, right),
        _target_slot(circuit, target),
        bit,
    )
end

_coefficient_bit(value::BigInt, bit) = isodd(value >> bit)

function _compact_circuit_clauses(circuit::CompactRelabeledTensorCircuit)
    problem = circuit.problem
    clauses = _permutation_clauses(problem)
    nonunit_targets = 2:rank(problem)

    # U[a,j,k] = bit(N[pi(a),j,k]).  The one-hot permutation row makes the
    # output the exact OR of selectors whose fixed source coefficient has a
    # one in this bit position.
    for left in nonunit_targets,
            middle_source in circuit.source_nonunit,
            target_source in circuit.source_nonunit,
            bit in 0:(circuit.bit_width - 1)
        output = _u_variable(
            circuit, left, middle_source, target_source, bit)
        ones = Int[
            source for source in problem.source_domains[left]
            if _coefficient_bit(
                coefficient(
                    problem, source, middle_source, target_source),
                bit)
        ]
        for source in ones
            push!(clauses, [
                -permutation_variable(problem, left, source),
                output,
            ])
        end
        push!(clauses, [
            -output;
            Int[
                permutation_variable(problem, left, source)
                for source in ones
            ]
        ])
    end

    # V[a,b,k] selects j = pi(b) from U; W[a,b,c] then selects k = pi(c).
    for left in nonunit_targets,
            right in nonunit_targets,
            target_source in circuit.source_nonunit,
            bit in 0:(circuit.bit_width - 1)
        output = _v_variable(
            circuit, left, right, target_source, bit)
        for middle_source in problem.source_domains[right]
            selector = permutation_variable(
                problem, right, middle_source)
            selected = _u_variable(
                circuit, left, middle_source, target_source, bit)
            push!(clauses, [-selector, -selected, output])
            push!(clauses, [-selector, selected, -output])
        end
    end
    for left in nonunit_targets,
            right in nonunit_targets,
            target in nonunit_targets,
            bit in 0:(circuit.bit_width - 1)
        output = _w_variable(circuit, left, right, target, bit)
        for target_source in problem.source_domains[target]
            selector = permutation_variable(
                problem, target, target_source)
            selected = _v_variable(
                circuit, left, right, target_source, bit)
            push!(clauses, [-selector, -selected, output])
            push!(clauses, [-selector, selected, -output])
        end
    end
    clauses
end

function compact_strictly_smaller_num_vars(
        problem::RelabelingProblem, candidate)
    candidate = _candidate(problem, candidate)
    circuit = CompactRelabeledTensorCircuit(
        problem, _compact_bit_width(problem, candidate))
    bit_vector_length = vector_length(problem) * circuit.bit_width
    _compact_circuit_num_vars(circuit) + 2 * bit_vector_length + 1
end

function compact_minimizer_completeness_num_vars(
        problem::RelabelingProblem, candidate)
    candidate = _candidate(problem, candidate)
    circuit = CompactRelabeledTensorCircuit(
        problem, _compact_bit_width(problem, candidate))
    _compact_circuit_num_vars(circuit)
end

function compact_strictly_smaller_clauses(
        problem::RelabelingProblem, candidate)
    candidate = _candidate(problem, candidate)
    circuit = CompactRelabeledTensorCircuit(
        problem, _compact_bit_width(problem, candidate))
    clauses = _compact_circuit_clauses(circuit)
    bit_vector_length = vector_length(problem) * circuit.bit_width
    prefix_base = _compact_circuit_num_vars(circuit) + 1
    prefix(index) = prefix_base + index
    hit_base = prefix_base + bit_vector_length + 1
    hit(index) = hit_base + index
    push!(clauses, [prefix(0)])
    hits = Int[]
    index = 0
    cell_index = 1
    for left in 2:rank(problem),
            right in 2:rank(problem),
            target in 2:rank(problem)
        value = candidate[cell_index]
        for bit in reverse(0:(circuit.bit_width - 1))
            actual = _w_variable(circuit, left, right, target, bit)
            candidate_bit = _coefficient_bit(value, bit)
            next_prefix = prefix(index + 1)
            equal_literal = candidate_bit ? actual : -actual
            push!(hits, hit(index))
            push!(clauses, [-next_prefix, prefix(index)])
            push!(clauses, [-next_prefix, equal_literal])
            push!(clauses, [-prefix(index), -equal_literal, next_prefix])
            if candidate_bit
                push!(clauses, [-hit(index), prefix(index)])
                push!(clauses, [-hit(index), -actual])
                push!(clauses, [-prefix(index), actual, hit(index)])
            else
                push!(clauses, [-hit(index)])
            end
            index += 1
        end
        cell_index += 1
    end
    push!(clauses, hits)
    clauses
end

function compact_minimizer_completeness_clauses(
        problem::RelabelingProblem,
        candidate,
        listed_mappings)
    candidate = _candidate(problem, candidate)
    mappings = [Int.(mapping) for mapping in listed_mappings]
    mappings == sort!(unique(mappings)) ||
        error("compact minimizer mappings must be unique canonical order")
    all(cell_vector(problem, mapping) == candidate
        for mapping in mappings) ||
        error("compact listed mapping does not realize the candidate")
    circuit = CompactRelabeledTensorCircuit(
        problem, _compact_bit_width(problem, candidate))
    clauses = _compact_circuit_clauses(circuit)
    cell_index = 1
    for left in 2:rank(problem),
            right in 2:rank(problem),
            target in 2:rank(problem)
        value = candidate[cell_index]
        for bit in 0:(circuit.bit_width - 1)
            variable = _w_variable(circuit, left, right, target, bit)
            push!(clauses, [
                _coefficient_bit(value, bit) ? variable : -variable])
        end
        cell_index += 1
    end
    for mapping in mappings
        push!(clauses, Int[
            -permutation_variable(problem, target, source)
            for (target, source) in enumerate(mapping)
        ])
    end
    clauses
end

function canonical_payload(
        problem::RelabelingProblem,
        candidate,
        primary_mapping,
        minimizer_mappings)
    candidate = _candidate(problem, candidate)
    primary = Int.(primary_mapping)
    cell_vector(problem, primary) == candidate ||
        error("primary relabeling does not realize the candidate")
    minimizers = [Int.(mapping) for mapping in minimizer_mappings]
    minimizer_tuples = Tuple.(minimizers)
    minimizer_tuples == sort(unique(minimizer_tuples)) &&
        Tuple(primary) in minimizer_tuples &&
        all(cell_vector(problem, mapping) == candidate
            for mapping in minimizers) ||
        error("invalid complete-minimizer witness list")

    ring_rank = rank(problem)
    source_to_target = zeros(Int, ring_rank)
    for (target, source) in enumerate(primary)
        source_to_target[source] = target
    end
    all(source_to_target .> 0) ||
        error("primary relabeling does not invert to every source")
    canonical_rows = Any[]
    for left in 1:ring_rank,
            right in 1:ring_rank,
            target in 1:ring_rank
        value = coefficient(
            problem,
            primary[left],
            primary[right],
            primary[target])
        value == 0 && continue
        push!(canonical_rows, Any[
            string(left), string(right), string(target), value])
    end
    canonical_dual = String[
        string(source_to_target[problem.dual[primary[target]]])
        for target in 1:ring_rank
    ]
    dual_pair_count = div(count(
        index != problem.unit_index &&
            problem.dual[index] != index
        for index in 1:ring_rank), 2)
    Dict{String,Any}(
        "schema" => "based-ring-canonical-key@v1",
        "canonicalization" => "unit-duality-layout-lexmin@v1",
        "rank" => ring_rank,
        "labels" => string.(1:ring_rank),
        "unit" => "1",
        "dual_pair_count" => dual_pair_count,
        "dual" => canonical_dual,
        "canonical_cell_vector" => candidate,
        "automorphism_order" => length(minimizers),
        "N" => canonical_rows,
    )
end

function dimacs_bytes(clauses, variable_count)
    variable_count isa Integer && !(variable_count isa Bool) &&
        variable_count >= 0 ||
        error("DIMACS variable count must be a nonnegative integer")
    # Compact challenge builders already return a deterministic materialized
    # clause vector.  Do not duplicate the entire vector merely to coerce each
    # line; non-vector iterables retain the prior collect-once behavior.
    materialized = clauses isa AbstractVector ? clauses : collect(clauses)
    io = IOBuffer()
    write(io, "p cnf $(Int(variable_count)) $(length(materialized))\n")
    for clause in materialized
        write(io, join(string.(Int.(clause)), " "))
        write(io, " 0\n")
    end
    take!(io)
end

function _assert_literal!(assignment, literal)
    variable = abs(literal)
    value = literal > 0
    if haskey(assignment, variable)
        return assignment[variable] == value ? :same : :conflict
    end
    assignment[variable] = value
    :new
end

function _is_rup(formula, clause)
    assignment = Dict{Int,Bool}()
    for literal in clause
        _assert_literal!(assignment, -literal) == :conflict &&
            return true
    end
    while true
        changed = false
        for existing in formula
            satisfied = false
            unassigned = Int[]
            for literal in existing
                value = get(assignment, abs(literal), nothing)
                if value === nothing
                    push!(unassigned, literal)
                elseif value == (literal > 0)
                    satisfied = true
                    break
                end
            end
            satisfied && continue
            isempty(unassigned) && return true
            if length(unassigned) == 1
                result = _assert_literal!(assignment, only(unassigned))
                result == :conflict && return true
                changed |= result == :new
            end
        end
        changed || return false
    end
end

function _drup_line(raw_line, variable_max)
    raw_line isa AbstractString ||
        error("DRUP proof lines must be text")
    tokens = split(raw_line)
    isempty(tokens) && error("empty DRUP proof line")
    deleting = first(tokens) == "d"
    deleting && (tokens = tokens[2:end])
    integers = try
        parse.(Int, tokens)
    catch
        error("non-integer DRUP token")
    end
    !isempty(integers) && last(integers) == 0 &&
        all(value != 0 for value in integers[1:end-1]) ||
        error("malformed zero-terminated DRUP clause")
    clause = integers[1:end-1]
    literal_set = Set(clause)
    length(literal_set) == length(clause) ||
        error("DRUP clause contains a duplicate literal")
    all(-literal ∉ literal_set for literal in clause) ||
        error("DRUP clause is tautological")
    all(abs(literal) <= variable_max for literal in clause) ||
        error("DRUP clause uses a variable outside the bound challenge")
    deleting, clause
end

function check_drup_naive(initial_formula, proof_lines)
    proof_lines = collect(proof_lines)
    formula = [Int.(clause) for clause in initial_formula]
    variable_max = maximum(
        (abs(literal) for clause in formula for literal in clause);
        init = 0)
    isempty(proof_lines) && error("DRUP trace is empty")
    final_deleting, final_clause = _drup_line(
        last(proof_lines), variable_max)
    !final_deleting && isempty(final_clause) ||
        error("DRUP trace does not end with the empty clause")
    saw_empty = false
    for (line_number, raw_line) in enumerate(proof_lines)
        deleting, clause = _drup_line(raw_line, variable_max)
        deleting && continue
        _is_rup(formula, clause) ||
            error("DRUP addition is not RUP at line $line_number")
        push!(formula, clause)
        saw_empty |= isempty(clause)
    end
    saw_empty || error("DRUP trace does not derive the empty clause")
    true
end

mutable struct _WatchedRUPDatabase
    clauses::Vector{Vector{Int}}
    watch_positions::Vector{Union{Nothing,Tuple{Int,Int}}}
    watched_by_literal::Dict{Int,Vector{Int}}
    unit_literals::Vector{Int}
    contains_empty_clause::Bool
end

function _WatchedRUPDatabase(initial_formula)
    database = _WatchedRUPDatabase(
        Vector{Vector{Int}}(),
        Union{Nothing,Tuple{Int,Int}}[],
        Dict{Int,Vector{Int}}(),
        Int[],
        false,
    )
    for clause in initial_formula
        _add_clause!(database, Int.(clause))
    end
    database
end

function _add_clause!(database::_WatchedRUPDatabase, clause::Vector{Int})
    push!(database.clauses, clause)
    clause_id = length(database.clauses)
    if isempty(clause)
        push!(database.watch_positions, nothing)
        database.contains_empty_clause = true
    elseif length(clause) == 1
        push!(database.watch_positions, (1, 1))
        push!(database.unit_literals, only(clause))
    else
        push!(database.watch_positions, (1, 2))
        push!(get!(database.watched_by_literal, clause[1], Int[]), clause_id)
        push!(get!(database.watched_by_literal, clause[2], Int[]), clause_id)
    end
end

function _literal_value(assignment, literal)
    value = get(assignment, abs(literal), nothing)
    value === nothing ? nothing : value == (literal > 0)
end

function _enqueue!(assignment, queue, literal)
    variable = abs(literal)
    value = literal > 0
    prior = get(assignment, variable, nothing)
    if prior !== nothing
        return prior == value ? :same : :conflict
    end
    assignment[variable] = value
    push!(queue, literal)
    :new
end

function _is_rup(database::_WatchedRUPDatabase, clause)
    database.contains_empty_clause && return true
    assignment = Dict{Int,Bool}()
    queue = Int[]
    for literal in database.unit_literals
        _enqueue!(assignment, queue, literal) == :conflict && return true
    end
    for literal in clause
        _enqueue!(assignment, queue, -literal) == :conflict && return true
    end

    queue_index = 1
    while queue_index <= length(queue)
        false_literal = -queue[queue_index]
        queue_index += 1
        watching = get!(
            database.watched_by_literal, false_literal, Int[])
        cursor = 1
        while cursor <= length(watching)
            clause_id = watching[cursor]
            existing = database.clauses[clause_id]
            positions = database.watch_positions[clause_id]
            positions === nothing &&
                error("empty clause unexpectedly has watched literals")
            left_position, right_position = positions
            if existing[left_position] == false_literal
                false_position = left_position
                other_position = right_position
                false_is_left = true
            elseif existing[right_position] == false_literal
                false_position = right_position
                other_position = left_position
                false_is_left = false
            else
                error("stale watched-literal index")
            end
            other_literal = existing[other_position]
            if _literal_value(assignment, other_literal) === true
                cursor += 1
                continue
            end

            replacement = nothing
            for position in eachindex(existing)
                position in (false_position, other_position) && continue
                if _literal_value(
                        assignment, existing[position]) !== false
                    replacement = position
                    break
                end
            end
            if replacement !== nothing
                replacement_literal = existing[replacement]
                database.watch_positions[clause_id] =
                    false_is_left ?
                        (replacement, other_position) :
                        (other_position, replacement)
                watching[cursor] = last(watching)
                pop!(watching)
                push!(get!(
                    database.watched_by_literal,
                    replacement_literal,
                    Int[]), clause_id)
                continue
            end

            other_value = _literal_value(assignment, other_literal)
            other_value === false && return true
            if other_value === nothing
                _enqueue!(assignment, queue, other_literal) ==
                    :conflict && return true
            end
            cursor += 1
        end
    end
    false
end

function check_drup(initial_formula, proof_lines)
    proof_lines = collect(proof_lines)
    database = _WatchedRUPDatabase(initial_formula)
    variable_max = maximum(
        (abs(literal)
         for clause in database.clauses for literal in clause);
        init = 0)
    isempty(proof_lines) && error("DRUP trace is empty")
    final_deleting, final_clause = _drup_line(
        last(proof_lines), variable_max)
    !final_deleting && isempty(final_clause) ||
        error("DRUP trace does not end with the empty clause")
    saw_empty = false
    for (line_number, raw_line) in enumerate(proof_lines)
        deleting, clause = _drup_line(raw_line, variable_max)
        deleting && continue
        _is_rup(database, clause) ||
            error("DRUP addition is not RUP at line $line_number")
        _add_clause!(database, clause)
        saw_empty |= isempty(clause)
    end
    saw_empty || error("DRUP trace does not derive the empty clause")
    true
end

end
