#!/usr/bin/env julia
# Candidate-scoped first-positive solver route.
#
# This runner is deliberately separate from ring_runner.jl.  It never emits a
# ring_result, EMPTY/NOCAT result, coverage certificate, equivalence quotient,
# novelty decision, or product record.  A positive appears only after one
# complete exact spec passes the same Verify.jl method named by the requested
# profile.  Every other path is UNRESOLVED.
#
# Scientific limitation recorded in every positive artifact: the current
# Solve.solve_pentagon / solve_hexagon APIs materialize their current exact
# solution lists before returning.  This runner exposes only the first member
# that passes the exact verifier and stops downstream work; it makes no
# solution-family exhaustion claim and does not pretend the underlying solver
# is streaming.

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
using .Solve
using .ExactRuntimeProbe
import JSON
import SHA

const RESULT_SCHEMA = "first-positive-result@v1"
const AUTHORITY =
    "exact_local_positive_solver_result_no_admission_no_writer"
const RESULT_FILE = "first_positive_result.json"
const POSITIVE_SPEC_FILE = "verified_positive_spec.json"
const CLAIM_LIMITS = Dict{String,Any}(
    "negative_or_nonexistence_claim" => "FORBIDDEN",
    "solution_family_exhaustion" => "NOT_CLAIMED",
    "global_equivalence_quotient_exhaustion" => "NOT_CLAIMED",
    "coverage_manifest_exhaustion" => "NOT_CLAIMED",
    "candidate_distinctness_or_novelty" => "NOT_CLAIMED",
    "product_ingest" => "FORBIDDEN",
    "product_writer" => "FORBIDDEN")
const FRESH_REPLAY = Dict{String,Any}(
    "requirement" => "REQUIRED_BEFORE_ADMISSION",
    "required_artifact_schema" => "first-positive-replay@v1",
    "carried_by_this_result" => false)

sha256hex(raw::Vector{UInt8}) = bytes2hex(SHA.sha256(raw))
sha256hex(path::String) = sha256hex(read(path))

function result_id(body)
    raw = Vector{UInt8}(codeunits(
        "autoTQFT\0first-positive-result@v1\0" *
        Solve._cjson(body)))
    "first-positive-result-sha256:" * sha256hex(raw)
end

function verifier_method(presentation, profile)
    presentation == "scalar@v1" &&
        profile == "fusion_category" &&
        return "Verify.verify_fusion_category"
    presentation == "scalar@v1" &&
        profile == "braided_fusion_category" &&
        return "Verify.verify_braided"
    presentation == "multiplicity@v2" &&
        profile == "fusion_category" &&
        return "Verify.verify_fusion_category_v2"
    presentation == "multiplicity@v2" &&
        profile == "braided_fusion_category" &&
        return "Verify.verify_braided_v2"
    nothing
end

function verify_profile(path, presentation, profile)
    presentation == "scalar@v1" &&
        profile == "fusion_category" &&
        return Solve.Verify.verify_fusion_category(path)
    presentation == "scalar@v1" &&
        profile == "braided_fusion_category" &&
        return Solve.Verify.verify_braided(path)
    presentation == "multiplicity@v2" &&
        profile == "fusion_category" &&
        return Solve.Verify.verify_fusion_category_v2(path)
    presentation == "multiplicity@v2" &&
        profile == "braided_fusion_category" &&
        return Solve.Verify.verify_braided_v2(path)
    (:UNSUPPORTED, "no released exact verifier for requested profile")
end

function result_document(prefix, execution, runtime_attestation)
    body = deepcopy(prefix)
    body["runtime_attestation"] = deepcopy(runtime_attestation)
    body["execution"] = execution
    body["claim_limits"] = deepcopy(CLAIM_LIMITS)
    body["fresh_replay"] = deepcopy(FRESH_REPLAY)
    Dict{String,Any}(
        "schema" => RESULT_SCHEMA,
        "result_id" => result_id(body),
        "body" => body)
end

function emit_result(outdir, document)
    path = joinpath(outdir, RESULT_FILE)
    ispath(path) && error("first-positive result already exists")
    open(path, "w") do io
        write(io, Solve._cjson(document))
    end
    document
end

function unresolved(prefix, route, reason, runtime_attestation)
    result_document(prefix, Dict{String,Any}(
        "outcome" => "UNRESOLVED",
        "route" => route,
        "reason" => reason), runtime_attestation)
end

function positive(
        prefix, outdir, source_spec, route, verdict,
        runtime_attestation)
    target = joinpath(outdir, POSITIVE_SPEC_FILE)
    ispath(target) && error("positive output spec already exists")
    cp(source_spec, target; force = false)
    raw = read(target)
    request = prefix["request"]
    presentation = String(request["presentation_profile"])
    profile = String(request["blocking_profile"])
    method = verifier_method(presentation, profile)
    method === nothing && error("positive route lacks an exact verifier")
    result_document(prefix, Dict{String,Any}(
        "outcome" => "VERIFIED_POSITIVE",
        "route" => route,
        "output_spec" => Dict{String,Any}(
            "file" => POSITIVE_SPEC_FILE,
            "schema" => "spec@v3",
            "indexing" => presentation,
            "file_sha256" => sha256hex(raw),
            "byte_length" => length(raw)),
        "verifier" => Dict{String,Any}(
            "implementation" => method,
            "profile" => profile,
            "outcome" => "PROVED",
            "detail" => String(verdict[2])),
        "solver_list_semantics" =>
            "first_exposed_verified_witness_only_no_exhaustion_inference"),
        runtime_attestation)
end

function validate_request(specpath, requestpath)
    request = JSON.parsefile(requestpath)
    Set(keys(request)) ==
        Set(["schema", "body_prefix", "runtime_attestation"]) ||
        error("first-positive request fields changed")
    request["schema"] == "first-positive-run-request@v1" ||
        error("unsupported first-positive request")
    prefix = request["body_prefix"]
    runtime_attestation = request["runtime_attestation"]
    runtime_attestation isa AbstractDict ||
        error("first-positive runtime attestation is absent")
    runtime_attestation["schema"] ==
        "exact-runtime-attestation@v1" ||
        error("unsupported first-positive runtime attestation")
    runtime_attestation["observation_context"] ==
        "first_positive_solver_process" ||
        error("first-positive runtime context changed")
    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        runtime_attestation["body"][key] == observed[key] ||
            error("first-positive runtime observation changed at $key")
    end
    prefix["authority"] == AUTHORITY ||
        error("first-positive request authority changed")
    input = prefix["input_spec"]
    input isa AbstractDict ||
        error("first-positive runner requires an exact spec")
    raw = read(specpath)
    input["schema"] == "spec@v3" ||
        error("first-positive runner requires spec@v3")
    input["file_sha256"] == sha256hex(raw) ||
        error("first-positive input digest is stale")
    Int(input["byte_length"]) == length(raw) ||
        error("first-positive input length is stale")
    prefix["candidate"]["payload_file_sha256"] == sha256hex(raw) ||
        error("candidate payload digest is stale")
    prefix["candidate"]["payload_byte_length"] == length(raw) ||
        error("candidate payload length is stale")
    document = Solve.Verify.load_spec_document(specpath)
    String(document["schema"]) == "spec@v3" ||
        error("first-positive exact input is not spec@v3")
    presentation = String(prefix["request"]["presentation_profile"])
    String(document["indexing"]) == presentation ||
        error("first-positive presentation profile is stale")
    String(input["indexing"]) == presentation ||
        error("first-positive input binding indexing is stale")
    prefix, document, runtime_attestation
end

function main(specpath, requestpath, outdir)
    mkpath(outdir)
    prefix, document, runtime_attestation =
        validate_request(specpath, requestpath)
    request = prefix["request"]
    presentation = String(request["presentation_profile"])
    profile = String(request["blocking_profile"])
    verifier_method(presentation, profile) === nothing &&
        return emit_result(
            outdir,
            unresolved(
                prefix, "not_attempted",
                "BLOCKING_PROFILE_HAS_NO_RELEASED_POSITIVE_ROUTE",
                runtime_attestation))

    # A complete supplied presentation is the cheapest scientifically exact
    # route.  Extra data outside the blocking profile remain byte-bound but do
    # not silently raise that profile.
    direct = try
        verify_profile(specpath, presentation, profile)
    catch
        nothing
    end
    if direct !== nothing && direct[1] == :PROVED
        return emit_result(
            outdir,
            positive(
                prefix, outdir, specpath,
                "supplied_exact_presentation", direct,
                runtime_attestation))
    end

    # A claimed exact presentation asserts coordinate closure for the selected
    # blocking profile.  It is one proposition: verify these exact bytes.
    # Completing or replacing them would create a different candidate under
    # the original envelope identity.  Only partial_exact_constraints may
    # enter a solver route below.
    payload_kind = String(prefix["candidate"]["payload_kind"])
    if payload_kind == "claimed_exact_presentation"
        return emit_result(
            outdir,
            unresolved(
                prefix, "not_attempted",
                "CLAIMED_EXACT_PRESENTATION_DID_NOT_VERIFY",
                runtime_attestation))
    end
    payload_kind == "partial_exact_constraints" ||
        error("solver completion requires partial exact constraints")

    # There is a complete local matrix verifier but no general matrix solver.
    # A supplied exact matrix presentation can succeed above; a partial one
    # stays unresolved and gains no negative or quotient meaning.
    if presentation == "multiplicity@v2"
        return emit_result(
            outdir,
            unresolved(
                prefix, "not_attempted",
                "MATRIX_SOLVER_NOT_IMPLEMENTED_FOR_PARTIAL_PRESENTATION",
                runtime_attestation))
    end

    loaded = try
        Solve.Verify.load_spec(specpath)
    catch
        nothing
    end
    loaded === nothing &&
        return emit_result(
            outdir,
            unresolved(
                prefix, "not_attempted",
                "NO_EXACT_VERIFIED_POSITIVE",
                runtime_attestation))
    labels, unit, Nd, supplied_f, supplied_r = loaded
    ring = String(document["ring"])

    if profile == "braided_fusion_category" && !isempty(supplied_r)
        # A supplied R table is an exact candidate constraint, never a hint.
        # The failed direct check above means that exact presentation was not
        # proved.  Replacing it with another solver-produced R would change the
        # candidate proposition and is therefore forbidden.
        return emit_result(
            outdir,
            unresolved(
                prefix, "not_attempted",
                "SUPPLIED_EXACT_CONSTRAINTS_DID_NOT_VERIFY",
                runtime_attestation))
    end

    function braid_candidate(ft, f_index, route, workdir)
        hs = try
            Solve.solve_hexagon(labels, unit, Nd, ft)
        catch
            nothing
        end
        hs isa AbstractVector || return nothing
        for (r_index, rt) in enumerate(hs)
            candidate = joinpath(
                workdir,
                "braided_$(f_index)_$(r_index).json")
            Solve.emit_spec(
                labels, unit, Nd, ft, candidate;
                rtab = rt, ring = ring,
                cat = "$(f_index)_R$(r_index)")
            verdict = try
                Solve.Verify.verify_braided(candidate)
            catch
                nothing
            end
            verdict !== nothing && verdict[1] == :PROVED &&
                return positive(
                    prefix, outdir, candidate, route, verdict,
                    runtime_attestation)
        end
        nothing
    end

    # A complete supplied F table with missing R data is a real braided search
    # input.  It becomes positive only after one exact R table passes both
    # hexagons.  Partial or inconsistent F data are not silently discarded.
    if !isempty(supplied_f)
        profile == "braided_fusion_category" ||
            return emit_result(
                outdir,
                unresolved(
                    prefix, "not_attempted",
                    "PARTIAL_SCALAR_CONSTRAINT_SOLVER_NOT_IMPLEMENTED",
                    runtime_attestation))
        fusion_verdict = try
            Solve.Verify.verify_fusion_category(specpath)
        catch
            nothing
        end
        (fusion_verdict !== nothing && fusion_verdict[1] == :PROVED) ||
            return emit_result(
                outdir,
                unresolved(
                    prefix, "not_attempted",
                    "PARTIAL_SCALAR_CONSTRAINT_SOLVER_NOT_IMPLEMENTED",
                    runtime_attestation))
        document = mktempdir() do workdir
            braid_candidate(
                supplied_f, 1,
                "scalar_hexagon_first_verified", workdir)
        end
        document === nothing &&
            return emit_result(
                outdir,
                unresolved(
                    prefix, "scalar_hexagon_first_verified",
                    "NO_EXACT_VERIFIED_POSITIVE",
                    runtime_attestation))
        return emit_result(outdir, document)
    end
    profile == "braided_fusion_category" && !isempty(supplied_r) &&
        return emit_result(
            outdir,
            unresolved(
                prefix, "not_attempted",
                "PARTIAL_SCALAR_CONSTRAINT_SOLVER_NOT_IMPLEMENTED",
                runtime_attestation))

    Nc(a, b, c) = get(Nd, (a, b, c), 0) > 0

    function inspect_tables(tables, atlas_route)
        mktempdir() do workdir
            for (f_index, ft) in enumerate(tables)
                candidate = joinpath(workdir, "fusion_$(f_index).json")
                Solve.emit_spec(
                    labels, unit, Nd, ft, candidate;
                    rtab = supplied_r,
                    ring = ring,
                    cat = atlas_route ? "atlas_$(f_index)" : "$(f_index)")
                fusion_verdict = try
                    Solve.Verify.verify_fusion_category(candidate)
                catch
                    nothing
                end
                fusion_verdict !== nothing &&
                    fusion_verdict[1] == :PROVED || continue
                if profile == "fusion_category"
                    return positive(
                        prefix, outdir, candidate,
                        atlas_route ?
                            "scalar_full_ideal_first_verified" :
                            "scalar_pentagon_first_verified",
                        fusion_verdict,
                        runtime_attestation)
                end
                braided = braid_candidate(
                    ft, f_index,
                    atlas_route ?
                        "scalar_full_ideal_hexagon_first_verified" :
                        "scalar_hexagon_first_verified",
                    workdir)
                braided === nothing || return braided
            end
            nothing
        end
    end

    # The exact solver may materialize more than one table.  We deliberately
    # expose and bind only the first exact-verifier positive.
    outcome = try
        Solve.solve_pentagon(labels, unit, Nc)
    catch
        nothing
    end
    if outcome isa Solve.PentagonSolved
        found = inspect_tables(outcome.solutions, false)
        found === nothing || return emit_result(outdir, found)
    end

    # A main-slice miss is not a negative result.  Use the already-existing
    # complete full-ideal chart machinery as a proposal fallback, but retain
    # none of its leaf counts, cover metadata, or completeness authority in
    # this result.  Only a separately exact-verified presentation may escape.
    atlas = try
        mktempdir() do atlasdir
            Solve.enumerate_full_ideal_child_atlas(
                labels, unit, Nc, atlasdir)
        end
    catch
        nothing
    end
    if atlas isa Solve.FullIdealAtlasSolved
        found = inspect_tables(atlas.solutions, true)
        found === nothing || return emit_result(outdir, found)
    end
    emit_result(
        outdir,
        unresolved(
            prefix, "scalar_full_ideal_first_verified",
            "NO_EXACT_VERIFIED_POSITIVE",
            runtime_attestation))
end

length(ARGS) == 3 ||
    error(
        "usage: first_positive_runner.jl " *
        "<input-spec.json> <run-request.json> <out-dir>")
main(ARGS[1], ARGS[2], ARGS[3])
