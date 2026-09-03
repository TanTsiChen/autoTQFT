using Test
using TOML

module RuntimeEnvironmentTestHarness
include(joinpath(@__DIR__, "..", "..", "src", "runtime", "RuntimeEnvironment.jl"))
include(joinpath(@__DIR__, "..", "..", "src", "diagnostics", "RegistryLoader.jl"))
include(joinpath(@__DIR__, "..", "..", "src", "runtime", "WorkspaceLifecycle.jl"))
end

const RUNTIME_ENVIRONMENT_TEST = RuntimeEnvironmentTestHarness.RuntimeEnvironment

function runtime_test_spec(; language = :julia, packages = Dict("NumericalPackage" => "1.2.3"))
    RUNTIME_ENVIRONMENT_TEST.RuntimeEnvironmentSpec(; profile_id = "test-profile", environment_id = "test-environment",
        language, required_capabilities = ["Hermitian eigenvalues and residual validation"], packages,
        import_test = "using LinearAlgebra",
        functional_test = "using LinearAlgebra; H = [2.0 1.0; 1.0 2.0]; E = eigen(H); @assert norm(H * E.vectors - E.vectors * Diagonal(E.values)) < 1e-12; @assert E.values ≈ [1.0, 3.0]")
end

@testset "Runtime installation authority and filesystem confinement" begin
    mktempdir() do parent
        root = realpath(parent)
        mkpath(joinpath(root, "lattice_numerics", "resources"))
        spec = runtime_test_spec()
        path = RUNTIME_ENVIRONMENT_TEST.runtime_environment_path(root, spec)
        commands = Any[]
        function fake_runner(command, environment, directory)
            push!(commands, (command = collect(command), environment = copy(environment), directory))
            @test directory == path
            @test environment["JULIA_DEPOT_PATH"] == joinpath(path, "depot")
            @test environment["JULIA_LOAD_PATH"] == "@:@stdlib"
            @test environment["TMPDIR"] == joinpath(path, "tmp")
            code = last(collect(command))
            if occursin("Pkg.add", code)
                write(joinpath(path, "Project.toml"), "[deps]\n")
                write(joinpath(path, "Manifest.toml"), "manifest_format = \"2.0\"\n")
            end
            output = occursin("Pkg.dependencies", code) ? "[packages]\nNumericalPackage = \"1.2.3\"\n" : ""
            (exit_code = 0, stdout = output, stderr = "")
        end
        denied = RUNTIME_ENVIRONMENT_TEST.prepare_runtime_environment(spec;
            repository_root = root, runner = fake_runner)
        @test denied["status"] == "DEPENDENCY_MISSING"
        @test isempty(commands)
        @test !ispath(path)
        @test occursin("numerical capabilities", denied["reason"])
        @test !occursin("NumericalPackage", denied["reason"])
        global_before = copy(DEPOT_PATH)
        env_before = copy(ENV)
        prepared = RUNTIME_ENVIRONMENT_TEST.prepare_runtime_environment(spec;
            repository_root = root, allow_local_package_install = true, runner = fake_runner)
        @test prepared["status"] == "AVAILABLE"
        @test prepared["import_test"] == "PASS"
        @test prepared["functional_test"] == "PASS"
        @test prepared["package_versions"] == Dict("NumericalPackage" => "1.2.3")
        @test DEPOT_PATH == global_before
        @test ENV == env_before
        @test length(commands) == 4
        @test last(commands[2].command) == spec.import_test
        @test last(commands[3].command) == spec.functional_test
        @test !occursin(root, sprint(TOML.print, prepared))
        @test all(isfile(joinpath(path, file)) for file in
            ["Project.toml", "Manifest.toml", "environment_request.toml", "package_versions.toml", "preparation.toml"])
        log = TOML.parsefile(joinpath(path, "preparation.toml"))
        @test [entry["stage"] for entry in only(log["attempts"])["commands"]] ==
            ["install", "import_test", "functional_smoke", "package_versions"]
        @test all(entry["exit_code"] == 0 for entry in only(log["attempts"])["commands"])
        empty!(commands)
        reused = RUNTIME_ENVIRONMENT_TEST.prepare_runtime_environment(spec;
            repository_root = root, runner = fake_runner)
        @test reused["status"] == "AVAILABLE"
        @test length(commands) == 3
        @test !any(item -> occursin("Pkg.add", last(item.command)), commands)
        mkpath(joinpath(root, "lattice_numerics", "work"))
        write(joinpath(root, "lattice_numerics", "work", "old"), "disposable")
        RuntimeEnvironmentTestHarness.WorkspaceLifecycle.with_fresh_workspace(;
            repository_root = root, log_io = devnull) do workspace
            @test isempty(readdir(workspace))
            @test isfile(joinpath(path, "environment_request.toml"))
        end
        @test isfile(joinpath(path, "Manifest.toml"))
    end
    repository_root = normpath(joinpath(@__DIR__, "..", "..", "..", ".."))
    @test success(`git -C $repository_root check-ignore --quiet lattice_numerics/resources/local/default/runtime_envs/test-environment`)
    @test_throws ArgumentError RUNTIME_ENVIRONMENT_TEST.RuntimeEnvironmentSpec(
        profile_id = "../outside", environment_id = "neutral", language = :julia,
        required_capabilities = ["eigenvalues"], import_test = "using LinearAlgebra", functional_test = "@assert true")
    mktempdir() do parent
        root = realpath(parent)
        mkpath(joinpath(root, "lattice_numerics", "resources"))
        symlink(parent, joinpath(root, "lattice_numerics", "resources", "local"))
        @test_throws ArgumentError RUNTIME_ENVIRONMENT_TEST.runtime_environment_path(root, runtime_test_spec())
    end
end

@testset "Import failure and functional failure do not mark software available" begin
    for failure in (:import, :functional)
        mktempdir() do parent
            root = realpath(parent)
            spec = runtime_test_spec()
            seen = String[]
            function runner(command, environment, directory)
                code = last(collect(command))
                push!(seen, code)
                is_failure = failure == :import ? code == spec.import_test : code == spec.functional_test
                (exit_code = is_failure ? 1 : 0, stdout = "", stderr = is_failure ? "failed check" : "")
            end
            result = RUNTIME_ENVIRONMENT_TEST.prepare_runtime_environment(spec;
                repository_root = root, allow_local_package_install = true, runner)
            @test result["status"] == (failure == :import ? "DEPENDENCY_MISSING" : "OUTPUT_INVALID")
            @test spec.import_test in seen
            @test (spec.functional_test in seen) == (failure == :functional)
            @test !isfile(joinpath(RUNTIME_ENVIRONMENT_TEST.runtime_environment_path(root, spec), "environment_request.toml"))
        end
    end
end

@testset "Existing Julia environment runs real import and numerical smoke without installation" begin
    mktempdir() do parent
        root = realpath(parent)
        spec = runtime_test_spec(; packages = Dict{String,String}())
        path = RUNTIME_ENVIRONMENT_TEST.runtime_environment_path(root, spec)
        mkpath(path)
        write(joinpath(path, "Project.toml"), "[deps]\n")
        open(joinpath(path, "environment_request.toml"), "w") do io
            TOML.print(io, Dict("language" => "julia", "packages" => Dict{String,String}(),
                "required_capabilities" => spec.required_capabilities))
        end
        before = copy(DEPOT_PATH)
        result = RUNTIME_ENVIRONMENT_TEST.prepare_runtime_environment(spec; repository_root = root)
        @test result["status"] == "AVAILABLE"
        @test result["import_test"] == "PASS"
        @test result["functional_test"] == "PASS"
        @test DEPOT_PATH == before
        log = TOML.parsefile(joinpath(path, "preparation.toml"))
        @test [entry["stage"] for entry in only(log["attempts"])["commands"]] ==
            ["import_test", "functional_smoke", "package_versions"]
    end
end

@testset "Python native commands target a local virtual environment and pin resolved versions" begin
    mktempdir() do parent
        root = realpath(parent)
        spec = runtime_test_spec(; language = :python)
        path = RUNTIME_ENVIRONMENT_TEST.runtime_environment_path(root, spec)
        calls = Any[]
        function runner(command, environment, directory)
            tokens = collect(command)
            push!(calls, tokens)
            @test environment["PIP_CACHE_DIR"] == joinpath(path, "cache")
            @test environment["PYTHONNOUSERSITE"] == "1"
            @test directory == path
            output = "freeze" in tokens ? "NumericalPackage==1.2.3\n" : ""
            (exit_code = 0, stdout = output, stderr = "")
        end
        result = RUNTIME_ENVIRONMENT_TEST.prepare_runtime_environment(spec;
            repository_root = root, allow_local_package_install = true, runner)
        @test result["status"] == "AVAILABLE"
        @test "--copies" in first(calls)
        @test "NumericalPackage==1.2.3" in calls[2]
        @test all(startswith(first(call), joinpath(path, "venv")) for call in calls[2:end])
        @test all("-I" in call for call in calls)
        @test all("-B" in call for call in calls)
        @test read(joinpath(path, "requirements.lock"), String) == "NumericalPackage==1.2.3\n"
    end
end

@testset "Isolated Python import disables writes beside the global interpreter" begin
    python = Sys.which("python3")
    if python === nothing
        @test_skip "Python is unavailable"
    else
        @test success(`$python -I -B -c "import sys, fractions; assert sys.dont_write_bytecode; assert sys.flags.isolated"`)
    end
end

@testset "Stale runtime files allow one authorized native repair" begin
    mktempdir() do parent
        root = realpath(parent)
        spec = runtime_test_spec()
        path = RUNTIME_ENVIRONMENT_TEST.runtime_environment_path(root, spec)
        mkpath(path)
        write(joinpath(path, "Project.toml"), "[deps]\n")
        write(joinpath(path, "Manifest.toml"), "manifest_format = \"2.0\"\n")
        open(joinpath(path, "environment_request.toml"), "w") do io
            TOML.print(io, Dict("language" => "julia", "packages" => spec.packages,
                "required_capabilities" => spec.required_capabilities))
        end
        stages = String[]
        import_count = Ref(0)
        function runner(command, environment, directory)
            code = last(collect(command))
            push!(stages, code)
            if code == spec.import_test
                import_count[] += 1
                return (exit_code = import_count[] == 1 ? 1 : 0, stdout = "", stderr = "")
            end
            output = occursin("Pkg.dependencies", code) ? "[packages]\nNumericalPackage = \"1.2.3\"\n" : ""
            (exit_code = 0, stdout = output, stderr = "")
        end
        denied = RUNTIME_ENVIRONMENT_TEST.prepare_runtime_environment(spec; repository_root = root, runner)
        @test denied["status"] == "DEPENDENCY_MISSING"
        @test stages == [spec.import_test]
        empty!(stages)
        import_count[] = 0
        repaired = RUNTIME_ENVIRONMENT_TEST.prepare_runtime_environment(spec;
            repository_root = root, allow_local_package_install = true, runner)
        @test repaired["status"] == "AVAILABLE"
        @test import_count[] == 2
        @test count(code -> occursin("Pkg.instantiate", code), stages) == 1
        @test !any(code -> occursin("Pkg.add", code), stages)
        @test spec.functional_test in stages
    end
end
