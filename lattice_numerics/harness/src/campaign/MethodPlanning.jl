module MethodPlanning

using ..Feasibility: FeasibilityCandidate, CapabilityRequest, SymmetryVerification
using SHA
using TOML
import JSON3

export build_method_candidates, symmetry_evidence_sha256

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

"""Bind a decomposition receipt to complete current-Hamiltonian symmetry evidence."""
function symmetry_evidence_sha256(symmetries::AbstractVector{SymmetryVerification})
    records = [Dict(string(field) => getfield(symmetry, field)
        for field in fieldnames(SymmetryVerification)) for symmetry in sort(collect(symmetries); by = s -> s.symmetry_id)]
    io = IOBuffer()
    TOML.print(io, Dict("symmetries" => records); sorted = true)
    return bytes2hex(sha256(take!(io)))
end

function _decomposition_integer(value)
    value isa Integer && !(value isa Bool) && return BigInt(value)
    value isa AbstractString && occursin(r"^[0-9]+$", value) && return parse(BigInt, value)
    throw(ArgumentError("decomposition dimensions and costs must be exact integers"))
end

function _verified_decomposition(size, runtime, request, symmetries, scalar_bytes, repository_root)
    fallback(reason) = (verified = false, evidence = Dict{String,Any}("status" => reason))
    declaration = _get(size, :symmetry_decomposition, nothing)
    declaration === nothing && return fallback("DECOMPOSITION_EVIDENCE_MISSING")
    repository_root === nothing && return fallback("DECOMPOSITION_EVIDENCE_UNAVAILABLE")
    try
        record = _required(declaration, :record)
        source = _required(declaration, :verification_source)
        Set(keys(record)) == Set(["sector_decomposition_id", "hamiltonian_identity", "size_id",
            "implementation_identity", "full_hilbert_dimension", "verified_symmetries_used",
            "symmetry_evidence_sha256", "sector_bound_verified", "sector_dimensions",
            "largest_sector_dimension", "largest_working_dimension", "representation",
            "common_basis_reconstruction_cost", "bytes_per_amplitude", "stored_state_count"]) ||
            return fallback("DECOMPOSITION_PROOF_INVALID")
        source["artifact_type"] == "validation-report-v1" || return fallback("DECOMPOSITION_PROOF_INVALID")
        relative = source["path"]
        relative isa AbstractString && occursin(
            r"^lattice_numerics/work/[a-z0-9][a-z0-9._-]*/(?:ed|dmrg)/[a-z0-9][a-z0-9._-]*/outputs/[A-Za-z0-9][A-Za-z0-9._/-]*\.json$", relative) &&
            !any(in(("", ".", "..")), split(relative, '/')) || return fallback("DECOMPOSITION_PROOF_INVALID")
        root = realpath(repository_root)
        path = root
        for part in split(relative, '/')
            path = joinpath(path, part)
            islink(path) && return fallback("DECOMPOSITION_PROOF_INVALID")
        end
        isfile(path) || return fallback("DECOMPOSITION_EVIDENCE_UNAVAILABLE")
        raw = read(path)
        bytes2hex(sha256(raw)) == source["sha256"] || return fallback("DECOMPOSITION_PROOF_HASH_MISMATCH")
        report = JSON3.read(String(raw), Dict{String,Any})
        all(report[key] == source[key] for key in ("artifact_id", "artifact_type")) ||
            return fallback("DECOMPOSITION_PROOF_INVALID")
        report["schema_version"] == "validation-report-v1" && report["status"] in ("PASS", "COMPLETED") &&
            report["producer"]["kind"] == "validator" && report["data"]["outcome"] == "PASS" &&
            report["data"]["cross_file_checks_passed"] === true || return fallback("DECOMPOSITION_PROOF_INVALID")
        checker = report["implementation"]["implementation_id"]
        checker isa AbstractString && occursin(r"^[a-z0-9][a-z0-9._-]*$", checker) &&
            checker != _get(runtime, :implementation_identity, "") || return fallback("DECOMPOSITION_NOT_INDEPENDENT")
        any(parent -> any(word -> occursin(word, lowercase(String(parent["artifact_type"]) * " " * String(parent["path"]))),
            ("benchmark", "oracle", "candidate-topology", "candidate_topology")), get(report, "parent_artifacts", [])) &&
            return fallback("DECOMPOSITION_PROOF_INVALID")
        checks = report["data"]["checks"]
        decomposition_checks = filter(check -> check["check_id"] == "complete_symmetry_sector_decomposition_v1", checks)
        reconstruction_checks = filter(check -> check["check_id"] == "common_basis_reconstruction_cost_v1", checks)
        length(decomposition_checks) == 1 && length(reconstruction_checks) == 1 &&
            only(decomposition_checks)["status"] == "PASS" && only(reconstruction_checks)["status"] == "PASS" ||
            return fallback("DECOMPOSITION_PROOF_INVALID")
        # The independent report authenticates the complete observed record. A changed
        # claim cannot grant a smaller dimension by merely retaining a PASS Boolean.
        isequal(only(decomposition_checks)["observed"], record) || return fallback("DECOMPOSITION_RECORD_MISMATCH")
        record["sector_bound_verified"] === true &&
            record["hamiltonian_identity"] == request.hamiltonian_identity &&
            record["size_id"] == _required(size, :size_id) &&
            record["implementation_identity"] == _get(runtime, :implementation_identity, "") &&
            _decomposition_integer(record["bytes_per_amplitude"]) == scalar_bytes &&
            _decomposition_integer(record["stored_state_count"]) == _required(size, :stored_state_count) &&
            record["symmetry_evidence_sha256"] == symmetry_evidence_sha256(symmetries) &&
            sort(String.(record["verified_symmetries_used"])) == sort([s.symmetry_id for s in symmetries]) ||
            return fallback("DECOMPOSITION_BINDING_MISMATCH")
        id = String(record["sector_decomposition_id"])
        occursin(r"^[a-z0-9][a-z0-9._-]*$", id) || return fallback("DECOMPOSITION_PROOF_INVALID")
        full_dimension = _decomposition_integer(record["full_hilbert_dimension"])
        full_dimension == _decomposition_integer(_required(size, :full_hilbert_dimension)) ||
            return fallback("DECOMPOSITION_BINDING_MISMATCH")
        sector_dimensions = [_decomposition_integer(value) for value in values(record["sector_dimensions"])]
        all(id -> id isa AbstractString && occursin(r"^[a-z0-9][a-z0-9._-]*$", id), keys(record["sector_dimensions"])) &&
            !isempty(sector_dimensions) && all(>=(0), sector_dimensions) && sum(sector_dimensions) == full_dimension ||
            return fallback("DECOMPOSITION_DIMENSIONS_INVALID")
        largest_sector = _decomposition_integer(record["largest_sector_dimension"])
        working_dimension = _decomposition_integer(record["largest_working_dimension"])
        largest_sector == maximum(sector_dimensions) && 1 <= largest_sector <= working_dimension <= full_dimension ||
            return fallback("DECOMPOSITION_DIMENSIONS_INVALID")
        cost = record["common_basis_reconstruction_cost"]
        Set(keys(cost)) == Set(["memory_bytes", "work_units"]) || return fallback("DECOMPOSITION_RECONSTRUCTION_INVALID")
        isequal(only(reconstruction_checks)["observed"], cost) || return fallback("DECOMPOSITION_RECONSTRUCTION_INVALID")
        reconstruction_memory = _decomposition_integer(cost["memory_bytes"])
        reconstruction_work = _decomposition_integer(cost["work_units"])
        min(reconstruction_memory, reconstruction_work) >= 0 || return fallback("DECOMPOSITION_RECONSTRUCTION_INVALID")
        representation = String(record["representation"])
        !isempty(strip(representation)) && !occursin(r"[\x00-\x1f\x7f]|(?:^|[\s\"'=])(?:/|~/|[A-Za-z]:[\\/])", representation) ||
            return fallback("DECOMPOSITION_PROOF_INVALID")
        evidence = Dict{String,Any}("status" => "VERIFIED", "verification_source" =>
            Dict(key => source[key] for key in ("artifact_id", "artifact_type", "path", "sha256")),
            "verifier_implementation_identity" => checker, "record" => deepcopy(record))
        return (; verified = true, evidence, id, largest_sector, working_dimension,
            reconstruction_memory, reconstruction_work, representation)
    catch error
        error isa InterruptException && rethrow()
        return fallback("DECOMPOSITION_PROOF_INVALID")
    end
end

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

An optional `size.symmetry_decomposition` contains `record` and a repository-relative
`verification_source` reference to an independently produced validation-report-v1.
With `repository_root`, its byte hash and two passing checks authenticate complete
sector dimensions and reconstruction costs. The record binds the size, Hamiltonian,
implementation, and `symmetry_evidence_sha256`; dimensions sum to the full space.
Missing or mismatched proof preserves full conservative dimensions. Only the symmetry
method consumes the decomposition; common-basis storage retains the existing lower bound.
"""
function build_method_candidates(capabilities, size; request::CapabilityRequest, repository_root = nothing)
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
            decomposition = family == "symmetry_resolved_lanczos" ?
                _verified_decomposition(size, runtime, request, symmetries, scalar_bytes, repository_root) :
                (verified = false, evidence = nothing)
            if decomposition.verified
                # Every sector is processed; a smaller working block does not reduce
                # the complete sector work or erase full common-basis reconstruction.
                complete_work = full_dimension * Int(_required(size, :krylov_iteration_limit)) +
                    (request.requires_common_basis_reconstruction ? decomposition.reconstruction_work : 0)
                work = max(something(work, complete_work), complete_work)
                isempty(derivation) && (derivation = "Sequential independently verified sectors retain all sector work and common-basis reconstruction.")
            end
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
                full_hilbert_dimension = full_dimension,
                largest_sector_dimension = decomposition.verified ? decomposition.largest_sector : full_dimension,
                largest_working_dimension = decomposition.verified ? decomposition.working_dimension : full_dimension,
                sector_bound_verified = family != "symmetry_resolved_lanczos" || decomposition.verified,
                sector_decomposition_id = decomposition.verified ? decomposition.id : nothing,
                sector_decomposition_evidence = decomposition.evidence,
                common_basis_memory_estimate = decomposition.verified ? decomposition.reconstruction_memory : nothing,
                representation = decomposition.verified ? decomposition.representation : "finite_basis",
                resource_strategy = decomposition.verified ? :verified_symmetry_blocks : :direct,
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
                "sector_decomposition_evidence" => decomposition.evidence,
                "verified_commuting_projector_structure" => projector,
                "required_outputs" => "requested observables, residuals, complete basis/sector mappings, and independent small-system checks"))
        end
    end
    return (; candidates, implementation_requirements = requirements)
end

end
