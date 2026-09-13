#!/usr/bin/env julia
# ring_runner: the Julia loop body of ring_pipeline (docs/design/ring-pipeline.md) -- ONE ring end to
# end IN PROCESS: rung-0 gate -> verify the PRESENT layers -> solve the MISSING layers (pentagon ->
# certify each F -> main-slice R4 -> global F completeness -> gauge classes ->
# hexagons per certified F -> classify each R)
# -> ONE ring_result@v2 artifact.  stdout is human narration only; ring_result.json is the data
# (mechanization rule: logs are never data carriers).
# Lanes: N-only (solve both layers) | N+F (certify F, solve R) | N+F+R (verify-only ladder).
# Usage: julia --project=<env> ring_runner.jl <intake-spec.json> <out_dir>
include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "src", "GaugeClasses.jl"))
include(joinpath(@__DIR__, "src", "SolverVerifierContract.jl"))
include(joinpath(@__DIR__, "src", "RingRunnerV2Contract.jl"))
using .Solve, .GaugeClasses, .SolverVerifierContract, .RingRunnerV2Contract
import JSON

const PROFILE_DATA_FIELDS = (
    "rank", "twist_h", "twist_h_exact", "twist_h_by_label_exact",
    "gauss", "gauss_phase_exact", "central_charge_mod_8_exact",
    "pseudo_unitary", "unitarizability",
    "spherical_structure", "spherical_structure_origin",
    "ribbon_structure", "ribbon_structure_origin",
    "muger_center_kind", "muger_center_simple_labels",
    "global_dimension", "fp_global_dimension", "lower_rung")

const OUTPUT_AUTHORITY =
    "fusion_and_braided_parents_only_no_refinement_children"
const NOCAT_FIND_REQUEST_FILE = "find_one_request.json"
const NOCAT_EMPTY_REQUEST_FILE = "empty_domain_request.json"
const NOCAT_FIND_BUNDLE_FILE = "find_one_proposal_bundle.json"
const NOCAT_EMPTY_BUNDLE_FILE = "empty_domain_proposal_bundle.json"
const NOCAT_PROPOSAL_SCHEMA = "complete-exact-scalar-presentation@v1"
const NOCAT_EMPTY_CANDIDATE_SCHEMA =
    "nocat-empty-locus-certificate-candidate@v1"

profile_data(data) = Dict{String,Any}(
    field => data[field] for field in PROFILE_DATA_FIELDS if haskey(data, field))

function producer_materialization_origins(chart_origins)
    counts = Dict{String,Int}()
    result = String[]
    for raw_origin in chart_origins
        leaf_id = String(raw_origin)
        point_ordinal = get(counts, leaf_id, 0) + 1
        counts[leaf_id] = point_ordinal
        push!(result,
              leaf_id * "/point-" * lpad(string(point_ordinal), 6, '0'))
    end
    length(result) == length(chart_origins) &&
        length(unique(result)) == length(result) ||
        error("producer materialization origins are not one-to-one")
    result
end

function main(specpath, outdir, nocat_contract_dir = nothing)
    t0 = time()
    # The result is written separately; keep long exact Singular calls visible
    # on the operational streams of this human-narrated driver.
    Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
    mkpath(outdir)
    j = Solve.Verify.load_spec_document(specpath)
    ring = String(get(j, "ring", replace(basename(specpath), ".json" => "")))
    labels = String.(j["labels"]); unit = String(j["unit"])
    Nd = Dict{Tuple{String,String,String},Int}()
    for t in j["N"]; Nd[(String(t[1]), String(t[2]), String(t[3]))] = Int(t[4]); end
    source = Dict{String,Any}(String(k) => v for (k, v) in
                              get(j, "source", Dict{String,Any}()))
    code_snapshot = get(ENV, "AUTOTQFT_CODE_SNAPSHOT", "")
    isempty(code_snapshot) || (source["git_sha"] = code_snapshot)
    braided_completeness_mode =
        get(ENV, "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS", "0")
    braided_completeness_setting_valid =
        braided_completeness_mode in ("0", "1")
    request_braided_completeness =
        braided_completeness_mode == "1"
    nocat_audit_mode =
        get(ENV, "AUTOTQFT_NOCAT_AUDIT", "0")
    nocat_audit_setting_valid =
        nocat_audit_mode in ("0", "1")
    request_nocat_audit =
        nocat_audit_mode == "1"
    find_tracker = nothing
    empty_tracker = nothing
    if request_nocat_audit
        nocat_contract_dir === nothing &&
            error("NOCAT audit requires its two scientific solver requests")
        isdir(nocat_contract_dir) ||
            error("NOCAT scientific solver contract directory is absent")
        find_request = SolverVerifierContract.load_request(
            joinpath(nocat_contract_dir, NOCAT_FIND_REQUEST_FILE),
            "find_one_presentation", "external_validation_no_ingest")
        empty_request = SolverVerifierContract.load_request(
            joinpath(nocat_contract_dir, NOCAT_EMPTY_REQUEST_FILE),
            "propose_empty_domain_certificate",
            "external_validation_no_ingest")
        find_tracker = SolverVerifierContract.new_tracker(
            find_request,
            joinpath(nocat_contract_dir, NOCAT_FIND_BUNDLE_FILE),
            joinpath(nocat_contract_dir, "find_one_proposals"),
            joinpath(nocat_contract_dir, "find_one_certificate_candidates"),
            "nocat-find-proposal-sha256-")
        empty_tracker = SolverVerifierContract.new_tracker(
            empty_request,
            joinpath(nocat_contract_dir, NOCAT_EMPTY_BUNDLE_FILE),
            joinpath(nocat_contract_dir, "empty_domain_proposals"),
            joinpath(nocat_contract_dir, "empty_domain_certificate_candidates"),
            "nocat-empty-query-proposal-sha256-")
    elseif nocat_contract_dir !== nothing
        error("scientific NOCAT solver requests reached a non-NOCAT route")
    end
    res = Dict{String,Any}(
        "schema" => "ring_result@v2", "ring" => ring,
        "output_authority" => OUTPUT_AUTHORITY,
        "source" => source,
        "object" => Dict("rank" => length(labels), "labels" => labels, "unit" => unit,
                         "N" => [Any[a, b, c, n] for ((a, b, c), n) in sort(collect(Nd))]),
        # Mixed execution stamp, deliberately free of machine/user identifiers.
        # Machine telemetry is advisory; the explicitly named request fields
        # bind whether an OK completeness claim was actually requested.
        "env" => Dict("julia" => string(VERSION), "arch" => string(Sys.ARCH),
                      "cpu_threads" => Sys.CPU_THREADS,
                      "julia_threads" => Threads.nthreads(),
                      "engine_pin" => "prototype/jl Project+Manifest",
                      "global_f_coverage_requested" =>
                          get(ENV, "AUTOTQFT_GLOBAL_F_COVERAGE", "0") == "1",
                      "global_f_completeness_requested" =>
                          get(ENV, "AUTOTQFT_GLOBAL_F_COMPLETENESS", "0") == "1",
                      "f_coverage_route" =>
                          get(ENV, "AUTOTQFT_F_COVERAGE_ROUTE", "auto"),
                      "global_braided_completeness_requested" =>
                          request_braided_completeness,
                      "nocat_audit_requested" =>
                          request_nocat_audit),
        "budget_s" => tryparse(Float64, get(ENV, "RING_BUDGET_S", "")),   # window stamp source
        "f_classes" => Any[], "braidings" => Any[])
    function emit(status)
        find_tracker === nothing ||
            SolverVerifierContract.finish!(find_tracker)
        empty_tracker === nothing ||
            SolverVerifierContract.finish!(empty_tracker)
        res["pipeline_status"] = status
        res["timings"] = Dict("total_seconds" => round(time() - t0, digits = 2))
        open(joinpath(outdir, "ring_result.json"), "w") do fh
            write(fh, Solve.canonical_json(res))                   # canonical bytes (e2e determinism)
        end
        println("ring_runner: ", ring, " -> ", status)
    end
    # STAGE HEARTBEAT (progress.jsonl): operational telemetry for TIMEOUT forensics --
    # one JSON line per stage boundary, open-append-close per write so a SIGKILL at the
    # budget leaves the trail intact; the last `start` without a `done` names the stage
    # active at interruption, not its cause or a mathematical verdict. Telemetry, never
    # data: the trust chain reads ring_result.json only.
    function hb(stage, event; extra...)
        open(joinpath(outdir, "progress.jsonl"), "a") do fh
            row = Dict{String,Any}("stage" => stage, "event" => event,
                                   "t" => round(time() - t0, digits = 1))
            for (k, v) in extra; row[String(k)] = v; end
            write(fh, JSON.json(row), "\n")
        end
    end
    hb("run", "start")

    # ---- intake gate: UNSUPPORTED lane, then rung 0 on the N layer ----
    if any(v > 1 for v in values(Nd))
        res["gate"] = Dict("outcome" => "UNSUPPORTED", "detail" => "multiplicity N>1 (v1 solver is multiplicity-free)")
        return emit("UNSUPPORTED")
    end
    br = Solve.Verify.verify_based_ring(labels, unit, Nd)
    res["gate"] = Dict("outcome" => String(br[1]), "detail" => br[2])
    hb("gate", "done"; outcome = String(br[1]))
    br[1] == :PROVED || return emit("GATE_FAILED")
    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0
    haveF = !isempty(get(j, "F", Dict())); haveR = !isempty(get(j, "R", Dict()))
    if !nocat_audit_setting_valid || (request_nocat_audit && (haveF || haveR))
        res["pentagon"] = Dict(
            "status" => "UNRESOLVED", "seconds" => 0.0,
            "reason" => !nocat_audit_setting_valid ?
                        "invalid AUTOTQFT_NOCAT_AUDIT setting" :
                        "NOCAT audit mode requires an N-only intake spec")
        return emit("UNRESOLVED")
    end

    # ---- full-data lane: nothing to solve; the classifier IS the whole ladder ----
    if haveF && haveR
        tv = @elapsed v = Solve.Verify.verify_modular(specpath)
        res["pentagon"] = Dict("status" => "FULL_DATA", "seconds" => 0.0)
        data = length(v) >= 3 ? v[3] : Dict{String,Any}()
        vspec = joinpath(outdir, "verified_$(ring).json")  # the run's OWN artifact: ingest reads
        cp(specpath, vspec; force = true)                  # from the run dir, never the intake dir
        row = Dict{String,Any}(
            "f_k" => 1, "k" => 1, "spec" => basename(vspec),
            "verdict" => String(v[1]), "detail" => v[2],
            "seconds" => round(tv, digits = 2))
        merge!(row, profile_data(data))
        push!(res["braidings"], row)
        full_data_status = full_data_pipeline_status(v[1])
        full_data_status == "OK" ||
            return emit(full_data_status)                   # all unknown/operational tags fail closed
        supplied_coverage_setting =
            get(ENV, "AUTOTQFT_GLOBAL_F_COVERAGE", "0")
        supplied_completeness_setting =
            get(ENV, "AUTOTQFT_GLOBAL_F_COMPLETENESS", "0")
        supplied_route_setting =
            get(ENV, "AUTOTQFT_F_COVERAGE_ROUTE", "auto")
        if !(supplied_coverage_setting in ("0", "1")) ||
           !(supplied_completeness_setting in ("0", "1")) ||
           !(supplied_route_setting in (
               "auto", "full_ideal_atlas")) ||
           supplied_coverage_setting == "1" ||
           supplied_completeness_setting == "1"
            return emit("UNRESOLVED")
        end
        if request_braided_completeness ||
           !braided_completeness_setting_valid
            res["braided_completeness"] = Dict{String,Any}(
                "scope" => "all_braided_catalogue_entries_under_equivalence_v1",
                "certified" => false,
                "reason" => !braided_completeness_setting_valid ?
                    "invalid global braided-completeness setting" :
                    "a supplied full-data presentation does not enumerate every F/R equivalence class")
            return emit("UNRESOLVED")
        end
        return emit("OK")
    end

    # ---- F layer: certify the given F, or solve the pentagon from N alone ----
    ftabs = nothing
    # Process-local exact proof states.  These are created only by the fusion
    # verifier and are never written to an artifact; a fresh replay rebuilds
    # them from every parent specification.
    verified_fusion_parents = Dict{Int,Any}()
    if haveF
        tv = @elapsed prepared =
            Solve.Verify._prepare_scalar_fusion_parent(specpath)
        pv = prepared.verdict
        res["pentagon"] = Dict("status" => "F_PRESENT", "n_solutions" => 1,
                               "n_certified" => pv[1] == :PROVED ? 1 : 0,
                               "seconds" => round(tv, digits = 2))
        push!(res["f_classes"], Dict("k" => 1, "spec" => basename(specpath),
                                     "verdict" => String(pv[1]), "detail" => pv[2]))
        pv[1] == :PROVED || return emit(pv[1] == :DISPROVED ? "GATE_FAILED" : "UNRESOLVED")
        verified_fusion_parents[1] = prepared.parent
        ftabs = [prepared.parent.loaded.data[4]]
    else
        println("stage: pentagon solve start"); flush(stdout)
        hb("pentagon_solve", "start";
           engine = get(ENV, "AUTOTQFT_PENTAGON_ENGINE", "singular"))
        request_nocat_audit &&
            SolverVerifierContract.mark_invoked!(find_tracker)
        solution_contract_tracker =
            request_nocat_audit ? find_tracker : nothing
        ts = @elapsed outcome = Solve.solve_pentagon(labels, unit, Nc)
        precomputed_atlas = nothing
        main_solution_count_override = nothing
        hb("pentagon_solve", "done";
           n = outcome isa Solve.PentagonSolved ? length(outcome.solutions) : -1)
        if outcome isa Solve.PentagonInvalidRing           # unreachable (gate passed) -- fail closed
            res["pentagon"] = Dict("status" => "INVALID", "seconds" => round(ts, digits = 2),
                                   "detail" => outcome.detail)
            return emit("GATE_FAILED")
        elseif outcome isa Solve.PentagonUnresolved
            res["pentagon"] = Dict("status" => "UNRESOLVED", "seconds" => round(ts, digits = 2),
                                   "reason" => outcome.reason, "evidence" => outcome.evidence)
            return emit("UNRESOLVED")
        elseif outcome isa Solve.PentagonEmptyCandidate
            if request_nocat_audit
                SolverVerifierContract.finish!(find_tracker)
                SolverVerifierContract.mark_invoked!(empty_tracker)
            end
            proofdir = joinpath(outdir, "nocat")
            function c4progress(stage, event; extra...)
                hb("nocat_certificate_" * stage, event; extra...)
            end
            hb("nocat_certificate", "start")
            tc = @elapsed admitted = Solve.certify_no_categorification(
                labels, unit, Nc, outcome, proofdir; progress = c4progress)
            hb("nocat_certificate", "done";
               admitted = admitted isa Solve.PentagonProvedEmpty)
            if admitted isa Solve.PentagonProvedEmpty
                if request_nocat_audit
                    candidate_document = Dict{String,Any}(
                        "schema" => NOCAT_EMPTY_CANDIDATE_SCHEMA,
                        "authority" =>
                            "untrusted_empty_locus_candidate_no_verdict_no_admission_no_writer",
                        "request_id" => empty_tracker[
                            "request"]["request_id"],
                        "proof" => admitted.proof)
                    SolverVerifierContract.retain_certificate_document!(
                        empty_tracker, candidate_document;
                        certificate_kind = "empty_locus",
                        artifact_schema =
                            NOCAT_EMPTY_CANDIDATE_SCHEMA,
                        artifact_prefix =
                            "nocat-empty-candidate-sha256-",
                        all_raw_candidate_dispositions_accounted = true)
                end
                res["pentagon"] = Dict("status" => "PROVED_EMPTY", "n_solutions" => 0,
                                       "seconds" => round(ts, digits = 2),
                                       "certificate_seconds" => round(tc, digits = 2),
                                       "proof" => admitted.proof)
                return emit("EMPTY")
            end
            coverage_setting =
                get(ENV, "AUTOTQFT_GLOBAL_F_COVERAGE", "0")
            completeness_setting =
                get(
                    ENV,
                    "AUTOTQFT_GLOBAL_F_COMPLETENESS", "0")
            route_setting =
                get(
                    ENV, "AUTOTQFT_F_COVERAGE_ROUTE",
                    "auto")
            fallback_requested =
                request_nocat_audit ||
                coverage_setting == "1" ||
                completeness_setting == "1"
            fallback_config_valid =
                coverage_setting in ("0", "1") &&
                completeness_setting in ("0", "1") &&
                route_setting in (
                    "auto", "full_ideal_atlas")
            if fallback_requested && fallback_config_valid
                atlas_dir =
                    joinpath(outdir, "f_completeness")
                preferred_complement = collect(
                    Int, get(
                        outcome.proof_context,
                        :gauge_complement, Int[]))
                function empty_slice_atlas_progress(
                        event, details)
                    hb(
                        "f_coverage_atlas", event;
                        details...)
                end
                hb("f_coverage_atlas", "start")
                ta = @elapsed precomputed_atlas =
                    Solve.enumerate_full_ideal_child_atlas(
                        labels, unit, Nc, atlas_dir;
                        preferred_complement =
                            preferred_complement,
                        progress =
                            empty_slice_atlas_progress)
                hb(
                    "f_coverage_atlas", "done";
                    solved =
                        precomputed_atlas isa
                        Solve.FullIdealAtlasSolved,
                    seconds = round(ta, digits = 2))
                if precomputed_atlas isa
                   Solve.FullIdealAtlasSolved &&
                   !isempty(precomputed_atlas.solutions)
                    candidate = outcome
                    outcome = Solve.PentagonSolved(
                        precomputed_atlas.solutions,
                        Dict{String,Any}(
                            "engine" =>
                                "full_ideal_child_chart_atlas",
                            "method" =>
                                "empty_main_slice_child_atlas",
                            "main_slice_candidate" =>
                                candidate.evidence),
                        candidate.proof_context)
                    main_solution_count_override = 0
                    solution_contract_tracker =
                        request_nocat_audit ? empty_tracker : nothing
                    ts += tc + ta
                else
                    atlas_reason =
                        precomputed_atlas isa
                            Solve.FullIdealAtlasUnresolved ?
                        precomputed_atlas.reason :
                        "the replayed child atlas contains no positive point and its NOCAT result route is pending"
                    res["pentagon"] = Dict(
                        "status" => "EMPTY_CANDIDATE",
                        "seconds" =>
                            round(ts, digits = 2),
                        "certificate_seconds" =>
                            round(tc + ta, digits = 2),
                        "candidate" => outcome.evidence,
                        "reason" =>
                            "main-slice admission failed and " *
                            atlas_reason)
                    return emit("UNRESOLVED")
                end
            else
                res["pentagon"] = Dict(
                    "status" => "EMPTY_CANDIDATE",
                    "seconds" => round(ts, digits = 2),
                    "certificate_seconds" =>
                        round(tc, digits = 2),
                    "candidate" => outcome.evidence,
                    "reason" =>
                        admitted isa
                            Solve.PentagonUnresolved ?
                        admitted.reason :
                        "empty candidate did not pass C4 admission")
                return emit("UNRESOLVED")
            end
        elseif outcome isa Solve.PentagonProvedEmpty
            if request_nocat_audit
                SolverVerifierContract.finish!(find_tracker)
                SolverVerifierContract.mark_invoked!(empty_tracker)
                candidate_document = Dict{String,Any}(
                    "schema" => NOCAT_EMPTY_CANDIDATE_SCHEMA,
                    "authority" =>
                        "untrusted_empty_locus_candidate_no_verdict_no_admission_no_writer",
                    "request_id" => empty_tracker[
                        "request"]["request_id"],
                    "proof" => outcome.proof)
                SolverVerifierContract.retain_certificate_document!(
                    empty_tracker, candidate_document;
                    certificate_kind = "empty_locus",
                    artifact_schema = NOCAT_EMPTY_CANDIDATE_SCHEMA,
                    artifact_prefix = "nocat-empty-candidate-sha256-",
                    all_raw_candidate_dispositions_accounted = true)
            end
            res["pentagon"] = Dict("status" => "PROVED_EMPTY", "n_solutions" => 0,
                                   "seconds" => round(ts, digits = 2), "proof" => outcome.proof)
            return emit("EMPTY")
        end
        outcome isa Solve.PentagonSolved || error("unknown pentagon outcome $(typeof(outcome))")
        sols = outcome.solutions
        materialized_solution_paths = nothing
        if request_nocat_audit
            materialized_solution_paths = String[]
            materialized_rows = Any[]
            precomputed_materialization_origins =
                precomputed_atlas isa Solve.FullIdealAtlasSolved ?
                producer_materialization_origins(
                    precomputed_atlas.origins) : String[]
            origin_prefix =
                solution_contract_tracker === find_tracker ?
                "main-slice" : "empty-fallback-atlas"
            for (k, ft) in enumerate(sols)
                p = joinpath(outdir, "solved_$(ring)_$k.json")
                Solve.emit_spec(
                    labels, unit, Nd, ft, p; ring = ring, cat = "$k")
                push!(materialized_solution_paths, p)
                materialization_origin =
                    precomputed_atlas isa Solve.FullIdealAtlasSolved ?
                    precomputed_materialization_origins[k] : "$k"
                push!(materialized_rows, (
                    origin_id =
                        "$origin_prefix/$materialization_origin",
                    path = p))
            end
            SolverVerifierContract.retain_batch!(
                solution_contract_tracker, materialized_rows;
                artifact_schema = NOCAT_PROPOSAL_SCHEMA)
            SolverVerifierContract.finish!(solution_contract_tracker)
        end
        ncert = 0
        nchecked = 0
        for (k, ft) in enumerate(sols)
            p = if materialized_solution_paths === nothing
                path = joinpath(outdir, "solved_$(ring)_$k.json")
                Solve.emit_spec(
                    labels, unit, Nd, ft, path; ring = ring, cat = "$k")
                path
            else
                materialized_solution_paths[k]
            end
            prepared =
                Solve.Verify._prepare_scalar_fusion_parent(p)
            v = prepared.verdict
            nchecked += 1
            ncert += (v[1] == :PROVED ? 1 : 0)
            v[1] == :PROVED &&
                (verified_fusion_parents[k] =
                    prepared.parent)
            row = Dict{String,Any}(
                "k" => k, "spec" => basename(p),
                "verdict" => String(v[1]),
                "detail" => v[2])
            precomputed_atlas isa
                Solve.FullIdealAtlasSolved &&
                (row["chart_leaf"] =
                    precomputed_atlas.origins[k])
            push!(res["f_classes"], row)
            if request_nocat_audit && v[1] == :PROVED
                # C4 audits the historical proposition "there exists no fusion
                # category with this N".  One independently exact-verified
                # F-table is therefore a complete refutation of that proposition.
                # It is deliberately not a completeness claim about all F tables,
                # and no hexagon work or production ingestion follows.
                res["pentagon"] = Dict(
                    "status" => "COUNTEREXAMPLE",
                    "n_solutions" => length(sols),
                    "n_checked" => nchecked,
                    "n_certified" => ncert,
                    "seconds" => round(ts, digits = 2),
                    "solver_evidence" => outcome.evidence,
                    "counterexample_spec" => basename(p))
                return emit("COUNTEREXAMPLE")
            end
        end
        res["pentagon"] = Dict("status" => "SOLVED", "n_solutions" => length(sols),
                               "n_certified" => ncert, "seconds" => round(ts, digits = 2),
                               "solver_evidence" => outcome.evidence)
        coverage_mode = get(ENV, "AUTOTQFT_GLOBAL_F_COVERAGE", "0")
        completeness_mode = get(ENV, "AUTOTQFT_GLOBAL_F_COMPLETENESS", "0")
        coverage_route_mode =
            get(ENV, "AUTOTQFT_F_COVERAGE_ROUTE", "auto")
        request_coverage = coverage_mode == "1" || completeness_mode == "1"
        fconfig_valid = coverage_mode in ("0", "1") &&
                        completeness_mode in ("0", "1") &&
                        coverage_route_mode in (
                            "auto", "full_ideal_atlas")
        force_full_atlas =
            coverage_route_mode == "full_ideal_atlas"
        request_atlas =
            (request_coverage && fconfig_valid) ||
            request_nocat_audit
        if request_nocat_audit && !Bool(empty_tracker["invoked"])
            # The witness-search request is complete at this point.  Global
            # coverage/emptiness work belongs to a distinct set-level query.
            SolverVerifierContract.mark_invoked!(empty_tracker)
        end
        if ncert == 0 && !request_atlas
            res["pentagon"]["status"] = "UNRESOLVED"
            res["pentagon"]["reason"] =
                "no extracted pentagon point received a positive exact-verifier verdict"
            return emit("UNRESOLVED")
        end
        main_solution_count =
            main_solution_count_override === nothing ?
            length(sols) :
            Int(main_solution_count_override)
        proofdir = joinpath(outdir, "f_completeness")
        function compute_main_slice_r4()
            wd = get(ENV, "WITNESS_DIR", "")               # optional local slice witness
            wp = if request_coverage
                mkpath(proofdir)
                joinpath(proofdir, "slice_vdim.json")
            elseif isempty(wd)
                nothing
            else
                d = joinpath(wd, ring)
                mkpath(d)
                joinpath(d, "r4.json")
            end
            println(
                "stage: R4 completeness start (",
                main_solution_count, " solutions)")
            flush(stdout)
            hb(
                "r4_completeness", "start";
                n = main_solution_count,
                route = "independent_solver_main_slice")
            elapsed = @elapsed certificate =
                Solve.pentagon_completeness(
                    labels, unit, Nc, main_solution_count;
                    witness = wp,
                    proof_context = outcome.proof_context,
                    progress =
                        Solve._c4_exact_gb_progress_sink("pentagon"))
            hb(
                "r4_completeness", "done";
                certified =
                    get(certificate, "certified", nothing),
                route = "independent_solver_main_slice")
            certificate["seconds"] =
                round(elapsed, digits = 2)
            if request_coverage &&
               get(certificate, "witness", nothing) isa Dict &&
               haskey(certificate["witness"], "file")
                certificate["witness"]["file"] =
                    joinpath(
                        basename(proofdir),
                        String(certificate["witness"]["file"]))
            end
            certificate
        end
        # On the forced full-atlas route the preferred all-nonzero leaf is the
        # same transverse gauge chart, restricted to the determinant-open
        # fusion-category locus.  Defer R4 and project that independently
        # replayed leaf after the complete atlas closes.  If the atlas does not
        # close, fall back to the ordinary solver main-slice R4 computation so
        # no local proof obligation or diagnostic is silently discarded.
        defer_r4_to_atlas =
            request_atlas && force_full_atlas &&
            !isempty(Solve.pentagon_keys(labels, unit, Nc))
        cert = nothing
        if defer_r4_to_atlas
            println(
                "stage: R4 completeness deferred to full-ideal atlas preferred chart")
            flush(stdout)
            hb(
                "r4_completeness", "deferred";
                route = Solve.FULL_IDEAL_ATLAS_R4_ROUTE)
        else
            cert = compute_main_slice_r4()
        end
        # R4 remains deliberately local.  Global coverage is a separate
        # certificate below and never follows from this projection alone.
        verdicts = String[String(r["verdict"]) for r in res["f_classes"]]
        accounting = Dict{String,Any}(
            "total" => length(verdicts),
            "proved" => count(==("PROVED"), verdicts),
            "disproved" => count(==("DISPROVED"), verdicts),
            "unresolved" => count(v -> !(v in ("PROVED", "DISPROVED")), verdicts))
        coverage = Dict{String,Any}(
            "scope" => "all_nondegenerate_gauge_orbits",
            "certified" => false, "route" => "main_slice_only",
            "reason" => fconfig_valid ?
                        "global gauge-orbit coverage was not requested" :
                        "invalid global F coverage/completeness setting")
        if precomputed_atlas === nothing &&
           (isempty(Solve.pentagon_keys(labels, unit, Nc)) ||
            (request_coverage && !force_full_atlas))
            function coverage_progress(stage, event; extra...)
                hb("f_coverage_" * stage, event; extra...)
            end
            hb("f_coverage", "start")
            tf = @elapsed coverage = Solve.certify_positive_coverage(
                labels, unit, Nc, cert, accounting, proofdir;
                proof_context = outcome.proof_context,
                progress = coverage_progress)
            hb("f_coverage", "done";
               certified = get(coverage, "certified", false),
               route = get(coverage, "route", "main_slice_only"),
               seconds = round(tf, digits = 2))
        end
        atlas_origins =
            precomputed_atlas isa
                Solve.FullIdealAtlasSolved ?
            precomputed_atlas.origins : nothing
        completed_atlas = precomputed_atlas
        if precomputed_atlas isa
           Solve.FullIdealAtlasSolved
            coverage =
                Solve.certify_full_ideal_child_atlas(
                    precomputed_atlas, accounting)
        end
        if request_atlas &&
           precomputed_atlas === nothing &&
           !get(coverage, "certified", false)
            preferred_complement = collect(
                Int, get(
                    outcome.proof_context,
                    :gauge_complement, Int[]))
            function atlas_progress(event, details)
                hb("f_coverage_atlas", event; details...)
            end
            hb("f_coverage_atlas", "start")
            ta = @elapsed atlas =
                Solve.enumerate_full_ideal_child_atlas(
                    labels, unit, Nc, proofdir;
                    preferred_complement =
                        preferred_complement,
                    progress = atlas_progress)
            hb(
                "f_coverage_atlas", "done";
                solved =
                    atlas isa Solve.FullIdealAtlasSolved,
                seconds = round(ta, digits = 2))
            if atlas isa Solve.FullIdealAtlasSolved
                completed_atlas = atlas
                if isempty(atlas.solutions)
                    coverage = Dict{String,Any}(
                        "scope" =>
                            "all_nondegenerate_gauge_orbits",
                        "certified" => false,
                        "route" => "main_slice_only",
                        "reason" =>
                            "the replayed child atlas is empty; global NOCAT admission requires its dedicated result route")
                else
                    sols = atlas.solutions
                    atlas_origins = atlas.origins
                    atlas_solution_paths = nothing
                    if request_nocat_audit
                        atlas_solution_paths = String[]
                        atlas_materialized_rows = Any[]
                        atlas_materialization_origins =
                            producer_materialization_origins(atlas.origins)
                        for (k, ft) in enumerate(sols)
                            p = joinpath(
                                outdir,
                                "atlas_$(ring)_$k.json")
                            Solve.emit_spec(
                                labels, unit, Nd, ft, p;
                                ring = ring,
                                cat = "atlas_$k")
                            push!(atlas_solution_paths, p)
                            push!(atlas_materialized_rows, (
                                origin_id =
                                    "full-ideal-atlas/" *
                                    atlas_materialization_origins[k],
                                path = p))
                        end
                        SolverVerifierContract.retain_batch!(
                            empty_tracker, atlas_materialized_rows;
                            artifact_schema = NOCAT_PROPOSAL_SCHEMA)
                        SolverVerifierContract.finish!(empty_tracker)
                    end
                    res["f_classes"] = Any[]
                    empty!(verified_fusion_parents)
                    ncert = 0
                    nchecked = 0
                    for (k, ft) in enumerate(sols)
                        p = if atlas_solution_paths === nothing
                            path = joinpath(
                                outdir,
                                "atlas_$(ring)_$k.json")
                            Solve.emit_spec(
                                labels, unit, Nd, ft, path;
                                ring = ring,
                                cat = "atlas_$k")
                            path
                        else
                            atlas_solution_paths[k]
                        end
                        prepared =
                            Solve.Verify._prepare_scalar_fusion_parent(p)
                        verdict = prepared.verdict
                        nchecked += 1
                        ncert +=
                            verdict[1] == :PROVED ? 1 : 0
                        verdict[1] == :PROVED &&
                            (verified_fusion_parents[k] =
                                prepared.parent)
                        push!(
                            res["f_classes"],
                            Dict(
                                "k" => k,
                                "spec" => basename(p),
                                "verdict" =>
                                    String(verdict[1]),
                                "detail" => verdict[2],
                                "chart_leaf" =>
                                    atlas.origins[k]))
                        if request_nocat_audit &&
                           verdict[1] == :PROVED
                            res["pentagon"] =
                                Dict(
                                    "status" =>
                                        "COUNTEREXAMPLE",
                                    "n_solutions" =>
                                        length(sols),
                                    "n_checked" => nchecked,
                                    "n_certified" => ncert,
                                    "seconds" =>
                                        round(
                                            ts + ta;
                                            digits = 2),
                                    "solver_evidence" =>
                                        outcome.evidence,
                                    "counterexample_spec" =>
                                        basename(p))
                            return emit("COUNTEREXAMPLE")
                        end
                    end
                    res["pentagon"]["n_solutions"] =
                        length(sols)
                    res["pentagon"]["n_certified"] = ncert
                    verdicts = String[
                        String(row["verdict"])
                        for row in res["f_classes"]]
                    accounting = Dict{String,Any}(
                        "total" => length(verdicts),
                        "proved" =>
                            count(==("PROVED"), verdicts),
                        "disproved" =>
                            count(==("DISPROVED"), verdicts),
                        "unresolved" =>
                            count(
                                verdict ->
                                    !(verdict in
                                      ("PROVED", "DISPROVED")),
                                verdicts))
                    coverage =
                        Solve.certify_full_ideal_child_atlas(
                            atlas, accounting)
                    if ncert == 0
                        res["pentagon"]["status"] =
                            "UNRESOLVED"
                        res["pentagon"]["reason"] =
                            "no determinant-nonzero child-atlas point received a positive exact-verifier verdict"
                        return emit("UNRESOLVED")
                    end
                end
            else
                coverage = Dict{String,Any}(
                    "scope" =>
                        "all_nondegenerate_gauge_orbits",
                    "certified" => false,
                    "route" => "main_slice_only",
                    "reason" =>
                        "full-ideal child atlas unresolved: " *
                        atlas.reason)
            end
        end
        if ncert == 0
            res["pentagon"]["status"] = "UNRESOLVED"
            res["pentagon"]["reason"] =
                "no globally enumerated determinant-nonzero point received a positive exact-verifier verdict"
            return emit("UNRESOLVED")
        end
        if cert === nothing
            if completed_atlas isa Solve.FullIdealAtlasSolved &&
               get(coverage, "certified", false) &&
               get(coverage, "route", "") ==
                   "full_ideal_child_chart_atlas"
                projected = try
                    Solve.full_ideal_atlas_preferred_r4(
                        completed_atlas)
                catch err
                    hb(
                        "r4_completeness",
                        "projection_failed";
                        route =
                            Solve.FULL_IDEAL_ATLAS_R4_ROUTE,
                        error_type =
                            String(nameof(typeof(err))))
                    nothing
                end
                if projected === nothing
                    cert = compute_main_slice_r4()
                else
                    cert = projected
                    hb(
                        "r4_completeness", "derived";
                        certified = true,
                        route =
                            Solve.FULL_IDEAL_ATLAS_R4_ROUTE,
                        atlas_leaf_id =
                            cert["atlas_leaf_id"])
                end
            else
                cert = compute_main_slice_r4()
            end
        end
        res["r4"] = cert
        certidx = [Int(r["k"]) for r in res["f_classes"] if r["verdict"] == "PROVED"]
        quotient = Dict{String,Any}(
            "scope" => "catalogue_entries",
            "equivalence" => "equivalence@v1:Aut(N)_semidirect_Gauge",
            "certified" => false, "route" => "pending",
            "reason" => "the exact Aut(N)-by-gauge quotient did not close")
        if !isempty(certidx) && accounting["unresolved"] == 0
            ks = Solve.pentagon_keys(labels, unit, Nc)
            tg = @elapsed q = GaugeClasses.classify_orbits(
                [sols[i] for i in certidx], ks, labels, unit, Nd)
            cls = [[certidx[i] for i in c] for c in q["classes"]]
            orbits = [[certidx[i] for i in orbit] for orbit in q["orbits"]]
            res["gauge"] = Dict(
                "scope" => "certified_f_tables",
                "certified" => get(q, "certified", false),
                "method" => q["method"],
                "n_classes" => length(cls), "classes" => cls,
                "n_orbits" => length(orbits), "orbits" => orbits,
                "automorphisms" => q["automorphisms"],
                "seconds" => round(tg, digits = 2))
            byk = Dict(k => ci for (ci, c) in enumerate(cls) for k in c)
            for r in res["f_classes"]
                haskey(byk, Int(r["k"])) && (r["gauge_class"] = byk[Int(r["k"])])
            end
            if get(q, "certified", false)
                trivial = isempty(ks) && length(certidx) == 1
                quotient = Dict{String,Any}(
                    "scope" => "catalogue_entries",
                    "equivalence" => "equivalence@v1:Aut(N)_semidirect_Gauge",
                    "certified" => true,
                    "route" => trivial ? "trivial" : "exact_aut_gauge_orbits",
                    "reason" => trivial ?
                                "the unique trivial table is the unique equivalence@v1 orbit" :
                                "exact gauge signatures and exhaustive Aut(N) partition all certified tables",
                    "trust" => trivial ? "theorem" : "exact_checker",
                    "n_gauge_classes" => length(cls), "n_orbits" => length(orbits),
                    "gauge_classes" => cls, "orbits" => orbits,
                    "automorphisms" => q["automorphisms"])
                membership_witnesses = [
                    Dict{String,Any}(
                        "source_class" =>
                            Int(edge["source_class"]),
                        "source" =>
                            certidx[Int(edge["source"])],
                        "automorphism" =>
                            Int(edge["automorphism"]),
                        "target_class" =>
                            Int(edge["target_class"]),
                        "target" =>
                            certidx[Int(edge["target"])])
                    for edge in
                        q["membership_witnesses"]]
                quotient["membership_witnesses"] =
                    membership_witnesses
                quotient["membership_replay"] =
                    q["membership_replay"]
                if atlas_origins !== nothing
                    quotient["chart_origins"] = [
                        Dict{String,Any}(
                            "k" => i,
                            "leaf_id" =>
                                atlas_origins[i])
                        for i in eachindex(atlas_origins)]
                    quotient["cross_chart_orbits"] = [
                        Dict{String,Any}(
                            "members" => orbit,
                            "leaf_ids" => sort!(
                                unique(
                                    [atlas_origins[i]
                                     for i in orbit])))
                        for orbit in orbits
                        if length(
                            unique(
                                [atlas_origins[i]
                                 for i in orbit])) > 1]
                    quotient["cross_chart_memberships"] = [
                        edge for edge in
                            membership_witnesses
                        if atlas_origins[
                               Int(edge["source"])] !=
                           atlas_origins[
                               Int(edge["target"])]]
                end
            else
                quotient["reason"] =
                    "an Aut(N) image is absent from the extracted certified table set"
            end
        end
        overall = get(coverage, "certified", false) &&
                  get(quotient, "certified", false)
        res["f_completeness"] = Dict{String,Any}(
            "scope" => "all_catalogue_entries_under_equivalence_v1",
            "certified" => overall,
            "reason" => overall ?
                        "global coverage and the equivalence@v1 quotient are certified" :
                        (!get(coverage, "certified", false) ?
                         "global gauge-orbit coverage is incomplete" :
                         "gauge-orbit coverage is complete but quotient completeness is pending"),
            "coverage" => coverage, "quotient" => quotient,
            "terminal_verifier" => accounting)
        ftabs = sols
    end

    # ---- R layer: hexagons per certified F, classifier per braiding ----
    # Retain the exact pairs in memory until the joint F/R equivalence quotient
    # closes.  `braidings` remains the raw-solution list; catalogue identity is
    # recorded separately below.
    braided_pairs = Any[]
    braided_pair_rows = Any[]
    for r in res["f_classes"]
        r["verdict"] == "PROVED" || continue
        k = Int(r["k"])
        ft = ftabs[haveF ? 1 : k]
        println("stage: hexagon solve start (F-class ", k, ")"); flush(stdout)
        hb("hexagon_solve", "start"; f_k = k)
        th = @elapsed hs = try
            Solve.solve_hexagon(labels, unit, Nd, ft)
        catch err
            (:ERRVAL, sprint(showerror, err))              # flag-and-continue INSIDE the ring too
        end
        hb("hexagon_solve", "done"; f_k = k)
        secs = round(th, digits = 2)
        if hs isa Tuple && hs[1] === :ERRVAL
            push!(res["braidings"], Dict("f_k" => k, "status" => "ERROR", "detail" => hs[2], "seconds" => secs))
        elseif hs isa Tuple
            push!(res["braidings"], Dict("f_k" => k, "status" => "INVALID", "detail" => hs[2], "seconds" => secs))
        elseif hs === nothing
            push!(res["braidings"], Dict("f_k" => k, "status" => "UNRESOLVED",
                                         "detail" => "hexagon ideal not 0-dim / not triangular", "seconds" => secs))
        else
            parent = get(
                verified_fusion_parents, k, nothing)
            parent === nothing && error(
                "certified F-class $k has no process-local exact proof state")
            child_paths = String[]
            for (m, rt) in enumerate(hs)
                p = joinpath(outdir, "solved_$(ring)_$(k)_R$m.json")
                Solve.emit_spec(labels, unit, Nd, ft, p; rtab = rt, ring = ring, cat = "$(k)_R$m")
                push!(child_paths, p)
            end
            child_results =
                Solve.Verify._verify_modular_children(
                    parent, child_paths)
            length(child_results) == length(hs) || error(
                "modular child verifier returned the wrong batch length")
            for (m, rt) in enumerate(hs)
                v = child_results[m].verdict
                data = length(v) >= 3 ? v[3] : Dict{String,Any}()
                row = Dict{String,Any}(
                    "f_k" => k, "k" => m,
                    "spec" => basename(child_paths[m]),
                    "verdict" => String(v[1]), "detail" => v[2],
                    "seconds" => secs)
                merge!(row, profile_data(data))
                push!(res["braidings"], row)
                push!(braided_pairs, (ft, rt))
                push!(braided_pair_rows, row)
            end
            # S2 in the PRODUCTION chain: hexagon completeness per certified F (the middle
            # quantifier is certified inline, not left to a separate campaign)
            hexproof = joinpath(outdir, "hex_completeness")
            mkpath(hexproof)
            wh = joinpath(hexproof, "hex_$k.json")
            println("stage: hexagon completeness start (F-class ", k, ")"); flush(stdout)
            hb("hexagon_completeness", "start"; f_k = k)
            tc = @elapsed hc = Solve.hexagon_completeness(
                labels, unit, Nd, ft, length(hs);
                witness = wh,
                progress = Solve._c4_exact_gb_progress_sink("hexagon"))
            hb("hexagon_completeness", "done"; f_k = k)
            if get(hc, "witness", nothing) isa Dict &&
               haskey(hc["witness"], "file")
                hc["witness"]["file"] =
                    joinpath(basename(hexproof), String(hc["witness"]["file"]))
            end
            hc["seconds"] = round(tc, digits = 2)
            hc["f_k"] = k
            push!(get!(res, "hex_completeness", Any[]), hc)
        end
    end

    # ---- global braided completeness: parent cover + every raw R solution +
    #      exact joint (F,R) quotient ---------------------------------------
    #
    # A hexagon vdim certificate counts raw R tables for one displayed F
    # table.  It does not quotient an F-preserving residual gauge action on R,
    # and it does not merge relabelled F representatives.  The exact
    # `Aut(N) semidirect Gauge` quotient therefore uses the joint character
    # matrix across every certified F table and every extracted R table.
    if !haveF
        proved_f = sort([
            Int(r["k"]) for r in res["f_classes"]
            if r["verdict"] == "PROVED"])
        hex_rows = Dict(
            Int(hc["f_k"]) => hc for hc in get(res, "hex_completeness", Any[]))
        pair_counts = Dict(
            k => count(row -> Int(row["f_k"]) == k, braided_pair_rows)
            for k in proved_f)
        covered_f = sort([
            k for k in proved_f
            if haskey(hex_rows, k) &&
               get(hex_rows[k], "certified", false) &&
               get(hex_rows[k], "trust", "") in ("theorem", "witnessed") &&
               get(hex_rows[k], "extracted", -1) == pair_counts[k]])
        solution_coverage = Dict{String,Any}(
            "scope" => "all_raw_hexagon_solutions_per_certified_f_table",
            "certified" => covered_f == proved_f,
            "reason" => covered_f == proved_f ?
                "every certified F table has a theorem or independently replayed exact distinct-solution count" :
                "one or more certified F tables lacks an admitted exact hexagon-solution count",
            "parent_f_indices" => proved_f,
            "covered_f_indices" => covered_f)

        rejected_tags = Set([
            "DISPROVED", "INPUT_INVALID", "GATE_FAILED"])
        n_classified = count(
            row -> String(get(row, "verdict", "")) in
                   CURRENT_BRAIDED_TERMINAL_VERDICTS,
            braided_pair_rows)
        n_rejected = count(
            row -> String(get(row, "verdict", "")) in rejected_tags,
            braided_pair_rows)
        # Fail closed on every unknown or future tag.  A new classifier type
        # becomes terminal only through an explicit contract/version update;
        # an arbitrary string can never satisfy the middle quantifier.
        n_unresolved =
            length(braided_pair_rows) -
            n_classified - n_rejected
        terminal = Dict{String,Any}(
            "total" => length(braided_pair_rows),
            "classified" => n_classified,
            "rejected" => n_rejected,
            "unresolved" => n_unresolved)

        pair_manifest = [
            Dict("pair" => i, "f_k" => Int(row["f_k"]),
                 "r_k" => Int(row["k"]))
            for (i, row) in enumerate(braided_pair_rows)]
        quotient = Dict{String,Any}(
            "scope" => "catalogue_entries",
            "equivalence" => "equivalence@v1:Aut(N)_semidirect_Gauge_on_F_and_R",
            "gauge_action_ruleset" => GaugeClasses.JOINT_GAUGE_RULESET,
            "certified" => false, "route" => "pending",
            "reason" => "the exact joint F/R quotient did not close",
            "pairs" => pair_manifest)
        can_quotient =
            get(solution_coverage, "certified", false) &&
            n_rejected == 0 && n_unresolved == 0
        if can_quotient
            fkeys = Solve.pentagon_keys(labels, unit, Nc)
            non = [x for x in labels if x != unit]
            rkeys = NTuple{3,String}[
                (a, b, c) for a in non for b in non for c in labels
                if Nc(a, b, c)]
            tq = @elapsed q = GaugeClasses.classify_braided_orbits(
                braided_pairs, fkeys, rkeys, labels, unit, Nd)
            classes = q["classes"]
            orbits = q["orbits"]
            quotient = Dict{String,Any}(
                "scope" => "catalogue_entries",
                "equivalence" =>
                    "equivalence@v1:Aut(N)_semidirect_Gauge_on_F_and_R",
                "gauge_action_ruleset" =>
                    GaugeClasses.JOINT_GAUGE_RULESET,
                "certified" => get(q, "certified", false),
                "route" => "exact_joint_aut_gauge_orbits",
                "reason" => get(q, "certified", false) ?
                    "joint F/R zero-pattern and character invariants plus replayed exhaustive Aut(N) memberships partition every exact pair" :
                    "an Aut(N) image is absent or the exact joint membership replay failed",
                "trust" => "exact_checker",
                "n_gauge_classes" => length(classes),
                "n_orbits" => length(orbits),
                "gauge_classes" => classes,
                "orbits" => orbits,
                "automorphisms" => q["automorphisms"],
                "membership_witnesses" =>
                    q["membership_witnesses"],
                "membership_replay" =>
                    q["membership_replay"],
                "pairs" => pair_manifest,
                "seconds" => round(tq, digits = 2))
            for (ci, members) in enumerate(classes), i in members
                braided_pair_rows[i]["braided_gauge_class"] = ci
            end
            for (oi, members) in enumerate(orbits), i in members
                braided_pair_rows[i]["braided_equivalence_orbit"] = oi
            end
        end
        parent_complete =
            haskey(res, "f_completeness") &&
            get(res["f_completeness"], "certified", false)
        braided_complete =
            parent_complete &&
            get(solution_coverage, "certified", false) &&
            get(quotient, "certified", false) &&
            n_rejected == 0 && n_unresolved == 0
        res["braided_completeness"] = Dict{String,Any}(
            "scope" => "all_braided_catalogue_entries_under_equivalence_v1",
            "certified" => braided_complete,
            "reason" => braided_complete ?
                "global F coverage, every per-F raw hexagon solution set, terminal checking, and the exact joint F/R quotient are certified" :
                !parent_complete ?
                "global F catalogue completeness is not certified" :
                !get(solution_coverage, "certified", false) ?
                "one or more raw hexagon solution sets is not admitted as complete" :
                n_rejected != 0 || n_unresolved != 0 ?
                "one or more extracted F/R pairs lacks a positive terminal classifier verdict" :
                "the exact joint F/R equivalence quotient is incomplete",
            "parent_f_completeness" => parent_complete,
            "solution_coverage" => solution_coverage,
            "quotient" => quotient,
            "terminal_verifier" => terminal)
    end
    coverage_request = get(ENV, "AUTOTQFT_GLOBAL_F_COVERAGE", "0")
    completeness_request = get(ENV, "AUTOTQFT_GLOBAL_F_COMPLETENESS", "0")
    coverage_route_request =
        get(ENV, "AUTOTQFT_F_COVERAGE_ROUTE", "auto")
    if !(coverage_request in ("0", "1")) ||
       !(completeness_request in ("0", "1")) ||
       !(coverage_route_request in ("auto", "full_ideal_atlas")) ||
       (coverage_request == "1" &&
        (!haskey(res, "f_completeness") ||
         !get(
             get(
                 res["f_completeness"], "coverage",
                 Dict{String,Any}()),
             "certified", false))) ||
       (completeness_request == "1" &&
        (!haskey(res, "f_completeness") ||
         !get(res["f_completeness"], "certified", false))) ||
       !braided_completeness_setting_valid ||
       (request_braided_completeness &&
        (!haskey(res, "braided_completeness") ||
         !get(res["braided_completeness"], "certified", false)))
        return emit("UNRESOLVED")
    end
    emit("OK")
end

length(ARGS) in (2, 3) ||
    (println(
        "usage: ring_runner.jl <intake-spec.json> <out_dir> " *
        "[nocat-contract-attempt-dir]"); exit(2))
main(ARGS[1], ARGS[2], length(ARGS) == 3 ? ARGS[3] : nothing)
