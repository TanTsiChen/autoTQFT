module VerlindeBranches

using LinearAlgebra
using SHA

export evaluate_verlinde_branches

function _permutations(values::Vector{Int})
    output = Vector{Vector{Int}}()
    current = Int[]
    used = falses(length(values))
    function search()
        if length(current) == length(values)
            push!(output, copy(current))
            return
        end
        for index in eachindex(values)
            used[index] && continue
            used[index] = true
            push!(current, values[index])
            search()
            pop!(current)
            used[index] = false
        end
    end
    search()
    return output
end

function _fusion_consistency(fusion::Array{Int,3}, vacuum::Int)
    n = size(fusion, 1)
    identity_residual = maximum(
        max(abs(fusion[vacuum, a, c] - (a == c)),
            abs(fusion[a, vacuum, c] - (a == c)))
        for a in 1:n for c in 1:n
    )
    commutativity_residual = maximum(
        abs(fusion[a, b, c] - fusion[b, a, c])
        for a in 1:n for b in 1:n for c in 1:n
    )
    associativity_residual = maximum(
        abs(
            sum(fusion[a, b, e] * fusion[e, c, d] for e in 1:n) -
            sum(fusion[b, c, e] * fusion[a, e, d] for e in 1:n)
        )
        for a in 1:n for b in 1:n for c in 1:n for d in 1:n
    )
    conjugates = Int[]
    conjugation_consistent = true
    for a in 1:n
        candidates = [b for b in 1:n if fusion[a, b, vacuum] == 1]
        if length(candidates) != 1
            push!(conjugates, 0)
            conjugation_consistent = false
        else
            push!(conjugates, only(candidates))
        end
    end
    if conjugation_consistent
        conjugation_consistent = all(conjugates[conjugates[a]] == a for a in 1:n) &&
                                  all(fusion[a, b, vacuum] == (b == conjugates[a])
                                      for a in 1:n for b in 1:n)
    end
    return (
        identity_object = vacuum,
        identity_residual = identity_residual,
        identity_consistent = identity_residual == 0,
        commutativity_residual = commutativity_residual,
        commutative = commutativity_residual == 0,
        associativity_residual = associativity_residual,
        associative = associativity_residual == 0,
        conjugates = conjugates,
        conjugation_consistent = conjugation_consistent,
    )
end

function _fusion_isomorphism_class(fusion::Array{Int,3}, vacuum::Int)
    n = size(fusion, 1)
    n <= 8 || return nothing
    other_objects = [index for index in 1:n if index != vacuum]
    canonical = nothing
    for tail in _permutations(other_objects)
        order = vcat([vacuum], tail)
        representation = join(
            (string(fusion[order[a], order[b], order[c]])
             for a in 1:n for b in 1:n for c in 1:n),
            ",",
        )
        canonical === nothing || representation < canonical ? (canonical = representation) : nothing
    end
    return bytes2hex(sha256(codeunits(canonical)))
end

"""Evaluate and retain a Verlinde branch for every denominator-safe vacuum row."""
function evaluate_verlinde_branches(
    blind_aligned_s::AbstractMatrix;
    vacuum_candidates = collect(1:size(blind_aligned_s, 1)),
    denominator_tolerance::Real = 1e-10,
    integrality_tolerance::Real = 1e-6,
    imaginary_tolerance::Real = 1e-6,
    negativity_tolerance::Real = 1e-8,
)
    size(blind_aligned_s, 1) == size(blind_aligned_s, 2) || throw(DimensionMismatch("S matrix must be square"))
    n = size(blind_aligned_s, 1)
    n > 0 || throw(ArgumentError("S matrix must be nonempty"))
    denominator_tolerance > 0 || throw(ArgumentError("denominator_tolerance must be positive"))
    integrality_tolerance >= 0 && imaginary_tolerance >= 0 && negativity_tolerance >= 0 ||
        throw(ArgumentError("Verlinde tolerances must be nonnegative"))
    matrix = ComplexF64.(blind_aligned_s)
    candidates = sort!(unique!(Int.(collect(vacuum_candidates))))
    all(index -> 1 <= index <= n, candidates) || throw(ArgumentError("vacuum candidate index is out of range"))
    branches = NamedTuple[]
    unsafe = NamedTuple[]
    for vacuum in candidates
        denominators = matrix[vacuum, :]
        unsafe_columns = findall(value -> abs(value) <= denominator_tolerance, denominators)
        if !isempty(unsafe_columns)
            push!(unsafe, (
                vacuum_index = vacuum,
                reason = :small_verlinde_denominator,
                unsafe_columns = unsafe_columns,
                minimum_denominator = minimum(abs, denominators),
            ))
            continue
        end
        fusion = Array{ComplexF64}(undef, n, n, n)
        rounded = Array{Int}(undef, n, n, n)
        for a in 1:n, b in 1:n, c in 1:n
            value = sum(
                matrix[a, x] * matrix[b, x] * conj(matrix[c, x]) / denominators[x]
                for x in 1:n
            )
            fusion[a, b, c] = value
            rounded[a, b, c] = round(Int, real(value))
        end
        integrality_residual = maximum(abs(fusion[index] - rounded[index]) for index in eachindex(fusion))
        maximum_imaginary_part = maximum(abs, imag.(fusion))
        minimum_real_coefficient = minimum(real, fusion)
        negative_leakage = maximum(max(0.0, -real(value)) for value in fusion)
        nonnegative = negative_leakage <= negativity_tolerance
        consistency = _fusion_consistency(rounded, vacuum)
        isomorphism_class = _fusion_isomorphism_class(rounded, vacuum)
        passed = integrality_residual <= integrality_tolerance &&
                 maximum_imaginary_part <= imaginary_tolerance && nonnegative &&
                 consistency.identity_consistent && consistency.commutative &&
                 consistency.associative && consistency.conjugation_consistent
        push!(branches, (
            vacuum_index = vacuum,
            minimum_denominator = minimum(abs, denominators),
            fusion_coefficients = fusion,
            rounded_fusion_coefficients = rounded,
            integrality_residual = integrality_residual,
            maximum_imaginary_part = maximum_imaginary_part,
            minimum_real_coefficient = minimum_real_coefficient,
            negative_leakage = negative_leakage,
            nonnegative = nonnegative,
            identity_object = consistency.identity_object,
            identity_residual = consistency.identity_residual,
            identity_consistent = consistency.identity_consistent,
            commutativity_residual = consistency.commutativity_residual,
            commutative = consistency.commutative,
            associativity_residual = consistency.associativity_residual,
            associative = consistency.associative,
            conjugates = consistency.conjugates,
            conjugation_consistent = consistency.conjugation_consistent,
            fusion_ring_isomorphism_class = isomorphism_class,
            status = passed ? :pass : :fail,
        ))
    end
    return (
        candidate_vacua = candidates,
        safe_vacua = [branch.vacuum_index for branch in branches],
        branches = branches,
        unsafe_vacua = unsafe,
        all_safe_branches_retained = length(branches) + length(unsafe) == length(candidates),
    )
end

end # module
