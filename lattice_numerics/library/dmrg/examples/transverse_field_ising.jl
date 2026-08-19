# Runnable educational example for sequential low-energy DMRG.
# Hamiltonian: H = -J sum_<i,j> Sz_i Sz_j - h sum_i Sx_i.
# Lattice: Lx by Ly open rectangular spin-half lattice.
# MPS ordering: x increases first, then y.
# Inputs: Lx Ly J h Dmax E_cut orthogonality_weight.
# Repository path:
# lattice_numerics/library/dmrg/examples/transverse_field_ising.jl
#
# This example prints diagnostics and writes no artifacts. Production code must
# be generated under lattice_numerics/work/ and satisfy a selected workflow
# manifest plus the common execution and artifact contracts.

using ITensors
using ITensorMPS
using Random

let
    length(ARGS) == 7 || error(
        "Expected inputs: Lx Ly J h Dmax E_cut orthogonality_weight",
    )

    Lx = parse(Int, ARGS[1])
    Ly = parse(Int, ARGS[2])
    J = parse(Float64, ARGS[3])
    h = parse(Float64, ARGS[4])
    Dmax = parse(Int, ARGS[5])
    E_cut = parse(Int, ARGS[6])
    orthogonality_weight = parse(Float64, ARGS[7])

    Lx >= 1 || error("Lx must be positive.")
    Ly >= 1 || error("Ly must be positive.")
    isfinite(J) || error("J must be finite.")
    isfinite(h) || error("h must be finite.")
    Dmax >= 2 || error("Dmax must be at least 2.")
    E_cut >= 1 || error("E_cut must be positive.")
    isfinite(orthogonality_weight) && orthogonality_weight > 0 ||
        error("orthogonality_weight must be finite and positive.")

    maximum_sweeps = 20
    svd_cutoff = 1.0e-10
    observer_energy_tolerance = 1.0e-9
    observer_minimum_sweeps = 4
    eigsolve_krylov_dimension = 16
    eigsolve_maximum_iterations = 4
    initial_link_dimension = min(4, Dmax)
    proposed_dimensions = [10, 20, 40, 80, 160, Dmax]
    maximum_dimension_schedule = unique(
        [min(Dmax, dimension) for dimension in proposed_dimensions],
    )
    noise_schedule = [1.0e-6, 1.0e-7, 0.0]

    site_count = Lx * Ly
    site_at = reshape(collect(1:site_count), Lx, Ly)
    sites = siteinds("S=1/2", site_count; conserve_qns=false)

    terms = OpSum()
    interaction_term_count = 0
    field_term_count = 0
    for y in 1:Ly
        for x in 1:Lx
            site = site_at[x, y]
            if x < Lx
                terms += -J, "Sz", site, "Sz", site_at[x + 1, y]
                interaction_term_count += 1
            end
            if y < Ly
                terms += -J, "Sz", site, "Sz", site_at[x, y + 1]
                interaction_term_count += 1
            end
            terms += -h, "Sx", site
            field_term_count += 1
        end
    end

    expected_interaction_terms = (Lx - 1) * Ly + Lx * (Ly - 1)
    interaction_term_count == expected_interaction_terms ||
        error("Unexpected nearest-neighbor interaction count.")
    field_term_count == site_count ||
        error("Unexpected transverse-field term count.")

    H = MPO(terms, sites)
    states = MPS[]
    objective_energies = Float64[]
    physical_energies = Float64[]
    maximum_previous_overlaps = Float64[]

    for discovery_index in 1:E_cut
        rng = MersenneTwister(10_000 + discovery_index)
        initial_state = random_mps(
            rng,
            sites;
            linkdims=initial_link_dimension,
        )
        observer = DMRGObserver(
            ;
            energy_tol=observer_energy_tolerance,
            minsweeps=observer_minimum_sweeps,
        )

        objective_energy, state = if isempty(states)
            dmrg(
                H,
                initial_state;
                nsweeps=maximum_sweeps,
                maxdim=maximum_dimension_schedule,
                cutoff=[svd_cutoff],
                noise=noise_schedule,
                observer=observer,
                eigsolve_krylovdim=eigsolve_krylov_dimension,
                eigsolve_maxiter=eigsolve_maximum_iterations,
                outputlevel=0,
            )
        else
            dmrg(
                H,
                copy(states),
                initial_state;
                weight=orthogonality_weight,
                nsweeps=maximum_sweeps,
                maxdim=maximum_dimension_schedule,
                cutoff=[svd_cutoff],
                noise=noise_schedule,
                observer=observer,
                eigsolve_krylovdim=eigsolve_krylov_dimension,
                eigsolve_maxiter=eigsolve_maximum_iterations,
                outputlevel=0,
            )
        end

        normalize!(state)
        physical_energy = real(inner(state', H, state))
        previous_overlaps = [
            abs(inner(previous_state, state)) for previous_state in states
        ]
        maximum_previous_overlap = isempty(previous_overlaps) ?
            0.0 : maximum(previous_overlaps)

        push!(states, state)
        push!(objective_energies, real(objective_energy))
        push!(physical_energies, physical_energy)
        push!(maximum_previous_overlaps, maximum_previous_overlap)

        println(
            "candidate=$(discovery_index) ",
            "objective_energy=$(objective_energies[end]) ",
            "physical_energy=$(physical_energy) ",
            "maximum_previous_overlap=$(maximum_previous_overlap)",
        )
    end

    all(isfinite, objective_energies) ||
        error("At least one objective energy is not finite.")
    all(isfinite, physical_energies) ||
        error("At least one physical energy is not finite.")

    discovery_indices = collect(eachindex(physical_energies))
    sorted_discovery_indices = sort(
        discovery_indices;
        by=index -> (physical_energies[index], index),
    )

    println("sorted candidates by physical energy:")
    for (sorted_position, discovery_index) in
        enumerate(sorted_discovery_indices)
        println(
            "sorted_position=$(sorted_position) ",
            "discovery_index=$(discovery_index) ",
            "physical_energy=$(physical_energies[discovery_index]) ",
            "objective_energy=$(objective_energies[discovery_index])",
        )
    end
    println(
        "These are finite-Dmax numerical candidates, not a certified complete spectrum.",
    )
end
