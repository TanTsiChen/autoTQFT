using Test
using TOML
using SHA

const ACCEPTANCE_TOOLS = normpath(joinpath(@__DIR__, "..", "..", "..", "tools"))
isdefined(@__MODULE__, :ModelAcceptance) || include(joinpath(ACCEPTANCE_TOOLS, "run_model_acceptance.jl"))

function acceptance_fixture(parent; fail_preflight = false, fail_target = false, retry = false,
    mutate_plan = false, lose_lock = false, typed_spectrum = false, mismatched_method = false,
    mutate_prior_plan = false, mutate_output = false, replace_lock = false)
    root = realpath(parent)
    mkpath(joinpath(root, "lattice_numerics", "work"))
    mkpath(joinpath(root, "lattice_numerics", "resources"))
    write(joinpath(root, "lattice_numerics", "work", "stale"), "remove only once")
    stub = raw"""
    using TOML, SHA
    import JSON3
    phase = ARGS[1]
    mode = length(ARGS) > 1 ? ARGS[2] : "pass"
    acceptance = ENV["LATTICE_NUMERICS_ACCEPTANCE_DIR"]
    attempt = ENV["LATTICE_NUMERICS_ATTEMPT_DIR"]
    output_dir = joinpath(attempt, "outputs")
    lock = joinpath("lattice_numerics", "resources", "local", "locks", "lattice_numerics_work.lock")
    @assert isdir(lock)
    token = TOML.parsefile(joinpath(lock, "child-lease.toml"))["token"]
    open("observed.log", "a") do io
        println(io, phase, '\t', token)
    end
    if phase == "preflight"
        @assert !isfile(joinpath(acceptance, "preflight.toml"))
        mode == "fail" && (println(stderr, "anonymous preflight failure"); exit(19))
        exit(0)
    end
    @assert isfile(joinpath(acceptance, "preflight.toml"))
    @assert occursin("preflight_closed", read(joinpath(acceptance, "events.log"), String))
    @assert !isfile(joinpath("lattice_numerics", "work", "stale"))
    plan_path = ENV["LATTICE_NUMERICS_WORKFLOW_PLAN"]
    @assert bytes2hex(sha256(read(plan_path))) == ENV["LATTICE_NUMERICS_WORKFLOW_PLAN_SHA256"]
    plan = TOML.parsefile(plan_path)
    if phase == "smoke"
        # This marker survives every remaining stage: there is only one cleanup.
        write(joinpath(acceptance, "continuous-workspace"), "preserve")
        @assert isfile(joinpath(acceptance, "anonymous", "initial-target-plans", "target-1.toml"))
    elseif phase == "target"
        @assert isfile(joinpath(acceptance, "continuous-workspace"))
        @assert plan["attempt_id"] == basename(attempt)
        @assert length(plan["smoke_evidence_sha256"]) == 64
        mode == "fail" && (println(stderr, "anonymous target failure"); exit(17))
        if mode == "lose-lock"
            rm(joinpath(lock, "child-lease.toml"))
            sleep(5)
        end
        if mode == "replace-lock"
            lease_bytes = read(joinpath(lock, "child-lease.toml"))
            claim_bytes = read(joinpath(lock, "acceptance-claimed"))
            rm(lock; recursive = true)
            mkdir(lock)
            write(joinpath(lock, "child-lease.toml"), lease_bytes)
            write(joinpath(lock, "acceptance-claimed"), claim_bytes)
        end
        mkpath(output_dir)
        open(joinpath(output_dir, "result.toml"), "w") do io
            TOML.print(io, Dict("value" => 1))
        end
        if mode in ("spectrum-pass", "spectrum-mismatch")
            method = Dict("method_family_id" => mode == "spectrum-pass" ? plan["method_family"] : "another_method",
                "display_name" => "anonymous Lanczos method", "implementation_id" => plan["implementation_identity"],
                "environment_id" => plan["environment_id"])
            spectrum = Dict("artifact_type" => "low-energy-spectrum-v1",
                "method" => plan["artifact_method"], "run_id" => plan["attempt_id"],
                "numerical_controls" => [Dict("name" => "execution_method", "value" => method)],
                "implementation" => Dict("implementation_id" => plan["implementation_identity"]),
                "environment" => Dict("environment_id" => plan["environment_id"]))
            write(joinpath(output_dir, "spectrum.json"), JSON3.write(spectrum))
        end
        mode == "mutate" && open(io -> println(io, "changed = true"), plan_path, "a")
    elseif phase == "validation"
        @assert TOML.parsefile(joinpath(output_dir, "result.toml"))["value"] == 1
    elseif phase == "render"
        mkpath(joinpath(output_dir, "summary"))
        write(joinpath(output_dir, "summary", "numerical_validation_summary.json"), string('{', Char(34), "status", Char(34),
            ':', Char(34), "COMPLETED", Char(34), '}', '\n'))
        write(joinpath(output_dir, "summary", "numerical_validation_summary.md"), "Anonymous numerical fixture completed.\n")
        if mode == "prior-plan"
            prior = only(filter(path -> startswith(basename(path), "smoke-"), readdir(dirname(attempt); join = true)))
            open(io -> println(io, "# modified after smoke completed"), joinpath(prior, "inputs", "workflow_plan.toml"), "a")
        elseif mode == "science-output"
            write(joinpath(output_dir, "result.toml"), "value = 2\n")
        end
    end
    """
    write(joinpath(root, "stub.jl"), stub)
    write(joinpath(root, "acceptance-child.jl"), """
    include($(repr(joinpath(ACCEPTANCE_TOOLS, "run_model_acceptance.jl"))))
    try
        exit(ModelAcceptance.main([ARGS[2]]; repository_root = ARGS[1]))
    catch error
        println(stderr, sprint(showerror, error))
        exit(1)
    end
    """)
    driver = """
    include($(repr(joinpath(ACCEPTANCE_TOOLS, "run_in_fresh_workspace.jl"))))
    arguments = vcat(["--"], String.(Base.julia_cmd().exec),
        ["--startup-file=no", joinpath(ARGS[1], "acceptance-child.jl"), ARGS[1], ARGS[2]])
    exit(run_in_fresh_workspace_main(arguments; repository_root = ARGS[1]))
    """
    write(joinpath(root, "driver.jl"), driver)
    command(phase, mode = "pass") = ["julia", "--startup-file=no", "stub.jl", phase, mode]
    plan = Dict{String,Any}("workflow_id" => "anonymous-workflow", "method_family" => "lanczos",
        "implementation_identity" => "anonymous-implementation", "environment_id" => "anonymous-runtime",
        "controls" => Dict("residual_tolerance" => 1e-10))
    target = merge(deepcopy(plan), Dict{String,Any}("smoke_id" => "smallest-legal",
        "required_outputs" => typed_spectrum || mismatched_method ? ["outputs/result.toml", "outputs/spectrum.json"] : ["outputs/result.toml"]))
    mode = replace_lock ? "replace-lock" : lose_lock ? "lose-lock" : mutate_plan ? "mutate" : fail_target || retry ? "fail" :
        mismatched_method ? "spectrum-mismatch" : typed_spectrum ? "spectrum-pass" : "pass"
    attempts = [Dict{String,Any}("command" => command("target", mode), "plan" => target)]
    if retry
        changed = deepcopy(target)
        changed["controls"]["residual_tolerance"] = 1e-11
        push!(attempts, Dict("command" => command("target"), "plan" => changed))
    end
    request = Dict{String,Any}("preflight" => [
        Dict("name" => "first-check", "command" => command("preflight", fail_preflight ? "fail" : "pass")),
        Dict("name" => "last-check", "command" => command("preflight"))],
        "models" => [Dict{String,Any}("id" => "anonymous", "smoke" => [
            Dict("id" => "smallest-legal", "command" => command("smoke"), "plan" => plan)],
            "attempts" => attempts,
            "validation" => [Dict("command" => command("validation"))],
            "render" => [Dict("command" => command("render", mutate_prior_plan ? "prior-plan" : mutate_output ? "science-output" : "pass"))],
            "summary_outputs" => ["outputs/summary/numerical_validation_summary.json", "outputs/summary/numerical_validation_summary.md"])])
    request_path = joinpath(root, "request.toml")
    open(io -> TOML.print(io, request; sorted = true), request_path, "w")
    log_path = joinpath(root, "outer.log")
    process = run(pipeline(ignorestatus(`$(Base.julia_cmd()) --startup-file=no $(joinpath(root, "driver.jl")) $root $request_path`);
        stdout = log_path, stderr = log_path))
    base = joinpath(root, "lattice_numerics", "work", "acceptance")
    directory = joinpath(base, only(readdir(base)))
    report = TOML.parsefile(joinpath(directory, "acceptance_report.toml"))
    return (; root, process, directory, report, request, request_path, log_path)
end

@testset "A restored lease cannot resume a lost acceptance lock" begin
    mktempdir() do temporary
        root = realpath(temporary)
        lock = ModelAcceptance._lock(root)
        mkpath(lock)
        lease = joinpath(lock, "child-lease.toml")
        owner = getpid()
        record = Dict("token" => "anonymous-token", "owner_pid" => owner)
        open(io -> TOML.print(io, record), lease, "w")
        code = """
        include($(repr(joinpath(ACCEPTANCE_TOOLS, "run_model_acceptance.jl"))))
        using TOML
        root, lease = ARGS[1:2]
        owner = parse(Int, ARGS[3])
        record = TOML.parsefile(lease)
        alive = ModelAcceptance._lease_monitor(root, "anonymous-token", owner)
        @assert alive()
        record["token"] = "changed-token"
        open(io -> TOML.print(io, record), lease, "w")
        @assert !alive()
        record["token"] = "anonymous-token"
        open(io -> TOML.print(io, record), lease, "w")
        @assert ModelAcceptance._lease_alive(root, "anonymous-token", owner)
        @assert !alive()
        """
        process = run(ignorestatus(`$(Base.julia_cmd()) --startup-file=no -e $code $root $lease $(string(owner))`))
        @test process.exitcode == 0
    end
    mktempdir() do temporary
        fixture = acceptance_fixture(temporary; replace_lock = true, retry = true)
        @test fixture.process.exitcode == 1
        @test fixture.report["status"] == "ABORTED"
        @test count(event -> event["event"] == "target_started", fixture.report["events"]) == 1
        @test !fixture.report["workspace_lock_held"]
    end
end

@testset "Later commands cannot change earlier plans or scientific outputs" begin
    for option in (:mutate_prior_plan, :mutate_output)
        mktempdir() do temporary
            fixture = acceptance_fixture(temporary; NamedTuple{(option,)}((true,))...)
            @test fixture.process.exitcode == 1
            @test fixture.report["status"] == "ABORTED"
            @test any(event["event"] == "render_finished" for event in fixture.report["events"])
            @test occursin(option == :mutate_prior_plan ? "earlier sealed workflow plan changed" :
                "scientific output changed", fixture.report["reason"])
        end
    end
end

@testset "Spectrum method identity must match the sealed target plan" begin
    for mismatch in (false, true)
        mktempdir() do temporary
            fixture = acceptance_fixture(temporary; typed_spectrum = true, mismatched_method = mismatch)
            @test fixture.process.exitcode == (mismatch ? 1 : 0)
            @test fixture.report["status"] == (mismatch ? "ABORTED" : "COMPLETED")
            if mismatch
                failure = only(fixture.report["failures"])
                @test occursin("differs from the sealed target plan", failure["stderr"])
                @test failure["exit_code"] == 0 && failure["failure_kind"] == "OUTPUT_INVALID"
                @test !any(event["event"] == "validation_started" for event in fixture.report["events"])
            end
        end
    end
end

@testset "Transactional acceptance preflight, plans, and continuous workspace lock" begin
    mktempdir() do temporary
        fixture = acceptance_fixture(temporary)
        @test fixture.process.exitcode == 0
        @test fixture.report["status"] == "COMPLETED"
        @test fixture.report["workspace_lock_held"]
        @test isempty(fixture.report["failures"])
        events = fixture.report["events"]
        names = getindex.(events, "event")
        @test findfirst(==("preflight_closed"), names) < findfirst(==("smoke_started"), names)
        @test findfirst(==("preflight_closed"), names) < findfirst(==("models_enumerated"), names)
        @test all(event["workspace_lock_held"] for event in events)
        observations = split.(readlines(joinpath(temporary, "observed.log")), '\t')
        @test length(unique(last.(observations))) == 1
        @test first.(observations) == ["preflight", "preflight", "smoke", "target", "validation", "render"]
        @test count("The work folder is ready.", read(fixture.log_path, String)) == 1
        @test !ispath(joinpath(temporary, "lattice_numerics", "resources", "local", "locks", "lattice_numerics_work.lock"))
        @test endswith(read(joinpath(fixture.directory, "events.log"), String), "final_report_closed\t\t\ttrue\n")
        for event in filter(e -> e["event"] == "target_started", events)
            attempt = event["attempt"]
            sealed = only(filter(e -> e["event"] == "plan_sealed" && e["attempt"] == attempt, events))
            @test sealed["sequence"] < event["sequence"]
            plan_path = joinpath(temporary, event["workflow_plan_path"])
            attempt_path = joinpath(temporary, event["attempt_directory"])
            @test TOML.parsefile(plan_path * ".seal.toml")["plan_sha256"] == bytes2hex(sha256(read(plan_path)))
            @test occursin(r"^lattice_numerics/work/anonymous/ed/target-[a-f0-9-]+$", event["attempt_directory"])
            @test isfile(joinpath(attempt_path, "summary-readback.toml"))
        end
    end
end

@testset "Preflight failure closes all checks without numerical work" begin
    mktempdir() do temporary
        fixture = acceptance_fixture(temporary; fail_preflight = true)
        @test fixture.process.exitcode == 1
        @test !fixture.report["scientific_calculation_started"]
        @test fixture.report["status"] == "ABORTED"
        @test length(TOML.parsefile(joinpath(fixture.directory, "preflight.toml"))["checks"]) == 2
        @test !any(event["event"] in ("smoke_started", "target_started", "models_enumerated") for event in fixture.report["events"])
        failure = only(fixture.report["failures"])
        @test failure["exit_code"] == 19
        @test occursin("anonymous preflight failure", failure["stderr"])
        @test failure["workspace_lock_held"]
    end
end

@testset "Internal retries preserve first failure and require new sealed attempts" begin
    mktempdir() do temporary
        fixture = acceptance_fixture(temporary; retry = true)
        @test fixture.process.exitcode == 0
        failure = only(fixture.report["failures"])
        @test failure["exit_code"] == 17
        @test failure["command"][end] == "fail"
        @test occursin("anonymous target failure", failure["stderr"])
        @test failure["scientific_calculation_started"] && failure["workspace_lock_held"]
        targets = filter(e -> e["event"] == "target_started", fixture.report["events"])
        @test length(targets) == 2
        @test length(unique(getindex.(targets, "attempt"))) == 2
        hashes = String[]
        for target in targets
            attempt = target["attempt"]
            path = joinpath(temporary, target["workflow_plan_path"])
            push!(hashes, bytes2hex(sha256(read(path))))
            @test only(filter(e -> e["event"] == "plan_sealed" && e["attempt"] == attempt,
                fixture.report["events"]))["sequence"] < target["sequence"]
        end
        @test length(unique(hashes)) == 2
    end
end

@testset "Failed child cannot resume an acceptance after lock release" begin
    mktempdir() do temporary
        fixture = acceptance_fixture(temporary; fail_target = true)
        @test fixture.process.exitcode == 1
        @test fixture.report["status"] == "ABORTED"
        report_path = joinpath(fixture.directory, "acceptance_report.toml")
        digest = bytes2hex(sha256(read(report_path)))
        fixture.request["acceptance_id"] = fixture.report["acceptance_id"]
        open(io -> TOML.print(io, fixture.request; sorted = true), fixture.request_path, "w")
        resumed = run(pipeline(ignorestatus(`$(Base.julia_cmd()) --startup-file=no $(joinpath(temporary, "acceptance-child.jl")) $temporary $(fixture.request_path)`);
            stdout = devnull, stderr = devnull))
        @test resumed.exitcode == 1
        @test bytes2hex(sha256(read(report_path))) == digest
        @test length(readdir(dirname(fixture.directory))) == 1
    end
end

@testset "Plan mutation and loss of the parent lease fail closed" begin
    for option in (:mutate_plan, :lose_lock)
        mktempdir() do temporary
            fixture = acceptance_fixture(temporary; NamedTuple{(option,)}((true,))...)
            @test fixture.process.exitcode == 1
            @test fixture.report["status"] == "ABORTED"
            @test !any(event["event"] == "render_started" for event in fixture.report["events"])
            @test !only(fixture.report["failures"])[option == :mutate_plan ? "plan_unchanged" : "workspace_lock_held"]
        end
    end
end
