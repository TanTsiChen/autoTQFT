#!/usr/bin/env julia
# Fresh-process replay of one first-positive-result@v1 artifact.  Structural,
# campaign, candidate, and obligation-plan binding is independently recomputed
# by prototype/first_positive.py before this process is launched.  This process
# rechecks the frozen result identity, exact spec bytes, selected Verify.jl
# method, and positive outcome without using solver state or caches.

include(joinpath(@__DIR__, "src", "Solve.jl"))
include(joinpath(@__DIR__, "exact_runtime_probe.jl"))
using .Solve
using .ExactRuntimeProbe
import JSON
import SHA

sha256hex(raw::Vector{UInt8}) = bytes2hex(SHA.sha256(raw))

function domain_id(domain, body)
    raw = Vector{UInt8}(codeunits(
        "autoTQFT\0$(domain)\0" * Solve._cjson(body)))
    sha256hex(raw)
end

function verify_bound(method, path)
    method == "Verify.verify_fusion_category" &&
        return Solve.Verify.verify_fusion_category(path)
    method == "Verify.verify_braided" &&
        return Solve.Verify.verify_braided(path)
    method == "Verify.verify_fusion_category_v2" &&
        return Solve.Verify.verify_fusion_category_v2(path)
    method == "Verify.verify_braided_v2" &&
        return Solve.Verify.verify_braided_v2(path)
    error("unsupported bound first-positive verifier")
end

function validate_runtime_request(path)
    runtime = JSON.parsefile(path)
    Set(keys(runtime)) == Set([
        "schema", "attestation_id", "observation_context", "body"]) ||
        error("fresh replay runtime fields changed")
    runtime["schema"] == "exact-runtime-attestation@v1" ||
        error("unsupported fresh replay runtime attestation")
    runtime["observation_context"] ==
        "first_positive_fresh_replay_process" ||
        error("fresh replay runtime context changed")
    payload = Dict{String,Any}(
        "observation_context" => runtime["observation_context"],
        "body" => runtime["body"])
    expected_id =
        "exact-runtime-attestation-sha256:" *
        domain_id("exact-runtime-attestation@v1", payload)
    runtime["attestation_id"] == expected_id ||
        error("fresh replay runtime identity is stale")

    observed = ExactRuntimeProbe.observe_julia_runtime()
    for key in (
            "julia_runtime", "oscar_environment", "singular_runtime",
            "platform", "thread_environment")
        runtime["body"][key] == observed[key] ||
            error("fresh replay runtime observation changed at $key")
    end
    runtime
end

function main(resultpath, runtimepath)
    runtime_attestation = validate_runtime_request(runtimepath)
    result_raw = read(resultpath)
    # `String(::Vector{UInt8})` may take ownership and empty the vector; keep
    # the frozen bytes intact because their length and digest are evidence.
    result = JSON.parse(String(copy(result_raw)))
    result["schema"] == "first-positive-result@v1" ||
        error("unsupported first-positive result")
    body = result["body"]
    expected_result_id =
        "first-positive-result-sha256:" *
        domain_id("first-positive-result@v1", body)
    result["result_id"] == expected_result_id ||
        error("first-positive result identity is stale")
    execution = body["execution"]
    execution["outcome"] == "VERIFIED_POSITIVE" ||
        error("only a verified-positive result can be replayed")
    binding = execution["output_spec"]
    binding["file"] == "verified_positive_spec.json" ||
        error("unexpected first-positive spec path")
    specpath = joinpath(dirname(abspath(resultpath)), binding["file"])
    isfile(specpath) || error("bound first-positive spec is absent")
    spec_raw = read(specpath)
    binding["file_sha256"] == sha256hex(spec_raw) ||
        error("bound first-positive spec digest is stale")
    Int(binding["byte_length"]) == length(spec_raw) ||
        error("bound first-positive spec length is stale")

    method = String(execution["verifier"]["implementation"])
    verdict = verify_bound(method, specpath)
    verdict[1] == :PROVED ||
        error("fresh exact verifier did not reproduce the positive")
    body_out = Dict{String,Any}(
        "authority" =>
            "fresh_process_exact_replay_no_admission_no_writer",
        "result" => Dict{String,Any}(
            "result_id" => result["result_id"],
            "file_sha256" => sha256hex(result_raw),
            "byte_length" => length(result_raw)),
        "output_spec" => Dict{String,Any}(
            "file_sha256" => binding["file_sha256"],
            "byte_length" => binding["byte_length"]),
        "campaign_id" => body["campaign"]["campaign_id"],
        "candidate_record_id" =>
            body["candidate"]["candidate_record_id"],
        "presentation_profile" =>
            body["request"]["presentation_profile"],
        "blocking_profile" => body["request"]["blocking_profile"],
        "ruleset" => body["ruleset"]["id"],
        "runtime_attestation" => runtime_attestation,
        "verifier" => Dict{String,Any}(
            "implementation" => method,
            "outcome" => "PROVED"),
        "process_freshness" =>
            "new_julia_process_from_frozen_result_and_spec_bytes",
        "replayed" => true)
    replay = Dict{String,Any}(
        "schema" => "first-positive-replay@v1",
        "replay_id" =>
            "first-positive-replay-sha256:" *
            domain_id("first-positive-replay@v1", body_out),
        "body" => body_out)
    print(Solve._cjson(replay))
end

length(ARGS) == 2 ||
    error(
        "usage: first_positive_replay.jl " *
        "<first-positive-result.json> <runtime-attestation.json>")
main(ARGS[1], ARGS[2])
