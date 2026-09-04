module MethodPlanning

using ..Feasibility: FeasibilityCandidate, CapabilityRequest, SymmetryVerification

export build_method_candidates

_get(record, key, default) = record isa AbstractDict ? get(record, String(key), default) : get(record, key, default)
_required(record, key) = something(_get(record, key, nothing))

const _METHOD_NAMES = Dict(
    "full_diagonalization" => "full diagonalization",
    "lanczos" => "matrix-free Lanczos method",
    "restarted_lanczos" => "restarted Lanczos method",
    "symmetry_resolved_lanczos" => "symmetry-resolved Lanczos method",
    "stabilizer_formalism" => "stabilizer method",
    "dmrg" => "density-matrix renormalization group",
)

"""Build method alternatives from normalized physical capabilities, never a model label.

`capabilities` supplies local Hilbert dimension, particle statistics, conserved
quantities, verified commuting symmetries (bound to the request Hamiltonian), verified
Pauli/stabilizer or commuting-projector structure, topology, locality, and coefficient
domain. `size` supplies the existing FeasibilityCandidate physical-size and solver-control
keywords. No symmetry-sector reduction is assumed without an explicit verified bound.

`available_runtime_capabilities` is a list of implementation records with a method-family
ID, identity, environment, available flag, observable support, and reconstruction support.
External packages and generated implementations use the same records. Missing methods
produce concrete implementation requirements; they do not become executable because a
resource estimate exists. Regenerate candidates after implementation/runtime preparation,
then use `plan_execution` to independently smoke-test every executable alternative.
Non-Krylov package methods require their own memory/work derivation.
"""
function build_method_candidates(capabilities, size; request::CapabilityRequest)
    local_dimension = Int(_required(capabilities, :local_hilbert_dimension))
    local_dimension > 0 || throw(ArgumentError("local Hilbert dimension must be positive"))
    statistics = String(_required(capabilities, :particle_statistics))
    statistics in ("spin", "fermion", "hard_core_boson", "boson", "other") ||
        throw(ArgumentError("particle statistics must be normalized"))
    topology = String(_required(capabilities, :boundary_topology))
    topology in ("torus", "cylinder", "open", "periodic_chain") ||
        throw(ArgumentError("unsupported boundary topology"))
    locality = String(_required(capabilities, :hamiltonian_locality))
    locality in ("finite_range", "long_range", "unspecified") ||
        throw(ArgumentError("Hamiltonian locality must be normalized"))
    coefficients = String(_required(capabilities, :coefficient_domain))
    coefficients in ("real", "complex") || throw(ArgumentError("invalid coefficient domain"))
    conserved = sort!(unique(String.(_get(capabilities, :conserved_quantities, String[]))))
    "particle_number" in conserved && statistics in ("spin", "other") &&
        throw(ArgumentError("fixed-particle structure requires explicit particle statistics"))
    symmetries = _get(capabilities, :verified_commuting_symmetries, SymmetryVerification[])
    all(symmetries) do evidence
        evidence isa SymmetryVerification && evidence.hamiltonian_identity == request.hamiltonian_identity &&
            length(evidence.term_residuals) == request.hamiltonian_term_count &&
            all(<=(evidence.residual_tolerance), evidence.term_residuals) &&
            any(verified -> verified.symmetry_id == evidence.symmetry_id &&
                verified.hamiltonian_identity == evidence.hamiltonian_identity &&
                verified.term_residuals == evidence.term_residuals &&
                verified.term_permutation == evidence.term_permutation, request.verified_symmetries)
    end || throw(ArgumentError("method symmetries must have current Hamiltonian verification"))
    families = ["full_diagonalization", "lanczos", "restarted_lanczos"]
    isempty(symmetries) || push!(families, "symmetry_resolved_lanczos")
    pauli = _get(capabilities, :verified_commuting_pauli_terms, false)
    stabilizer = _get(capabilities, :verified_stabilizer_structure, false)
    projector = _get(capabilities, :verified_commuting_projector_structure, false)
    all(x -> x isa Bool, (pauli, stabilizer, projector)) ||
        throw(ArgumentError("verified structure flags must be Boolean"))
    local_dimension == 2 && (pauli || stabilizer) && push!(families, "stabilizer_formalism")
    locality == "finite_range" && push!(families, "dmrg")
    runtimes = _get(capabilities, :available_runtime_capabilities, [])
    # Additional algorithms require explicit, capability-matched runtime records.
    for runtime in runtimes
        family = String(_required(runtime, :method_family))
        occursin(r"^[a-z][a-z0-9_]*$", family) || throw(ArgumentError("invalid method-family ID"))
        haskey(_METHOD_NAMES, family) && continue
        _get(runtime, :scientifically_applicable, false) || continue
        family in families || push!(families, family)
    end
    candidates = FeasibilityCandidate[]
    requirements = Dict{String,Any}[]
    size_id = String(_required(size, :size_id))
    full_dimension = BigInt(_required(size, :full_hilbert_dimension))
    for family in families
        implementations = filter(runtime -> String(_required(runtime, :method_family)) == family, runtimes)
        isempty(implementations) && (implementations = [Dict{String,Any}()])
        for (index, runtime) in enumerate(implementations)
            identity = String(_get(runtime, :implementation_identity, ""))
            available = _get(runtime, :available, false)
            available isa Bool || throw(ArgumentError("runtime availability must be Boolean"))
            display = String(_get(runtime, :display_name, get(_METHOD_NAMES, family, "")))
            isempty(strip(display)) && throw(ArgumentError("method display name must be nonempty"))
            reconstruction = _get(runtime, :supports_common_basis_reconstruction, false)
            reconstruction isa Bool || throw(ArgumentError("reconstruction support must be Boolean"))
            supported = String.(_get(runtime, :supported_observables, String[]))
            # Real Hamiltonian coefficients do not imply real momentum-sector or
            # reconstruction arrays. Storage follows the implementation's verified
            # representation; unknown representations conservatively retain complex arrays.
            scalar_domain = String(_get(runtime, :representation_scalar_domain, "complex"))
            scalar_domain in ("real", "complex") || throw(ArgumentError("invalid representation scalar domain"))
            scalar_verified = _get(runtime, :representation_scalar_domain_verified, false)
            scalar_verified isa Bool || throw(ArgumentError("representation scalar verification must be Boolean"))
            scalar_domain == "real" && !scalar_verified &&
                throw(ArgumentError("real representation storage requires explicit verification"))
            scalar_bytes = Int(_get(runtime, :bytes_per_amplitude, scalar_domain == "complex" ? 16 : 8))
            scalar_bytes >= (scalar_domain == "complex" ? 16 : 8) ||
                throw(ArgumentError("amplitude storage understates its representation scalar domain"))
            state = isempty(identity) ? :NEEDS_RUN_LOCAL_IMPLEMENTATION :
                available ? :EXECUTABLE : :NEEDS_RUNTIME_ENVIRONMENT
            state == :EXECUTABLE && (!all(in(supported), request.requested_observables) ||
                (request.requires_common_basis_reconstruction && !reconstruction)) && (state = :UNSUPPORTED)
            krylov = family in ("lanczos", "restarted_lanczos", "symmetry_resolved_lanczos")
            memory = _get(runtime, :memory_estimate, nothing)
            work = _get(runtime, :work_estimate, nothing)
            derivation = String(_get(runtime, :estimate_derivation, ""))
            if family == "full_diagonalization"
                memory = something(memory, 3 * full_dimension^2 * scalar_bytes)
                work = something(work, full_dimension^3)
                isempty(derivation) && (derivation = "Three dense matrices require quadratic storage; full diagonalization uses cubic work.")
            elseif !krylov && (memory === nothing || work === nothing || isempty(strip(derivation)))
                state in (:EXECUTABLE, :NEEDS_RUNTIME_ENVIRONMENT) && (state = :ESTIMATE_ONLY)
            end
            source = Symbol(_get(runtime, :implementation_source, "run_local_generated"))
            candidate_id = "$(size_id)-$(family)-$(index)"
            candidate = FeasibilityCandidate(size_id, Tuple(Int.(_required(size, :lattice_size)));
                particle_count = Int(_get(size, :particle_count, 0)),
                shape_family = String(_required(size, :shape_family)),
                commensurability_class = String(_required(size, :commensurability_class)),
                shortest_noncontractible_cycle = _required(size, :shortest_noncontractible_cycle),
                full_hilbert_dimension = full_dimension, largest_sector_dimension = full_dimension,
                krylov_vector_count = Int(_required(size, :krylov_vector_count)),
                stored_state_count = Int(_required(size, :stored_state_count)),
                krylov_iteration_limit = Int(_required(size, :krylov_iteration_limit)),
                candidate_id, method_family = family, implementation_source = source,
                implementation_identity = identity, environment_id = String(_get(runtime, :environment_id, "unresolved-runtime")),
                implementation_available = available && !isempty(identity), executability_state = state,
                supports_common_basis_reconstruction = reconstruction, supports_requested_observables = supported,
                verified_symmetries_used = family == "symmetry_resolved_lanczos" ? [s.symmetry_id for s in symmetries] : String[],
                bytes_per_amplitude = scalar_bytes, uses_krylov_basis = krylov,
                memory_estimate = memory, work_estimate = work,
                estimate_source = memory === nothing && work === nothing ? "vector_storage_formula" : "method_planning_derivation",
                estimate_derivation = derivation)
            push!(candidates, candidate)
            push!(requirements, Dict("candidate_id" => candidate_id, "method_family" => family,
                "display_name" => display, "executability_state" => string(state),
                "requested_observables" => copy(request.requested_observables),
                "common_basis_reconstruction_required" => request.requires_common_basis_reconstruction,
                "implementation_required" => isempty(identity), "independent_smoke_required" => true,
                "boundary_topology" => topology, "hamiltonian_locality" => locality,
                "particle_statistics" => statistics, "conserved_quantities" => conserved,
                "local_hilbert_dimension" => local_dimension, "coefficient_domain" => coefficients,
                "representation_scalar_domain" => scalar_domain,
                "representation_scalar_domain_verified" => scalar_verified,
                "bytes_per_amplitude" => scalar_bytes,
                "verified_commuting_projector_structure" => projector,
                "required_outputs" => "requested observables, residuals, complete basis/sector mappings, and independent small-system checks"))
        end
    end
    return (; candidates, implementation_requirements = requirements)
end

end
