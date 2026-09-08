#!/usr/bin/env julia
# Engineering-only profiler for C4 bounded-membership candidates.
#
# This program emits NO scientific verdict and never calls a database writer.
# Its purpose is to compare candidate degree, localization exponent, and
# generator-core size before selecting a replayable proof-extraction route.
# When an explicit scratch directory is supplied, it may try witness extraction
# and replay there, but the aggregate status remains NO_GLOBAL_VERDICT.
#
# Usage:
#   julia --project=prototype/jl prototype/jl/c4_candidate_profile.jl slice <spec.json>
#   julia --project=prototype/jl prototype/jl/c4_candidate_profile.jl strata <spec.json>
#   julia --project=prototype/jl prototype/jl/c4_candidate_profile.jl basis <spec.json>
#   julia --project=prototype/jl prototype/jl/c4_candidate_profile.jl basis_slices <spec.json>
#   julia --project=prototype/jl prototype/jl/c4_candidate_profile.jl bridge <spec.json>
#
# Configuration:
#   AUTOTQFT_C4_PROFILE_DEGREE_BOUNDS=2,3,4,6,8
#   AUTOTQFT_C4_PROFILE_SMAX=64
#   AUTOTQFT_C4_PROFILE_SLICE=all|power|compact_power|toric_power|toric_all_m1|toric_full_determinant|rabinowitsch|coordinate
#   AUTOTQFT_C4_PROFILE_STRATA=both|product|per_pivot
#   AUTOTQFT_C4_PROFILE_PIVOTS=<optional comma-separated pivot indices>
#   AUTOTQFT_C4_PROFILE_ALLOW_ALTERNATIVE_PIVOTS=0|1
#   AUTOTQFT_C4_PROFILE_REFINE=0|1
#   AUTOTQFT_C4_PROFILE_DDMIN=0|1
#   AUTOTQFT_C4_PROFILE_DDMIN_PROBES=64
#   AUTOTQFT_C4_PROFILE_SEARCH=geometric_prefix|term_count_windows|priority_only
#   AUTOTQFT_C4_PROFILE_WINDOW=2048
#   AUTOTQFT_C4_PROFILE_MAX_GENERATORS=<optional geometric-prefix cap>
#   AUTOTQFT_C4_BOUNDED_GB=std|slimgb
#   AUTOTQFT_C4_BOUNDED_STAGE_BUDGET=<whole bounded-candidate seconds; 0 disables>
#   AUTOTQFT_C4_PROFILE_PIVOT_LOCAL=0|1
#   AUTOTQFT_C4_PROFILE_STRATA_PRESOLVE=0|1
#   AUTOTQFT_C4_PROFILE_BASIS_RETAIN=<optional comma-separated candidate rows>
#   AUTOTQFT_C4_PROFILE_BASIS_DIRECT_ONLY=0|1
#   AUTOTQFT_C4_PROFILE_BASIS_HINT=<basis profile containing exact candidate hits>
#   AUTOTQFT_C4_PROFILE_BASIS_MAX_COMBINATIONS=10000
#   AUTOTQFT_C4_PROFILE_BASIS_SLICE_PIVOTS=<optional product-zero pivot indices>
#   AUTOTQFT_C4_PROFILE_BRIDGE_PIVOTS=<comma-separated old-chart zero pivots>
#   AUTOTQFT_C4_PROFILE_BRIDGE_PRESOLVE=0|1
#   AUTOTQFT_C4_PROFILE_INCLUDE_INDICES=0|1
#   AUTOTQFT_C4_PROFILE_EXTRACT_DIR=<optional scratch directory>
#   AUTOTQFT_C4_PROFILE_HINT=<optional prior profile; revalidated before use>
#   RESULTS_JSON=<optional output path>

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
using .Solve, .GaugeClasses
import JSON, Singular, Nemo

function _positive_ints(name::String, default)
    raw = strip(get(ENV, name, ""))
    vals = isempty(raw) ? collect(Int, default) : parse.(Int, split(raw, ","))
    isempty(vals) && error("$name must not be empty")
    any(v -> v <= 0, vals) && error("$name must contain positive integers")
    length(vals) == length(unique(vals)) ||
        error("$name must not contain duplicates")
    vals
end

function _load_ring(path::String)
    raw = JSON.parsefile(path)
    spec = if haskey(raw, "payload") && haskey(raw["payload"], "object")
        raw["payload"]["object"]
    elseif haskey(raw, "object")
        raw["object"]
    else
        raw
    end
    labels = String.(spec["labels"])
    unit = String(spec["unit"])
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in spec["N"]
        Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4])
    end
    ring = String(get(spec, "ring", replace(basename(path), ".json" => "")))
    if haskey(raw, "id") && occursin(":", String(raw["id"]))
        ring = first(split(last(split(String(raw["id"]), ":"; limit = 2)),
                           "/"; limit = 2))
    end
    (ring = ring, labels = labels, unit = unit, Nd = Nd)
end

function _progress(name::String)
    (event, db, k, s, seconds) -> begin
        println("profile obligation=", name, " event=", event,
                " db=", db, " generators=", k,
                startswith(event, "done") ?
                    " s=$(s) seconds=$(round(seconds; digits = 3))" : "")
        flush(stdout)
    end
end

function _candidate(name::String, R, gens, b, priority, degree_bounds, smax)
    t0 = time()
    bounded_gb = get(ENV, "AUTOTQFT_C4_BOUNDED_GB", "std")
    bounded_gb in ("std", "slimgb") ||
        error("AUTOTQFT_C4_BOUNDED_GB must be std or slimgb")
    hint_path = get(ENV, "AUTOTQFT_C4_PROFILE_HINT", "")
    if !isempty(hint_path)
        prior = JSON.parsefile(hint_path)
        matches = [row for row in get(prior, "obligations", Any[])
                   if get(row, "name", "") == name &&
                      get(row, "candidate_found", false)]
        length(matches) == 1 ||
            error("profile hint must contain exactly one candidate for $name")
        hint = matches[1]
        Int(hint["total_generators"]) == length(gens) ||
            error("profile hint generator cardinality mismatch")
        db = Int(hint["degree_bound"])
        db in degree_bounds ||
            error("profile hint degree bound is outside the requested ladder")
        indices = Int.(hint["generator_indices"])
        (!isempty(indices) && all(i -> i in eachindex(gens), indices)) ||
            error("profile hint generator index is out of range")
        method = String(get(hint, "candidate_method", "bounded_gb"))
        hinted_s = Int(hint["exponent"])
        s = if method == "direct_monomial"
            direct = Solve.Witness._direct_monomial_membership(
                R, gens, b, smax; indices = indices,
                required_power = hinted_s)
            direct === nothing ? nothing : direct.s
        elseif method == "direct_localized_pair"
            direct = Solve.Witness._direct_localized_pair_membership(
                R, gens, b, smax; indices = indices,
                required_power = hinted_s)
            direct === nothing ? nothing : direct.s
        elseif method == "bounded_gb"
            Solve.Witness._bounded_membership_probe(
                R, gens[indices], b, smax, db, bounded_gb)
        else
            error("profile hint has an unsupported candidate method")
        end
        s == hinted_s ||
            error("profile hint failed exact candidate revalidation")
        row = Dict{String,Any}(
            "name" => name, "candidate_found" => true,
            "candidate_method" => method,
            "degree_bound" => db, "exponent" => s,
            "selected_generators" => length(indices),
            "total_generators" => length(gens),
            "generator_indices" => sort!(unique(indices)),
            "bounded_gb_engine" => bounded_gb,
            "hint_revalidated" => true,
            "seconds" => round(time() - t0; digits = 3))
        ddmin = get(ENV, "AUTOTQFT_C4_PROFILE_DDMIN", "0")
        ddmin in ("0", "1") ||
            error("AUTOTQFT_C4_PROFILE_DDMIN must be 0 or 1")
        if ddmin == "1" && length(indices) > 1
            max_probes = parse(
                Int, get(ENV, "AUTOTQFT_C4_PROFILE_DDMIN_PROBES", "64"))
            dt0 = time()
            compact = Solve.Witness._compact_membership_core(
                R, gens, b, smax, db, indices, s;
                max_probes = max_probes, gb_engine = bounded_gb,
                progress = _progress(name))
            row["pre_ddmin_selected_generators"] = length(indices)
            row["selected_generators"] = length(compact.indices)
            row["generator_indices"] = sort!(collect(Int, compact.indices))
            row["exponent"] = compact.s
            row["ddmin_probes"] = compact.probes
            row["ddmin_seconds"] = round(time() - dt0; digits = 3)
        end
        return row
    end
    search = get(ENV, "AUTOTQFT_C4_PROFILE_SEARCH", "geometric_prefix")
    search in ("geometric_prefix", "term_count_windows", "priority_only") ||
        error("AUTOTQFT_C4_PROFILE_SEARCH is unsupported")
    window = parse(Int, get(ENV, "AUTOTQFT_C4_PROFILE_WINDOW", "2048"))
    window > 0 || error("AUTOTQFT_C4_PROFILE_WINDOW must be positive")
    max_raw = strip(get(ENV, "AUTOTQFT_C4_PROFILE_MAX_GENERATORS", ""))
    maximum_generators =
        isempty(max_raw) ? typemax(Int) : parse(Int, max_raw)
    maximum_generators > 0 ||
        error("AUTOTQFT_C4_PROFILE_MAX_GENERATORS must be positive")
    stage_budget = parse(
        Int, get(ENV, "AUTOTQFT_C4_BOUNDED_STAGE_BUDGET", "0"))
    stage_budget >= 0 ||
        error("AUTOTQFT_C4_BOUNDED_STAGE_BUDGET must be nonnegative")
    budget_exhausted = false
    hit = try
        Solve.Witness.bounded_membership_candidate(
            R, gens; bub = b, smax = smax,
            degree_bounds = degree_bounds,
            generator_core_strategy = "term_count_geometric_prefix",
            generator_core_threshold = 4096,
            core_priority = priority, search_strategy = search,
            window_size = window,
            maximum_generators = maximum_generators,
            gb_engine = bounded_gb,
            stage_budget_seconds = stage_budget,
            progress = _progress(name))
    catch err
        if err isa Solve.Witness.BoundedProbeBudgetExceeded
            budget_exhausted = true
            println(
                "profile obligation=", name,
                " event=stage_budget_exhausted seconds=",
                stage_budget)
            flush(stdout)
            nothing
        else
            rethrow()
        end
    end
    row = Dict{String,Any}(
        "name" => name, "candidate_found" => hit !== nothing,
        "total_generators" => length(gens),
        "candidate_search" => search,
        "candidate_window" => window,
        "maximum_generators" =>
            maximum_generators == typemax(Int) ? nothing :
            maximum_generators,
        "bounded_gb_engine" => bounded_gb,
        "bounded_stage_budget_seconds" => stage_budget,
        "bounded_stage_budget_exhausted" => budget_exhausted,
        "seconds" => round(time() - t0; digits = 3))
    if hit !== nothing
        row["candidate_method"] = hit.method
        row["degree_bound"] = hit.degBound
        row["exponent"] = hit.s
        row["selected_generators"] = hit.selected
        selected_indices = hit.indices
        refine = get(ENV, "AUTOTQFT_C4_PROFILE_REFINE", "0")
        refine in ("0", "1") ||
            error("AUTOTQFT_C4_PROFILE_REFINE must be 0 or 1")
        if refine == "1" && hit.selected > 1
            order = hit.indices
            required = max(1, length(unique(priority)))
            hi = length(order)
            hi_s = hit.s
            lo = required
            rt0 = time()
            function probe(k)
                pt0 = time()
                s = Solve.Witness._bounded_membership_probe(
                    R, gens[order[1:k]], b, smax, hit.degBound,
                    bounded_gb)
                println("profile obligation=", name, " event=refine",
                        " db=", hit.degBound, " generators=", k,
                        " s=", s, " seconds=", round(time() - pt0; digits = 3))
                flush(stdout)
                s
            end
            lo_s = lo == hi ? hi_s : probe(lo)
            if lo_s !== nothing
                hi = lo
                hi_s = lo_s
            else
                while hi - lo > 1
                    mid = (lo + hi) ÷ 2
                    mid_s = probe(mid)
                    if mid_s === nothing
                        lo = mid
                    else
                        hi = mid
                        hi_s = mid_s
                    end
                end
            end
            row["geometric_selected_generators"] = hit.selected
            row["selected_generators"] = hi
            row["exponent"] = hi_s
            selected_indices = order[1:hi]
            row["refinement_seconds"] =
                round(time() - rt0; digits = 3)
        end
        ddmin = get(ENV, "AUTOTQFT_C4_PROFILE_DDMIN", "0")
        ddmin in ("0", "1") ||
            error("AUTOTQFT_C4_PROFILE_DDMIN must be 0 or 1")
        if ddmin == "1" && length(selected_indices) > 1
            max_probes = parse(
                Int, get(ENV, "AUTOTQFT_C4_PROFILE_DDMIN_PROBES", "64"))
            max_probes > 0 ||
                error("AUTOTQFT_C4_PROFILE_DDMIN_PROBES must be positive")
            active = collect(selected_indices)
            active_s = Int(row["exponent"])
            granularity = 2
            probes = 0
            dt0 = time()
            while length(active) > 1 && probes < max_probes
                nchunks = min(granularity, length(active))
                bounds = [floor(Int, (j - 1) * length(active) / nchunks) + 1
                          for j in 1:nchunks]
                push!(bounds, length(active) + 1)
                reduced = false
                for j in 1:nchunks
                    probes >= max_probes && break
                    lo, hi = bounds[j], bounds[j + 1] - 1
                    removed = Set(active[lo:hi])
                    trial = [i for i in active if !(i in removed)]
                    isempty(trial) && continue
                    pt0 = time()
                    s = Solve.Witness._bounded_membership_probe(
                        R, gens[trial], b, smax, hit.degBound,
                        bounded_gb)
                    probes += 1
                    println("profile obligation=", name, " event=ddmin",
                            " db=", hit.degBound, " generators=", length(trial),
                            " removed=", length(removed), " s=", s,
                            " seconds=", round(time() - pt0; digits = 3))
                    flush(stdout)
                    if s !== nothing
                        active = trial
                        active_s = s
                        granularity = max(2, granularity - 1)
                        reduced = true
                        break
                    end
                end
                if !reduced
                    granularity >= length(active) && break
                    granularity = min(length(active), 2 * granularity)
                end
            end
            row["pre_ddmin_selected_generators"] =
                length(selected_indices)
            row["selected_generators"] = length(active)
            row["exponent"] = active_s
            selected_indices = active
            row["ddmin_probes"] = probes
            row["ddmin_seconds"] = round(time() - dt0; digits = 3)
        end
        include_indices = get(ENV, "AUTOTQFT_C4_PROFILE_INCLUDE_INDICES", "0")
        include_indices in ("0", "1") ||
            error("AUTOTQFT_C4_PROFILE_INCLUDE_INDICES must be 0 or 1")
        extract_dir = get(ENV, "AUTOTQFT_C4_PROFILE_EXTRACT_DIR", "")
        if include_indices == "1" || !isempty(extract_dir)
            row["generator_indices"] = sort!(collect(Int, selected_indices))
        end
    end
    row
end

function _render_reduced(red, kept::Vector{Int})
    S, ys = Singular.polynomial_ring(
        Singular.QQ, ["y$j" for j in eachindex(kept)]; ordering = :lex)
    remap = Dict{Int,Int}(i => j for (j, i) in enumerate(kept))
    buf = zeros(Int, length(kept))
    sgens = Vector{typeof(zero(S))}(undef, length(red))
    for (k, p) in enumerate(red)
        B = Singular.MPolyBuildCtx(S)
        for (m, c) in p
            fill!(buf, 0)
            for (v, e) in m
                buf[remap[v]] = e
            end
            Singular.push_term!(B, Singular.QQ(c), buf)
        end
        sgens[k] = Singular.finish(B)
    end
    (ring = S, vars = ys, gens = sgens)
end

"""Canonical exact signature modulo a nonzero rational scalar.

This is profiler-only accounting: two generators with the same signature
generate the same principal ideal, so retaining both is algebraically redundant.
"""
function _generator_signature(p)
    terms = sort!(collect(p); by = t -> t[1])
    isempty(terms) && return ""
    c0 = terms[1][2]
    io = IOBuffer()
    for (m, c) in terms
        write(io, string(c / c0), ":")
        for (v, e) in m
            write(io, string(v), "^", string(e), ",")
        end
        write(io, ";")
    end
    String(take!(io))
end

function _strip_m1_unit_content(p, units::Set{Int})
    terms = sort!(collect(p); by = t -> t[1])
    isempty(terms) && return p
    common = Dict{Int,Int}()
    for (v, e) in terms[1][1]
        v in units && (common[v] = e)
    end
    for (m, _) in Iterators.drop(terms, 1)
        exponents = Dict(m)
        for v in collect(Base.keys(common))
            common[v] = min(common[v], get(exponents, v, 0))
            common[v] == 0 && delete!(common, v)
        end
    end
    isempty(common) && return p
    q = Solve.Presolve.SP()
    for (m, c) in terms
        reduced = Solve.Presolve.SM([
            (v, e - get(common, v, 0)) for (v, e) in m
            if e - get(common, v, 0) != 0])
        q[reduced] = c
    end
    q
end

function _compact_localized_generators(red, units::Set{Int})
    seen = Set{String}()
    out = Solve.Presolve.SP[]
    for p in red
        q = _strip_m1_unit_content(p, units)
        signature = _generator_signature(q)
        signature in seen && continue
        push!(seen, signature)
        push!(out, q)
    end
    out
end

function _coordinate_localized_system(red, kept::Vector{Int}, units::Set{Int})
    compact = Solve._compact_reduced_generators(red, kept)
    unit_positions = [j for (j, i) in enumerate(kept) if i in units]
    reduced_nvars = length(kept)
    total_nvars = reduced_nvars + length(unit_positions)
    names = vcat(["y$j" for j in 1:reduced_nvars],
                 ["z$j" for j in eachindex(unit_positions)])
    R, vars = Singular.polynomial_ring(
        Singular.QQ, names; ordering = :degrevlex)
    gens = [Solve._singular_sparse_poly(R, p, total_nvars) for p in compact]
    for (j, position) in enumerate(unit_positions)
        push!(gens, vars[reduced_nvars + j] * vars[position] - one(R))
    end
    (ring = R, vars = vars, gens = gens,
     factor_count = length(unit_positions), reduced_nvars = reduced_nvars)
end

function _profile_gauge_complement(keys, labels, unit, Nc)
    raw = strip(get(ENV, "AUTOTQFT_C4_PROFILE_GAUGE_COMPLEMENT", ""))
    isempty(raw) && return nothing
    complement = sort!(unique(parse.(Int, split(raw, ","))))
    full = Solve.c4_gauge_basis(keys, labels, unit, Nc, complement)
    (complement = complement, full = full)
end

function _extract_slice!(
        row::Dict{String,Any}, reduced, lambda, trace, kept, units,
        labels, unit, Nc, smax; gauge_complement = nothing)
    outdir = get(ENV, "AUTOTQFT_C4_PROFILE_EXTRACT_DIR", "")
    (isempty(outdir) || !get(row, "candidate_found", false)) && return
    mkpath(outdir)
    filename = "slice_empty.json"
    path = joinpath(outdir, filename)
    t0 = time()
    extraction = Dict{String,Any}("file" => filename, "replayed" => false)
    try
        ref = Solve.Witness.emit_localized_empty(
            path, reduced.ring, reduced.gens; lambda = lambda,
            trace = trace, kept = kept, units = units, gauge_fixed = true,
            saturation = Int(row["exponent"]) > 0 ? "localization" : "none",
            smax = smax, degBound = Int(row["degree_bound"]),
            generator_core_strategy = "term_count_geometric_prefix",
            generator_core_threshold = 4096,
            exact_core = Int.(row["generator_indices"]),
            exact_power = Int(row["exponent"]),
            gauge_complement = gauge_complement,
            bounded_gb_engine = String(get(
                row, "bounded_gb_engine", "std")))
        GC.gc(true)
        replay = Solve.Witness.replay_pentagon(path, labels, unit, Nc)
        extraction["replayed"] = get(replay, "replayed", false)
        extraction["reference"] = ref
        extraction["checks"] = get(replay, "checks", Dict{String,Any}())
    catch err
        extraction["error"] = sprint(showerror, err)
    end
    extraction["seconds"] = round(time() - t0; digits = 3)
    row["witness_extraction"] = extraction
end

function _slice_profile(ring, labels, unit, Nc, degree_bounds, smax)
    route = get(ENV, "AUTOTQFT_C4_PROFILE_SLICE", "all")
    route in ("all", "power", "compact_power", "toric_power",
              "toric_all_m1", "toric_full_determinant",
              "rabinowitsch", "coordinate") ||
        error("AUTOTQFT_C4_PROFILE_SLICE is unsupported")
    keys = Solve.pentagon_keys(labels, unit, Nc)
    explicit = _profile_gauge_complement(keys, labels, unit, Nc)
    fixed = explicit === nothing ?
            Solve.gauge_fixed_keys(keys, labels, unit, Nc) : explicit.full
    _, _, _, gens = Solve.pentagon_system(labels, unit, Nc, keys, fixed)
    units = Solve.m1_unit_keys(keys)
    red, trace, inconsistent, finished =
        Solve._presolve_reduce(
            gens, length(keys); units = units,
            localized_monomial_zeros =
                !(route in (
                    "toric_power", "toric_all_m1",
                    "toric_full_determinant")))
    inconsistent &&
        error("presolve contradiction flag is not a candidate certificate")
    kept = sort!(collect(setdiff(Set(eachindex(keys)),
                                 Set(t[1] for t in trace))))
    isempty(kept) && error("slice profiler requires at least one kept variable")
    obligations = Dict{String,Any}[]
    if route in ("all", "power")
        reduced = _render_reduced(red, kept)
        lambda = one(reduced.ring)
        for (j, i) in enumerate(kept)
            i in units && (lambda *= reduced.vars[j])
        end
        row = _candidate(
            "localized_slice_power", reduced.ring, reduced.gens, lambda,
            Int[], degree_bounds, smax)
        _extract_slice!(
            row, reduced, lambda, trace, kept, units,
            labels, unit, Nc, smax;
            gauge_complement =
                explicit === nothing ? nothing : explicit.complement)
        push!(obligations, row)
        GC.gc(true)
    end
    compact_count = nothing
    if route == "compact_power"
        compact = _compact_localized_generators(red, units)
        compact_count = length(compact)
        reduced = _render_reduced(compact, kept)
        lambda = one(reduced.ring)
        for (j, i) in enumerate(kept)
            i in units && (lambda *= reduced.vars[j])
        end
        row = _candidate(
            "localized_slice_compact_power", reduced.ring, reduced.gens,
            lambda, Int[], degree_bounds, smax)
        row["localized_equivalence"] =
            "strip_common_m1_unit_content_then_scalar_deduplicate"
        push!(obligations, row)
        GC.gc(true)
    end
    toric_stats = nothing
    if route in (
            "toric_power", "toric_all_m1", "toric_full_determinant")
        compact = Solve._compact_reduced_generators(red, kept)
        remap = Dict(old => new for (new, old) in enumerate(kept))
        base_units = Set(remap[i] for i in kept if i in units)
        determinant_data = nothing
        branches = nothing
        localized = nothing
        toric = nothing
        if route == "toric_full_determinant"
            analysis = Solve._toric_full_determinant_analysis(
                red, trace, kept, length(keys), units,
                keys, labels, unit, Nc)
            determinant_data = analysis.determinants
            localized = analysis.localized
            toric = analysis.toric
            branches = analysis.branches
        elseif route == "toric_all_m1"
            m1_conditions = Solve._localized_m1_conditions(
                trace, kept, length(keys), units)
            localized = Solve._toric_localize_conditions(
                compact, m1_conditions, base_units, length(kept))
            toric = Solve._toric_localized_sparse_system(
                localized.gens, localized.nvars, localized.units)
        else
            toric = Solve._toric_localized_sparse_system(
                compact, length(kept), base_units)
        end
        toric_stats = Dict{String,Any}(
            "localization_scope" =>
                localized === nothing ? "kept_m1_units" :
                route == "toric_full_determinant" ?
                "all_associator_determinants" : "all_m1_units",
            "localization_factors" =>
                localized === nothing ? nothing : localized.factor_count,
            "m1_localization_factors" =>
                localized === nothing ? nothing :
                route == "toric_full_determinant" ?
                length(Solve._localized_m1_conditions(
                    trace, kept, length(keys), units)) :
                localized.factor_count,
            "determinant_localization_factors" =>
                determinant_data === nothing ?
                nothing : length(determinant_data.polynomials),
            "determinant_blocks" =>
                determinant_data === nothing ?
                nothing : length(determinant_data.polynomials),
            "determinant_block_sizes" =>
                determinant_data === nothing ?
                nothing : determinant_data.block_sizes,
            "residual_localization_factors" =>
                localized === nothing ?
                nothing : localized.residual_factor_count,
            "monomial_localization_variables" =>
                localized === nothing ?
                nothing : localized.monomial_unit_variables,
            "applicable" => toric.applicable,
            "inconsistent_character_system" => toric.inconsistent,
            "unit_variables" => toric.unit_variables,
            "unit_binomials" => toric.unit_binomials,
            "lattice_rows" => toric.lattice_rows,
            "lattice_basis_fallback" => toric.lattice_basis_fallback,
            "full_transform_maximum" =>
                string(toric.full_transform_maximum),
            "unit_rank" => toric.unit_rank,
            "torsion_invariants" => toric.torsion_invariants,
            "free_unit_variables" => toric.free_unit_variables,
            "input_nonunit_variables" => toric.input_nonunit_variables,
            "nonunit_variables" => toric.nonunit_variables,
            "zero_eliminations" => toric.zero_eliminations,
            "post_toric_inconsistent_flag" =>
                toric.post_toric_inconsistent_flag,
            "compact_generators" => toric.compact_generators,
            "transformed_generators" => toric.transformed_generators,
            "structural_generators" => length(toric.structural_indices))
        if branches !== nothing
            toric_stats["branch_variables"] =
                branches.branch_variables
            toric_stats["branch_count"] =
                length(branches.branches)
            toric_stats["closed_branches"] = branches.closed
            toric_stats["surviving_branches"] = branches.survivors
            toric_stats["branch_cover_certified_candidate"] =
                branches.certified
            toric_stats["branch_closure_methods"] = Dict(
                method => count(
                    row -> row.closed && row.method == method,
                    branches.branches)
                for method in sort!(unique(
                    String(row.method)
                    for row in branches.branches
                    if row.closed && row.method !== nothing)))
        end
        exact_closed =
            toric.inconsistent ||
            (branches !== nothing && branches.certified)
        if exact_closed
            row = Dict{String,Any}(
                "name" => "localized_slice_toric_full_determinant",
                "candidate_found" => true,
                "candidate_method" => toric.inconsistent ?
                    "exact_character_inconsistency" :
                    "exact_zero_nonzero_branch_cover",
                "total_generators" => toric.transformed_generators,
                "branches" => branches === nothing ?
                    1 : length(branches.branches),
                "closed_branches" => branches === nothing ?
                    1 : branches.closed,
                "seconds" => 0.0)
            row["localized_equivalence"] =
                "trace_propagated_full_associator_determinant_rabinowitsch_then_smith_profiler_only"
            push!(obligations, row)
        elseif toric.applicable
            rendered = _render_reduced(
                toric.gens, collect(1:toric.nvars))
            lambda = prod(
                (rendered.vars[i] for i in sort!(collect(toric.units)));
                init = one(rendered.ring))
            row = _candidate(
                route == "toric_full_determinant" ?
                "localized_slice_toric_full_determinant" :
                route == "toric_all_m1" ?
                "localized_slice_toric_all_m1" :
                "localized_slice_toric_power",
                rendered.ring, rendered.gens,
                lambda, toric.structural_indices, degree_bounds, smax)
            row["localized_equivalence"] =
                route == "toric_full_determinant" ?
                "trace_propagated_full_associator_determinant_rabinowitsch_then_smith_profiler_only" :
                route == "toric_all_m1" ?
                "trace_propagated_all_m1_rabinowitsch_then_smith_profiler_only" :
                "smith_normal_form_on_unit_binomials_profiler_only"
            push!(obligations, row)
        end
        GC.gc(true)
    end
    factor_count = nothing
    if route in ("all", "rabinowitsch")
        localized = Solve._localized_presolve_system(
            red, trace, kept, length(keys), units; ordering = :degrevlex)
        factor_count = localized.factor_count
        structural_start = length(localized.gens) - localized.factor_count + 1
        structural = structural_start <= length(localized.gens) ?
                     collect(structural_start:length(localized.gens)) : Int[]
        push!(obligations, _candidate(
            "localized_slice_rabinowitsch", localized.ring, localized.gens,
            one(localized.ring), structural, degree_bounds, smax))
        GC.gc(true)
    end
    coordinate_factor_count = nothing
    if route in ("all", "coordinate")
        localized = _coordinate_localized_system(red, kept, units)
        coordinate_factor_count = localized.factor_count
        structural_start = length(localized.gens) - localized.factor_count + 1
        structural = structural_start <= length(localized.gens) ?
                     collect(structural_start:length(localized.gens)) : Int[]
        push!(obligations, _candidate(
            "localized_slice_coordinate_inverses",
            localized.ring, localized.gens, one(localized.ring), structural,
            degree_bounds, smax))
        GC.gc(true)
    end
    Dict{String,Any}(
        "mode" => "slice",
        "gauge_complement_indices" =>
            explicit === nothing ? nothing : explicit.complement,
        "presolve" => Dict{String,Any}(
            "original_variables" => length(keys),
            "kept_variables" => length(kept),
            "original_generators" => length(gens),
            "reduced_generators" => length(red),
            "scalar_unique_generators" =>
                length(Set(_generator_signature(p) for p in red)),
            "localized_unit_content_unique_generators" =>
                compact_count,
            "compact_localized_generators" => compact_count,
            "finished" => finished,
            "kept_m1_unit_variables" => count(i -> i in units, kept),
            "rabinowitsch_factors" => factor_count,
            "coordinate_inverse_factors" => coordinate_factor_count),
        "toric" => toric_stats,
        "obligations" => obligations)
end

function _extract_stratum!(
        row::Dict{String,Any}, filename::String, R, gens, bubble, priority,
        labels, unit, Nc, smax; system::String, gauge_fixed::Bool,
        pivot_index = nothing, context_extra = Dict{String,Any}())
    outdir = get(ENV, "AUTOTQFT_C4_PROFILE_EXTRACT_DIR", "")
    (isempty(outdir) || !get(row, "candidate_found", false)) && return
    mkpath(outdir)
    path = joinpath(outdir, filename)
    t0 = time()
    extraction = Dict{String,Any}("file" => filename, "replayed" => false)
    try
        ref = Solve.Witness.emit_empty(
            path, R, gens; bub = bubble, smax = smax, system = system,
            gauge_fixed = gauge_fixed, pivot_index = pivot_index,
            degBound = Int(row["degree_bound"]),
            generator_core_strategy = "term_count_geometric_prefix",
            generator_core_threshold = 4096,
            core_priority = priority,
            exact_core = Int.(row["generator_indices"]),
            exact_power = Int(row["exponent"]),
            bounded_gb_engine = String(get(
                row, "bounded_gb_engine", "std")),
            context_extra = context_extra)
        GC.gc(true)
        replay = Solve.Witness.replay_pentagon(path, labels, unit, Nc)
        extraction["replayed"] = get(replay, "replayed", false)
        extraction["reference"] = ref
        extraction["checks"] = get(replay, "checks", Dict{String,Any}())
    catch err
        extraction["error"] = sprint(showerror, err)
    end
    extraction["seconds"] = round(time() - t0; digits = 3)
    row["witness_extraction"] = extraction
end

function _strata_profile(ring, labels, unit, Nc, degree_bounds, smax)
    route = get(ENV, "AUTOTQFT_C4_PROFILE_STRATA", "both")
    route in ("both", "product", "per_pivot") ||
        error("AUTOTQFT_C4_PROFILE_STRATA must be both, product, or per_pivot")
    keys = Solve.pentagon_keys(labels, unit, Nc)
    units = Solve.m1_unit_keys(keys)
    explicit = _profile_gauge_complement(keys, labels, unit, Nc)
    fixed_all = explicit === nothing ?
                Solve.gauge_fixed_keys(keys, labels, unit, Nc) : explicit.full
    fixed_m1 = [i for i in fixed_all if i in units]
    gauge_complement = explicit === nothing ?
                       [i for i in fixed_all if !(i in units)] :
                       explicit.complement
    fixed = copy(gauge_complement)
    pivot_filter_raw = strip(get(ENV, "AUTOTQFT_C4_PROFILE_PIVOTS", ""))
    if !isempty(pivot_filter_raw)
        route == "per_pivot" ||
            error("AUTOTQFT_C4_PROFILE_PIVOTS is valid only for per_pivot profiling")
        pivot_filter = Set(parse.(Int, split(pivot_filter_raw, ",")))
        allow_alternatives =
            get(ENV, "AUTOTQFT_C4_PROFILE_ALLOW_ALTERNATIVE_PIVOTS", "0")
        allow_alternatives in ("0", "1") ||
            error("AUTOTQFT_C4_PROFILE_ALLOW_ALTERNATIVE_PIVOTS must be 0 or 1")
        allowed = allow_alternatives == "1" ?
                  Set(i for i in eachindex(keys) if !(i in units)) :
                  Set(fixed)
        issubset(pivot_filter, allowed) ||
            error("AUTOTQFT_C4_PROFILE_PIVOTS contains an inadmissible pivot")
        fixed = sort!(collect(pivot_filter))
        if allow_alternatives == "1" &&
           explicit === nothing &&
           !isempty(get(ENV, "AUTOTQFT_C4_PROFILE_EXTRACT_DIR", ""))
            error("alternative-pivot profiling does not emit current-scope witnesses")
        end
    end
    R, vars, U, gens = Solve.pentagon_system(
        labels, unit, Nc, keys, fixed_m1; ordering = :degrevlex)
    bubble = Solve.bubble_product(labels, unit, Nc, U, one(R))
    nbase = length(gens) - length(fixed_m1)
    structural = collect((nbase + 1):length(gens))
    obligations = Dict{String,Any}[]
    if route in ("both", "product") && !isempty(fixed)
        product_pivot = prod((vars[i] for i in fixed); init = one(R))
        Igens = vcat(gens, [product_pivot])
        priority = vcat(structural, [length(Igens)])
        row = _candidate(
            "product", R, Igens, bubble, priority, degree_bounds, smax)
        _extract_stratum!(
            row, "strata_product.json", R, Igens, bubble, priority,
            labels, unit, Nc, smax; system = "strata_product",
            gauge_fixed = !isempty(fixed_m1),
            context_extra = Dict{String,Any}(
                "gauge_mode" => "m1_basis", "pivot_indices" => fixed,
                "gauge_complement_indices" => gauge_complement))
        push!(obligations, row)
        GC.gc(true)
    end
    if route in ("both", "per_pivot")
        pivot_local = get(ENV, "AUTOTQFT_C4_PROFILE_PIVOT_LOCAL", "0")
        pivot_local in ("0", "1") ||
            error("AUTOTQFT_C4_PROFILE_PIVOT_LOCAL must be 0 or 1")
        strata_presolve = get(ENV, "AUTOTQFT_C4_PROFILE_STRATA_PRESOLVE", "0")
        strata_presolve in ("0", "1") ||
            error("AUTOTQFT_C4_PROFILE_STRATA_PRESOLVE must be 0 or 1")
        for i in fixed
            Igens = vcat(gens, [vars[i]])
            local_generators = Int[]
            priority = Int[]
            proof_ring = R
            proof_gens = Igens
            proof_bubble = bubble
            presolve_context = nothing
            if strata_presolve == "1"
                red, trace, inconsistent, finished =
                    Solve._presolve_reduce(Igens, length(keys); units = units)
                kept = sort!(collect(setdiff(
                    Set(eachindex(keys)), Set(t[1] for t in trace))))
                isempty(kept) &&
                    error("stratum profiler requires at least one kept variable")
                reduced = _render_reduced(red, kept)
                lambda = one(reduced.ring)
                for (j, original) in enumerate(kept)
                    original in units && (lambda *= reduced.vars[j])
                end
                proof_ring = reduced.ring
                proof_gens = reduced.gens
                proof_bubble = lambda
                presolve_context = (
                    trace = trace, kept = kept, inconsistent = inconsistent,
                    finished = finished, original_generators = length(Igens))
            else
                local_generators = pivot_local == "1" ?
                    [j for (j, g) in enumerate(gens)
                     if any(e -> e[i] != 0, Singular.exponent_vectors(g))] : Int[]
                priority = vcat(structural, local_generators, [length(Igens)])
            end
            row = _candidate(
                "pivot:$i", proof_ring, proof_gens, proof_bubble, priority,
                degree_bounds, smax)
            row["pivot_index"] = i
            row["pivot"] = join(keys[i], "|")
            row["pivot_local_generators"] = length(local_generators)
            if presolve_context === nothing
                _extract_stratum!(
                    row, "strata_pivot$(i).json", R, Igens, bubble, priority,
                    labels, unit, Nc, smax; system = "strata",
                    gauge_fixed = !isempty(fixed_m1), pivot_index = i,
                    context_extra = Dict{String,Any}(
                        "gauge_mode" => "m1_basis",
                        "gauge_complement_indices" => gauge_complement))
            else
                row["presolve"] = Dict{String,Any}(
                    "original_generators" => presolve_context.original_generators,
                    "reduced_generators" => length(proof_gens),
                    "original_variables" => length(keys),
                    "kept_variables" => length(presolve_context.kept),
                    "eliminated_variables" => length(presolve_context.trace),
                    "inconsistent_flag" => presolve_context.inconsistent,
                    "finished" => presolve_context.finished)
            end
            push!(obligations, row)
            GC.gc(true)
        end
    end
    Dict{String,Any}(
        "mode" => "strata",
        "gauge" => "m1_basis",
        "all_gauge_pivots" => length(fixed_all),
        "m1_pivots" => length(fixed_m1),
        "explicit_strata_pivots" => length(gauge_complement),
        "profiled_strata_pivots" => length(fixed),
        "gauge_complement_indices" => gauge_complement,
        "obligations" => obligations)
end

"""Profile exact, local pivot-zero candidates for every row that can extend the M1 gauge span.

This is an engineering selector, not a coverage proof.  Each hit is exact membership in a
generator subset and is therefore a sound candidate for that one pivot-zero stratum, but no row
is called covered until a tracked identity independently replays.  The returned complement is
selected by exact gauge-matrix rank from candidate hits only.  A miss has no meaning and merely
leaves the complement incomplete."""
function _basis_profile(ring, labels, unit, Nc, degree_bounds, smax)
    keys = Solve.pentagon_keys(labels, unit, Nc)
    units = Solve.m1_unit_keys(keys)
    fixed_m1 = Solve.m1_gauge_fixed_keys(keys, labels, unit, Nc)
    M = GaugeClasses.gauge_matrix(keys, labels, unit, Nc)
    full_rank = Nemo.rank(M)
    m1_rank = isempty(fixed_m1) ? 0 : Nemo.rank(M[fixed_m1, :])
    length(fixed_m1) == m1_rank ||
        error("selected M1 gauge rows are not independent")

    candidates = Int[]
    for i in eachindex(keys)
        i in units && continue
        rows = vcat(fixed_m1, [i])
        Nemo.rank(M[rows, :]) == m1_rank + 1 && push!(candidates, i)
    end

    R, vars, U, gens = Solve.pentagon_system(
        labels, unit, Nc, keys, fixed_m1; ordering = :degrevlex)
    bubble = Solve.bubble_product(labels, unit, Nc, U, one(R))
    nbase = length(gens) - length(fixed_m1)
    structural = collect((nbase + 1):length(gens))

    # Build variable -> generator incidence once.  Re-scanning all pentagon generators for every
    # candidate row is pure engineering waste and would obscure the cost being measured.
    incidence = [Int[] for _ in eachindex(keys)]
    seen = falses(length(keys))
    touched = Int[]
    for (j, g) in enumerate(gens)
        empty!(touched)
        for exponents in Singular.exponent_vectors(g), i in eachindex(exponents)
            exponents[i] == 0 && continue
            if !seen[i]
                seen[i] = true
                push!(touched, i)
            end
        end
        for i in touched
            push!(incidence[i], j)
            seen[i] = false
        end
    end

    rows = Dict{String,Any}[]
    direct_only_raw =
        get(ENV, "AUTOTQFT_C4_PROFILE_BASIS_DIRECT_ONLY", "1")
    direct_only_raw in ("0", "1") ||
        error("AUTOTQFT_C4_PROFILE_BASIS_DIRECT_ONLY must be 0 or 1")
    direct_only = direct_only_raw == "1"
    for (position, i) in enumerate(candidates)
        Igens = vcat(gens, [vars[i]])
        priority = sort!(unique(vcat(
            structural, incidence[i], [length(Igens)])))
        t0 = time()
        hit = Solve.Witness.bounded_membership_candidate(
            R, Igens; bub = bubble, smax = smax,
            degree_bounds = degree_bounds,
            core_priority = priority, search_strategy = "priority_only",
            gb_engine = "std", direct_only = direct_only)
        row = Dict{String,Any}(
            "pivot_index" => i,
            "pivot" => join(keys[i], "|"),
            "local_generators" => length(incidence[i]),
            "priority_generators" => length(priority),
            "candidate_found" => hit !== nothing,
            "seconds" => round(time() - t0; digits = 3))
        if hit !== nothing
            row["candidate_method"] = hit.method
            row["degree_bound"] = hit.degBound
            row["exponent"] = hit.s
            row["selected_generators"] = hit.selected
            row["generator_indices"] = collect(Int, hit.indices)
        end
        push!(rows, row)
        println("profile basis row=", position, "/", length(candidates),
                " pivot=", i, " hit=", hit !== nothing,
                " generators=", length(priority),
                hit === nothing ? "" :
                    " db=$(hit.degBound) s=$(hit.s)",
                " seconds=", row["seconds"])
        flush(stdout)
    end

    hits = [row for row in rows if get(row, "candidate_found", false)]
    sort!(hits; by = row -> (
        Int(row["selected_generators"]),
        Int(row["degree_bound"]),
        Int(row["exponent"]),
        Int(row["pivot_index"])))
    retain_raw = strip(get(ENV, "AUTOTQFT_C4_PROFILE_BASIS_RETAIN", ""))
    retained = isempty(retain_raw) ?
               Int[] : unique(parse.(Int, split(retain_raw, ",")))
    hit_indices = Set(Int(row["pivot_index"]) for row in hits)
    all(i -> i in hit_indices, retained) ||
        error("every retained gauge row must have an exact candidate hit")
    selected = Int[]
    active = copy(fixed_m1)
    active_rank = m1_rank
    for i in retained
        trial = vcat(active, [i])
        trial_rank = Nemo.rank(M[trial, :])
        trial_rank == active_rank + 1 ||
            error("retained gauge rows are not independent over the M1 span")
        push!(selected, i)
        push!(active, i)
        active_rank = trial_rank
    end
    for row in hits
        i = Int(row["pivot_index"])
        i in selected && continue
        trial = vcat(active, [i])
        trial_rank = Nemo.rank(M[trial, :])
        if trial_rank == active_rank + 1
            push!(selected, i)
            push!(active, i)
            active_rank = trial_rank
            active_rank == full_rank && break
        end
    end

    Dict{String,Any}(
        "mode" => "basis",
        "gauge" => "m1_basis_plus_candidate_complement",
        "full_gauge_rank" => full_rank,
        "m1_gauge_rank" => m1_rank,
        "required_complement_rows" => full_rank - m1_rank,
        "candidate_rows" => length(candidates),
        "candidate_hits" => length(hits),
        "retained_complement_indices" => retained,
        "selected_complement_indices" => selected,
        "selected_complement_keys" => [join(keys[i], "|") for i in selected],
        "selected_full_basis_indices" => sort!(vcat(fixed_m1, selected)),
        "selected_rank" => active_rank,
        "complete_candidate_complement" => active_rank == full_rank,
        "obligations" => rows)
end

"""Score every exact candidate complement extending retained rows by main-slice presolve size.

The candidate file supplies only proposer hits; this function rechecks gauge rank from `N` and
reconstructs every slice.  Presolve statistics are advisory engineering evidence.  They cannot
admit emptiness, reject a basis, or replace a main-slice witness."""
function _basis_slices_profile(ring, labels, unit, Nc)
    hint_path = strip(get(ENV, "AUTOTQFT_C4_PROFILE_BASIS_HINT", ""))
    isempty(hint_path) &&
        error("AUTOTQFT_C4_PROFILE_BASIS_HINT is required")
    hint = JSON.parsefile(hint_path)
    get(hint, "ring", "") == ring ||
        error("basis-profile hint ring mismatch")
    hit_rows = Dict(
        Int(row["pivot_index"]) => row
        for row in get(hint, "obligations", Any[])
        if get(row, "candidate_found", false))
    isempty(hit_rows) && error("basis-profile hint contains no candidate hits")

    keys = Solve.pentagon_keys(labels, unit, Nc)
    units = Solve.m1_unit_keys(keys)
    fixed_m1 = Solve.m1_gauge_fixed_keys(keys, labels, unit, Nc)
    M = GaugeClasses.gauge_matrix(keys, labels, unit, Nc)
    full_rank = Nemo.rank(M)
    retain_raw = strip(get(ENV, "AUTOTQFT_C4_PROFILE_BASIS_RETAIN", ""))
    retained = isempty(retain_raw) ?
               Int[] : unique(parse.(Int, split(retain_raw, ",")))
    all(i -> haskey(hit_rows, i), retained) ||
        error("every retained row must have an exact candidate hit")
    active = copy(fixed_m1)
    active_rank = isempty(active) ? 0 : Nemo.rank(M[active, :])
    for i in retained
        trial_rank = Nemo.rank(M[vcat(active, [i]), :])
        trial_rank == active_rank + 1 ||
            error("retained rows are not independent over the M1 span")
        push!(active, i)
        active_rank = trial_rank
    end
    needed = full_rank - active_rank
    needed >= 0 || error("retained rows exceed the full gauge rank")

    pool = sort!(setdiff(collect(Base.keys(hit_rows)), retained))
    max_combinations = parse(Int, get(
        ENV, "AUTOTQFT_C4_PROFILE_BASIS_MAX_COMBINATIONS", "10000"))
    max_combinations > 0 ||
        error("basis combination limit must be positive")
    feasible = Vector{Vector{Int}}()
    function enumerate(start::Int, chosen::Vector{Int}, rows::Vector{Int}, rank::Int)
        length(feasible) >= max_combinations &&
            error("basis combination limit exceeded")
        if length(chosen) == needed
            rank == full_rank && push!(feasible, copy(chosen))
            return
        end
        remaining = needed - length(chosen)
        length(pool) - start + 1 < remaining && return
        for position in start:length(pool)
            i = pool[position]
            trial = vcat(rows, [i])
            trial_rank = Nemo.rank(M[trial, :])
            trial_rank == rank + 1 || continue
            push!(chosen, i)
            enumerate(position + 1, chosen, trial, trial_rank)
            pop!(chosen)
        end
    end
    enumerate(1, Int[], active, active_rank)

    # Build the immutable ungauged pentagon body once.  Appending the sorted exact basis recreates
    # the production generator order without rebuilding 18k identical pentagon polynomials for
    # every candidate complement.
    R, vars, _, base_gens = Solve.pentagon_system(
        labels, unit, Nc, keys, Int[]; ordering = :lex)
    slice_pivots_raw = strip(get(
        ENV, "AUTOTQFT_C4_PROFILE_BASIS_SLICE_PIVOTS", ""))
    slice_pivots = isempty(slice_pivots_raw) ?
                   Int[] : sort!(unique(parse.(Int, split(slice_pivots_raw, ","))))
    all(i -> i in eachindex(keys), slice_pivots) ||
        error("basis-slice pivot index is out of range")
    scores = Dict{String,Any}[]
    for (position, chosen) in Base.enumerate(feasible)
        complement = sort!(vcat(copy(retained), chosen))
        full_basis = Solve.c4_gauge_basis(
            keys, labels, unit, Nc, complement)
        gens = vcat(base_gens, [vars[i] - one(R) for i in full_basis])
        isempty(slice_pivots) || push!(
            gens, prod((vars[i] for i in slice_pivots); init = one(R)))
        t0 = time()
        red, trace, inconsistent, finished = redirect_stdout(devnull) do
            Solve._presolve_reduce(gens, length(keys); units = units)
        end
        kept = length(keys) - length(trace)
        terms = sum(length(p) for p in red)
        stratum_generators = sum(
            Int(hit_rows[i]["selected_generators"]) for i in complement)
        push!(scores, Dict{String,Any}(
            "gauge_complement_indices" => complement,
            "kept_variables" => kept,
            "reduced_generators" => length(red),
            "reduced_terms" => terms,
            "stratum_candidate_generators" => stratum_generators,
            "inconsistent_flag" => inconsistent,
            "presolve_finished" => finished,
            "seconds" => round(time() - t0; digits = 3)))
        println("profile basis_slice=", position, "/", length(feasible),
                " complement=", complement, " kept=", kept,
                " generators=", length(red), " terms=", terms)
        flush(stdout)
        position % 8 == 0 && GC.gc(true)
    end
    sort!(scores; by = row -> (
        Bool(row["inconsistent_flag"]),
        Int(row["kept_variables"]),
        Int(row["reduced_generators"]),
        Int(row["reduced_terms"]),
        Int(row["stratum_candidate_generators"]),
        Tuple(Int.(row["gauge_complement_indices"]))))
    Dict{String,Any}(
        "mode" => "basis_slices",
        "gauge" => "m1_basis_plus_candidate_complement",
        "full_gauge_rank" => full_rank,
        "m1_gauge_rank" => length(fixed_m1),
        "retained_complement_indices" => retained,
        "slice_pivot_indices" => slice_pivots,
        "additional_rows_required" => needed,
        "candidate_hits" => length(hit_rows),
        "feasible_combinations" => length(feasible),
        "obligations" => scores)
end

"""Profile a transition-chart obstruction under an explicit, independently valid gauge basis.

The bridge chart fixes the supplied C4 complement and appends the product of old-chart pivots
whose zero union remains uncovered.  This is only a candidate profiler: the global cover also
owes replayed nonvanishing proofs for every coordinate used by the transition gauge and an
independently replayed bridge identity."""
function _bridge_profile(ring, labels, unit, Nc, degree_bounds, smax)
    keys = Solve.pentagon_keys(labels, unit, Nc)
    explicit = _profile_gauge_complement(keys, labels, unit, Nc)
    explicit === nothing &&
        error("bridge profiling requires AUTOTQFT_C4_PROFILE_GAUGE_COMPLEMENT")
    pivots_raw = strip(get(ENV, "AUTOTQFT_C4_PROFILE_BRIDGE_PIVOTS", ""))
    isempty(pivots_raw) &&
        error("bridge profiling requires AUTOTQFT_C4_PROFILE_BRIDGE_PIVOTS")
    pivots = sort!(unique(parse.(Int, split(pivots_raw, ","))))
    (!isempty(pivots) && all(i -> i in eachindex(keys), pivots)) ||
        error("bridge pivot index is out of range")

    R, vars, U, gens = Solve.pentagon_system(
        labels, unit, Nc, keys, explicit.full; ordering = :degrevlex)
    product_pivot = prod((vars[i] for i in pivots); init = one(R))
    Igens = vcat(gens, [product_pivot])
    nbase = length(gens) - length(explicit.full)
    priority = vcat(
        collect((nbase + 1):length(gens)), [length(Igens)])
    bubble = Solve.bubble_product(labels, unit, Nc, U, one(R))
    presolve = get(ENV, "AUTOTQFT_C4_PROFILE_BRIDGE_PRESOLVE", "0")
    presolve in ("0", "1") ||
        error("AUTOTQFT_C4_PROFILE_BRIDGE_PRESOLVE must be 0 or 1")
    stats = nothing
    row = if presolve == "0"
        _candidate(
            "bridge_product", R, Igens, bubble, priority, degree_bounds, smax)
    else
        units = Solve.m1_unit_keys(keys)
        red, trace, inconsistent, finished =
            Solve._presolve_reduce(Igens, length(keys); units = units)
        kept = sort!(collect(setdiff(
            Set(eachindex(keys)), Set(t[1] for t in trace))))
        isempty(kept) &&
            error("bridge profiler requires at least one kept variable")
        reduced = _render_reduced(red, kept)
        lambda = one(reduced.ring)
        for (j, original) in enumerate(kept)
            original in units && (lambda *= reduced.vars[j])
        end
        stats = Dict{String,Any}(
            "original_variables" => length(keys),
            "kept_variables" => length(kept),
            "original_generators" => length(Igens),
            "reduced_generators" => length(red),
            "reduced_terms" => sum(length(p) for p in red),
            "inconsistent_flag" => inconsistent,
            "finished" => finished)
        _candidate(
            "bridge_product_localized", reduced.ring, reduced.gens,
            lambda, Int[], degree_bounds, smax)
    end
    Dict{String,Any}(
        "mode" => "bridge",
        "gauge" => "c4_m1_complement",
        "gauge_complement_indices" => explicit.complement,
        "bridge_pivot_indices" => pivots,
        "bridge_pivot_keys" => [join(keys[i], "|") for i in pivots],
        "presolve" => stats,
        "obligations" => [row])
end

function main(args = ARGS)
    length(args) == 2 ||
        error("usage: c4_candidate_profile.jl slice|strata|basis|basis_slices|bridge <spec.json>")
    mode, path = args
    mode in ("slice", "strata", "basis", "basis_slices", "bridge") ||
        error("mode must be slice, strata, basis, basis_slices, or bridge")
    degree_bounds = _positive_ints(
        "AUTOTQFT_C4_PROFILE_DEGREE_BOUNDS", (2, 3, 4, 6, 8))
    smax = parse(Int, get(ENV, "AUTOTQFT_C4_PROFILE_SMAX", "64"))
    smax > 0 || error("AUTOTQFT_C4_PROFILE_SMAX must be positive")
    data = _load_ring(path)
    Nc(a, b, c) = get(data.Nd, (a, b, c), 0) > 0
    profile = mode == "slice" ?
              _slice_profile(
                  data.ring, data.labels, data.unit, Nc, degree_bounds, smax) :
              mode == "strata" ?
              _strata_profile(
                  data.ring, data.labels, data.unit, Nc, degree_bounds, smax) :
              mode == "basis" ?
              _basis_profile(
                  data.ring, data.labels, data.unit, Nc, degree_bounds, smax) :
              mode == "basis_slices" ?
              _basis_slices_profile(data.ring, data.labels, data.unit, Nc) :
              _bridge_profile(
                  data.ring, data.labels, data.unit, Nc, degree_bounds, smax)
    doc = Dict{String,Any}(
        "schema" => "c4_candidate_profile@v1",
        "scientific_status" =>
            isempty(get(ENV, "AUTOTQFT_C4_PROFILE_EXTRACT_DIR", "")) ?
            "NO_VERDICT" : "NO_GLOBAL_VERDICT",
        "ring" => data.ring,
        "degree_bounds" => degree_bounds,
        "maximum_exponent" => smax)
    merge!(doc, profile)
    encoded = Solve.canonical_json(doc)
    println(encoded)
    out = get(ENV, "RESULTS_JSON", "")
    isempty(out) || open(out, "w") do fh
        write(fh, encoded)
    end
    doc
end

abspath(PROGRAM_FILE) == abspath(@__FILE__) && main()
