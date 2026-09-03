module RuntimeEnvironment

using TOML

export RuntimeEnvironmentSpec, runtime_environment_path, prepare_runtime_environment

_neutral_id(value) = occursin(r"^[a-z][a-z0-9_-]*$", String(value))

"""Run-request software capabilities, package constraints, and two separate smoke checks.

Package names never follow from a model identifier. Empty version strings permit native
resolution; the resulting Manifest.toml or requirements.lock fixes actual versions.
Import and functional test code are trusted execution inputs supplied by the workflow
or generated and reviewed for the current run. Never copy executable tests directly
from an external model description, reference result, or unchecked input. These
strings execute with the caller's permissions; environment isolation is not a code sandbox.
"""
struct RuntimeEnvironmentSpec
    profile_id::String
    environment_id::String
    language::Symbol
    required_capabilities::Vector{String}
    packages::Dict{String,String}
    import_test::String
    functional_test::String
    function RuntimeEnvironmentSpec(; profile_id, environment_id, language,
        required_capabilities, packages = Dict{String,String}(), import_test, functional_test)
        all(_neutral_id, (profile_id, environment_id)) || throw(ArgumentError("neutral environment identifiers are required"))
        Symbol(language) in (:julia, :python) || throw(ArgumentError("runtime language must be julia or python"))
        isempty(required_capabilities) && throw(ArgumentError("required numerical capabilities must be described"))
        all(value -> !isempty(strip(value)), (import_test, functional_test)) ||
            throw(ArgumentError("both import and independent functional smoke code are required"))
        for (name, version) in packages
            occursin(r"^[A-Za-z][A-Za-z0-9_.-]*$", name) || throw(ArgumentError("invalid package name"))
            isempty(version) || occursin(r"^[0-9][A-Za-z0-9_.+!-]*$", version) ||
                throw(ArgumentError("package versions must be exact versions or empty for native resolution"))
        end
        new(String(profile_id), String(environment_id), Symbol(language),
            sort!(unique(String.(required_capabilities))), Dict{String,String}(packages),
            String(import_test), String(functional_test))
    end
end

"""The only permitted location for runtime installation and installation records."""
function runtime_environment_path(repository_root, specification::RuntimeEnvironmentSpec)
    root = realpath(repository_root)
    parts = ["lattice_numerics", "resources", "local", specification.profile_id,
             "runtime_envs", specification.environment_id]
    path = root
    for part in parts
        path = joinpath(path, part)
        islink(path) && throw(ArgumentError("runtime environment path must not contain symbolic links"))
        ispath(path) && !isdir(path) && throw(ArgumentError("runtime environment components must be directories"))
    end
    return path
end

function _request_record(specification)
    return Dict("language" => string(specification.language), "packages" => specification.packages,
        "required_capabilities" => specification.required_capabilities)
end

function _toml_write(path, data)
    islink(path) && throw(ArgumentError("runtime records must not be symbolic links"))
    temporary, io = mktemp(dirname(path))
    try
        TOML.print(io, data; sorted = true)
        close(io)
        TOML.parsefile(temporary) == data || error("runtime record readback mismatch")
        mv(temporary, path; force = true)
    finally
        isopen(io) && close(io)
        isfile(temporary) && rm(temporary)
    end
end

function _native_runner(command, environment, directory)
    stdout = IOBuffer()
    stderr = IOBuffer()
    process = run(pipeline(ignorestatus(Cmd(addenv(command, environment); dir = directory));
        stdout, stderr))
    return (exit_code = process.exitcode, stdout = String(take!(stdout)), stderr = String(take!(stderr)))
end

function _command_environment(directory, language)
    environment = Dict("TMPDIR" => joinpath(directory, "tmp"))
    if language == :julia
        environment["JULIA_DEPOT_PATH"] = joinpath(directory, "depot")
        environment["JULIA_LOAD_PATH"] = "@:@stdlib"
        environment["JULIA_PKG_PRECOMPILE_AUTO"] = "0"
    else
        environment["PIP_CACHE_DIR"] = joinpath(directory, "cache")
        environment["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
        environment["PIP_CONFIG_FILE"] = Sys.iswindows() ? "NUL" : "/dev/null"
        environment["PIP_REQUIRE_VIRTUALENV"] = "true"
        environment["PYTHONNOUSERSITE"] = "1"
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        environment["PYTHONPYCACHEPREFIX"] = joinpath(directory, "cache", "pycache")
    end
    return environment
end

function _safe_version_summary(raw, language)
    summary = Dict{String,String}()
    if language == :julia
        parsed = TOML.parse(raw)
        entries = get(parsed, "packages", Dict())
        for (name, version) in entries
            version isa AbstractString || throw(ArgumentError("invalid package version summary"))
            summary[String(name)] = String(version)
        end
    else
        for line in split(strip(raw), '\n')
            isempty(line) && continue
            tokens = split(line, "=="; limit = 2)
            length(tokens) == 2 || throw(ArgumentError("only version-pinned installed packages may enter a run summary"))
            summary[tokens[1]] = tokens[2]
        end
    end
    for (name, version) in summary
        occursin(r"^[A-Za-z][A-Za-z0-9_.-]*$", name) && occursin(r"^[0-9][A-Za-z0-9_.+!-]*$", version) ||
            throw(ArgumentError("package summaries must contain only names and neutral versions"))
    end
    return summary
end

"""Prepare isolated numerical software only with the run's explicit installation authority.

The return value is safe to place in a run record: it contains an opaque environment
ID, package versions, requested capabilities, and test outcomes. Native command text,
exit codes, outputs, manifests, and paths stay in ignored local resources. `runner`
is injectable for offline installation-policy tests; normal use executes native tools.
"""
function prepare_runtime_environment(specification::RuntimeEnvironmentSpec;
    repository_root,
    allow_local_package_install::Bool = false,
    runner = _native_runner,
    julia_command = Base.julia_cmd(),
    python_command = `python3`,
)
    directory = runtime_environment_path(repository_root, specification)
    request_path = joinpath(directory, "environment_request.toml")
    record = _request_record(specification)
    for name in ("environment_request.toml", "Project.toml", "Manifest.toml", "requirements.lock", "preparation.toml")
        islink(joinpath(directory, name)) && throw(ArgumentError("runtime records must not be symbolic links"))
    end
    ready = isfile(request_path) && TOML.parsefile(request_path) == record &&
        (specification.language == :julia ? isfile(joinpath(directory, "Project.toml")) &&
            (isempty(specification.packages) || isfile(joinpath(directory, "Manifest.toml"))) :
            isfile(joinpath(directory, "requirements.lock")) &&
            isfile(joinpath(directory, "venv", Sys.iswindows() ? "Scripts" : "bin",
                Sys.iswindows() ? "python.exe" : "python")))
    summary = Dict{String,Any}(
        "environment_id" => specification.environment_id,
        "package_versions" => Dict{String,String}(),
        "required_capabilities" => specification.required_capabilities,
        "status" => "DEPENDENCY_MISSING", "import_test" => "NOT_RUN", "functional_test" => "NOT_RUN",
    )
    if !ready && !allow_local_package_install
        summary["reason"] = "Installation authorization is required for the requested numerical capabilities."
        return summary
    end
    mkpath(directory)
    # Check existing descendants before native managers can follow cache or depot links.
    for (root, directories, files) in walkdir(directory; follow_symlinks = false)
        for name in [directories; files]
            entry = joinpath(root, name)
            if islink(entry)
                resolved = realpath(entry)
                startswith(resolved, directory * string(Base.Filesystem.path_separator)) ||
                    throw(ArgumentError("runtime environment symbolic links must stay within that environment"))
            end
        end
    end
    environment = _command_environment(directory, specification.language)
    mkpath(environment["TMPDIR"])
    commands = Any[]
    log_path = joinpath(directory, "preparation.toml")
    # Keep prior attempts as local technical evidence when an environment is reused.
    previous = isfile(log_path) ? get(TOML.parsefile(log_path), "attempts", Any[]) : Any[]
    function execute(stage, command)
        outcome = try
            runner(command, environment, directory)
        catch error
            (exit_code = 127, stdout = "", stderr = sprint(showerror, error))
        end
        push!(commands, Dict("stage" => stage, "command" => collect(command),
            "exit_code" => outcome.exit_code, "stdout" => outcome.stdout, "stderr" => outcome.stderr))
        _toml_write(log_path, Dict("attempts" => [previous; [Dict("commands" => commands)]]))
        return outcome
    end
    julia = `$julia_command --startup-file=no --history-file=no --project=$directory`
    python = `$(joinpath(directory, "venv", Sys.iswindows() ? "Scripts" : "bin", Sys.iswindows() ? "python.exe" : "python"))`
    function install(; repair = false)
        if specification.language == :julia
            specs = [isempty(version) ? "Pkg.PackageSpec(name=$(repr(name)))" :
                "Pkg.PackageSpec(name=$(repr(name)), version=$(repr(version)))" for (name, version) in sort!(collect(specification.packages))]
            reuse_lock = isfile(request_path) && TOML.parsefile(request_path) == record &&
                isfile(joinpath(directory, "Manifest.toml"))
            code = "using Pkg; Pkg.activate($(repr(directory))); " *
                (reuse_lock ? "Pkg.instantiate()" :
                    (isempty(specs) ? "" : "Pkg.add([$(join(specs, ","))]); ") * "Pkg.resolve(); Pkg.instantiate()")
            outcome = execute("install", `$julia -e $code`)
        else
            outcome = execute("create_environment", `$python_command -I -B -m venv --copies $(joinpath(directory, "venv"))`)
            if outcome.exit_code == 0
                packages = [isempty(version) ? name : "$(name)==$(version)" for (name, version) in sort!(collect(specification.packages))]
                if !isempty(packages)
                    repair_arguments = repair ? ["--force-reinstall"] : String[]
                    lock_path = joinpath(directory, "requirements.lock")
                    reuse_lock = isfile(request_path) && TOML.parsefile(request_path) == record && isfile(lock_path)
                    package_arguments = reuse_lock ? ["--requirement", lock_path] : packages
                    outcome = execute("install", `$python -I -B -m pip --isolated install --disable-pip-version-check --cache-dir=$(joinpath(directory, "cache")) $repair_arguments $package_arguments`)
                end
            end
        end
        return outcome
    end
    if !ready
        outcome = install()
        if outcome.exit_code != 0
            summary["status"] = "FAILED"
            summary["reason"] = "The native package manager could not prepare the requested capabilities."
            return summary
        end
    end
    import_command = specification.language == :julia ? `$julia -e $(specification.import_test)` :
        `$python -I -B -c $(specification.import_test)`
    import_result = execute("import_test", import_command)
    # A stale lock does not prove that package files remain usable. One authorized
    # native repair retains locked versions, then repeats the import and numerical gates.
    if import_result.exit_code != 0 && ready && allow_local_package_install
        repair_result = install(; repair = true)
        if repair_result.exit_code == 0
            import_result = execute("import_test", import_command)
        end
    end
    summary["import_test"] = import_result.exit_code == 0 ? "PASS" : "FAIL"
    if import_result.exit_code != 0
        summary["status"] = "DEPENDENCY_MISSING"
        summary["reason"] = "The selected environment could not import the required numerical software."
        return summary
    end
    functional_command = specification.language == :julia ? `$julia -e $(specification.functional_test)` :
        `$python -I -B -c $(specification.functional_test)`
    functional_result = execute("functional_smoke", functional_command)
    summary["functional_test"] = functional_result.exit_code == 0 ? "PASS" : "FAIL"
    if functional_result.exit_code != 0
        summary["status"] = "OUTPUT_INVALID"
        summary["reason"] = "The minimal numerical capability check failed."
        return summary
    end
    if specification.language == :julia
        code = "using Pkg, TOML; versions = Dict(info.name => string(info.version) for info in values(Pkg.dependencies()) if info.version !== nothing); TOML.print(stdout, Dict(\"packages\" => versions); sorted=true)"
        versions_result = execute("package_versions", `$julia -e $code`)
    else
        versions_result = execute("package_versions", `$python -I -B -m pip --isolated freeze --all`)
    end
    if versions_result.exit_code != 0
        summary["status"] = "FAILED"
        summary["reason"] = "Installed software versions could not be recorded."
        return summary
    end
    summary["package_versions"] = _safe_version_summary(versions_result.stdout, specification.language)
    normalize_name(name) = specification.language == :python ? lowercase(replace(name, r"[-_.]+" => "-")) : name
    installed = Dict(normalize_name(name) => version for (name, version) in summary["package_versions"])
    for (name, version) in specification.packages
        observed = get(installed, normalize_name(name), nothing)
        if observed === nothing || (!isempty(version) && observed != version)
            summary["status"] = "OUTPUT_INVALID"
            summary["reason"] = "Installed package versions do not match the declared environment request."
            return summary
        end
    end
    if specification.language == :python
        lock_path = joinpath(directory, "requirements.lock")
        islink(lock_path) && throw(ArgumentError("runtime lock must not be a symbolic link"))
        write(lock_path, join(["$name==$version" for (name, version) in sort!(collect(summary["package_versions"]))], '\n') * "\n")
    end
    _toml_write(request_path, record)
    _toml_write(joinpath(directory, "package_versions.toml"), Dict("packages" => summary["package_versions"]))
    summary["status"] = "AVAILABLE"
    return summary
end

end # module
