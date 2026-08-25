#!/usr/bin/env julia
# S2 certificate driver (task #47): make the middle completeness quantifiers CONSTRUCTIVE.
#   ring mode : per ring-N spec  -> the R4 STRATIFICATION certificate (slice -> moduli)
#   hex mode  : per F-table spec -> solve hexagons, then the HEXAGON completeness certificate
#               (vdim == extracted; nondegeneracy built in; no gauge freedom at this layer)
# Usage: julia --project=<env> s2_certify.jl ring <ringN-spec.json> ...
#        julia --project=<env> s2_certify.jl hex  <F-spec.json> ...
# Native JSONL via RESULTS_JSONL (logs are never data carriers).
include(joinpath(@__DIR__, "src", "Solve.jl"))
using .Solve
import JSON

# The scientific documents are written separately from the human operational
# stream, so native Singular protocol is safe and useful here.
Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true

function _emit(row)
    out = get(ENV, "RESULTS_JSONL", "")
    isempty(out) && return
    open(out, "a") do fh
        JSON.print(fh, row); write(fh, "\n")
    end
end

function ring_mode(paths)
    for path in paths
        raw = Solve.Verify.load_spec_document(path)
        spec = if haskey(raw, "payload") && haskey(raw["payload"], "object")
            raw["payload"]["object"]
        elseif haskey(raw, "object")
            raw["object"]
        else
            raw
        end
        ring = get(spec, "ring", replace(basename(path), ".json" => ""))
        if haskey(raw, "id") && occursin(":", String(raw["id"]))
            ring = first(split(last(split(String(raw["id"]), ":"; limit = 2)), "/"; limit = 2))
        end
        labels = String.(spec["labels"]); unit = String(spec["unit"])
        Nd = Dict{Tuple{String,String,String},Int}()
        for t in spec["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
        Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
        wd = get(ENV, "WITNESS_DIR", "")                   # optional witness@v1 emission per pivot
        wdir = isempty(wd) ? nothing : (d = joinpath(wd, ring); mkpath(d); d)
        # W7 knife-ladder overrides (recorded into the result's knife_ladder block):
        #   AUTOTQFT_KNIFE_DB="2,3,4,6,8"  AUTOTQFT_KNIFE_S="1,2,4,8,16"  AUTOTQFT_KNIFE_ONLY=1
        _ladder(k, def) = (v = get(ENV, k, ""); isempty(v) ? def : Tuple(parse.(Int, split(v, ","))))
        kdb = _ladder("AUTOTQFT_KNIFE_DB", (2, 3, 4))
        ks = _ladder("AUTOTQFT_KNIFE_S", (1, 2, 4, 8))
        konly = get(ENV, "AUTOTQFT_KNIFE_ONLY", "") == "1"
        witness_smax = parse(Int, get(ENV, "AUTOTQFT_STRATA_WITNESS_SMAX", "16"))
        witness_smax > 0 || error("AUTOTQFT_STRATA_WITNESS_SMAX must be positive")
        cover = get(ENV, "AUTOTQFT_STRATA_COVER", "auto")
        cover in ("auto", "product_then_pivots", "per_pivot") ||
            error("AUTOTQFT_STRATA_COVER must be auto, product_then_pivots, or per_pivot")
        gauge = get(ENV, "AUTOTQFT_STRATA_GAUGE", "m1_basis")
        gauge in ("none", "m1_basis") ||
            error("AUTOTQFT_STRATA_GAUGE must be none or m1_basis")
        generator_core = get(
            ENV, "AUTOTQFT_STRATA_GENERATOR_CORE",
            "term_count_geometric_prefix")
        generator_core == "term_count_geometric_prefix" ||
            error("unsupported AUTOTQFT_STRATA_GENERATOR_CORE")
        generator_core_threshold = parse(
            Int, get(ENV, "AUTOTQFT_STRATA_GENERATOR_CORE_THRESHOLD", "4096"))
        generator_core_threshold > 0 ||
            error("AUTOTQFT_STRATA_GENERATOR_CORE_THRESHOLD must be positive")
        bounded_gb = get(ENV, "AUTOTQFT_STRATA_BOUNDED_GB", "std")
        bounded_gb in ("std", "slimgb") ||
            error("AUTOTQFT_STRATA_BOUNDED_GB must be std or slimgb")
        campaign_algorithm = Dict{String,Any}(
            "knife_db" => collect(kdb),
            "knife_s" => collect(ks),
            "knife_only" => konly,
            "witness_smax" => witness_smax,
            "strata_gauge" => gauge,
            "strata_cover" => cover,
            "generator_core_strategy" => generator_core,
            "generator_core_threshold" => generator_core_threshold,
            "bounded_gb_engine" => bounded_gb)
        function progress(stage, event; extra...)
            detail = isempty(extra) ? "" :
                     " " * join(("$(String(k))=$(v)" for (k, v) in extra), " ")
            println("strata_progress ring=", ring, " stage=", stage,
                    " event=", event, detail)
            flush(stdout)
        end
        t = @elapsed r = Solve.pentagon_strata_certificate(labels, unit, Nc; witness_dir = wdir,
                                                           knife_db = kdb, knife_s = ks,
                                                           knife_only = konly,
                                                           witness_smax = witness_smax,
                                                           strata_cover = cover,
                                                           strata_gauge = gauge,
                                                           generator_core_strategy =
                                                               generator_core,
                                                           generator_core_threshold =
                                                               generator_core_threshold,
                                                           bounded_gb_engine = bounded_gb,
                                                           progress = progress)
        println(rpad(ring, 14), " strata_certified=", r["certified"], " pivots=", get(r, "pivots", 0),
                "  $(round(t, digits=1))s")
        row = Dict{String,Any}(
            "ring" => ring, "kind" => "strata",
            "seconds" => round(t, digits = 2),
            "route" => get(r, "certified", false) ?
                       "replayed_empty_pivot_strata" : "unresolved_strata",
            "campaign_algorithm" => campaign_algorithm)
        merge!(row, r); _emit(row)
        flush(stdout)
    end
end

function hex_mode(paths)
    for path in paths
        name = replace(basename(path), ".json" => "")
        labels, unit, Nd, Ftab, _ = Solve.Verify.load_spec(path)
        ts = @elapsed sols = Solve.solve_hexagon(labels, unit, Nd, Ftab)
        if !(sols isa Vector)
            println(rpad(name, 30), " UNRESOLVED ($(sols))")
            _emit(Dict("input" => name, "kind" => "hexcert", "status" => string(sols)))
            flush(stdout); continue
        end
        wd = get(ENV, "WITNESS_DIR", "")                   # optional witness@v1 emission
        wpath = isempty(wd) ? nothing : (mkpath(wd); joinpath(wd, name * "_hex.json"))
        tc = @elapsed r = Solve.hexagon_completeness(
            labels, unit, Nd, Ftab, length(sols);
            witness = wpath,
            progress = Solve._c4_exact_gb_progress_sink("hexagon"))
        println(rpad(name, 30), " braidings=", length(sols), " certified=", r["certified"],
                " vdim=", get(r, "vdim", "-"), "  [", r["method"], "]  $(round(ts + tc, digits=1))s")
        row = Dict{String,Any}("input" => name, "kind" => "hexcert", "extracted" => length(sols),
                               "seconds" => round(ts + tc, digits = 2))
        merge!(row, r); _emit(row)
        flush(stdout)
    end
end

mode = ARGS[1]
mode == "ring" ? ring_mode(ARGS[2:end]) :
mode == "hex"  ? hex_mode(ARGS[2:end])  :
error("mode must be ring|hex")
println("S2 CERTIFY DONE")
