module RuntimeEnvironment

using TOML
using SHA

export RuntimeEnvironmentSpec, runtime_environment_path, prepare_runtime_environment,
    RUNTIME_DECLARATION_PATH

const RUNTIME_DECLARATION_PATH = "lattice_numerics/environments/runtime/Project.toml"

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

function _canonical_julia_layout(directory)
    if isdir(directory)
        any(readdir(directory)) do name
            name in ("JuliaProject.toml", "JuliaManifest.toml", "AppManifest.toml") ||
                occursin(r"^(?:Julia)?Manifest-v.*\.toml$", name)
        end && throw(ArgumentError("runtime environments require canonical Project.toml and Manifest.toml files"))
    end
    project_path = joinpath(directory, "Project.toml")
    if isfile(project_path)
        project = TOML.parsefile(project_path)
        any(haskey(project, key) for key in ("manifest", "workspace")) &&
            throw(ArgumentError("runtime projects must not override their local version-lock location"))
    end
    return nothing
end

function _julia_layout_check_code(directory)
    return "environment = Pkg.Types.EnvCache(); " *
        "@assert normpath(environment.project_file) == $(repr(joinpath(directory, "Project.toml"))); " *
        "@assert normpath(environment.manifest_file) == $(repr(joinpath(directory, "Manifest.toml"))); "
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

The return value is safe to place in a run record: it binds the opaque local environment
ID to the stable tracked runtime contract, observed interpreter/package versions, exact
local lock hash, requested capabilities, and test outcomes. Return this complete record
from a planner preparation callback. Native commands, outputs, installed files, and lock
contents stay in ignored local resources; no tracked environment declaration is written.
`runner` is injectable for offline installation-policy tests; normal use executes native
tools. An observed empty Julia dependency resolution may acquire an empty Manifest without
installation only when both the actual child dependency report and Project deps are empty.
Julia's native environment reader must select the canonical local Project and Manifest
before installation/repair and version capture; the returned hash is checked against its
actual active lock. Alternate manifests and Project-level lock/workspace overrides are
rejected before any command executes.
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
    specification.language == :julia && _canonical_julia_layout(directory)
    ready = isfile(request_path) && TOML.parsefile(request_path) == record &&
        (specification.language == :julia ? isfile(joinpath(directory, "Project.toml")) &&
            (isempty(specification.packages) || isfile(joinpath(directory, "Manifest.toml"))) :
            isfile(joinpath(directory, "requirements.lock")) &&
            isfile(joinpath(directory, "venv", Sys.iswindows() ? "Scripts" : "bin",
                Sys.iswindows() ? "python.exe" : "python")))
    summary = Dict{String,Any}(
        "environment_id" => specification.environment_id,
        "declaration_path" => RUNTIME_DECLARATION_PATH,
        "language" => string(specification.language),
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
            _canonical_julia_layout(directory)
            specs = [isempty(version) ? "Pkg.PackageSpec(name=$(repr(name)))" :
                "Pkg.PackageSpec(name=$(repr(name)), version=$(repr(version)))" for (name, version) in sort!(collect(specification.packages))]
            reuse_lock = isfile(request_path) && TOML.parsefile(request_path) == record &&
                isfile(joinpath(directory, "Manifest.toml"))
            code = "using Pkg; Pkg.activate($(repr(directory))); " *
                _julia_layout_check_code(directory) *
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
    version_command = specification.language == :julia ? `$julia -e "println(VERSION)"` :
        `$python -I -B -c "import platform; print(platform.python_version())"`
    version_result = execute("runtime_version", version_command)
    runtime_version = strip(version_result.stdout)
    if version_result.exit_code != 0 || !occursin(r"^[0-9][A-Za-z0-9_.+!-]*$", runtime_version)
        summary["status"] = "FAILED"
        summary["reason"] = "The selected interpreter version could not be recorded."
        return summary
    end
    summary["runtime_version"] = runtime_version
    if specification.language == :julia
        _canonical_julia_layout(directory)
        code = "using Pkg, TOML; " * _julia_layout_check_code(directory) *
            "dependencies = Pkg.dependencies(); versions = Dict(info.name => string(info.version) for info in values(dependencies) if info.version !== nothing); TOML.print(stdout, Dict(\"dependency_count\" => length(dependencies), \"packages\" => versions); sorted=true)"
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
    else
        lock_path = joinpath(directory, "Manifest.toml")
        if !isfile(lock_path)
            project_path = joinpath(directory, "Project.toml")
            empty_project = isfile(project_path) && isempty(get(TOML.parsefile(project_path), "deps", Dict()))
            empty_observation = get(TOML.parse(versions_result.stdout), "dependency_count", nothing) == 0
            if !isempty(specification.packages) || !isempty(summary["package_versions"]) || !empty_project || !empty_observation
                summary["status"] = "OUTPUT_INVALID"
                summary["reason"] = "The native package manager did not produce a version lock for the installed software."
                return summary
            end
            # Capture the observed empty resolution, without invoking a resolver,
            # registry, or installer. Nonempty dependency sets never use this path.
            _toml_write(lock_path, Dict("julia_version" => runtime_version,
                "manifest_format" => "2.0", "deps" => Dict{String,Any}()))
        end
        TOML.parsefile(lock_path)
        # Pkg may select a versioned, alternate, or workspace lock independently
        # of the fixed filename. Bind the hash to its actual active lock.
        _canonical_julia_layout(directory)
        code = "using Pkg, SHA; " * _julia_layout_check_code(directory) *
            "print(bytes2hex(sha256(read(environment.manifest_file))))"
        lock_result = execute("lock_verification", `$julia -e $code`)
        observed_hash = strip(lock_result.stdout)
        if lock_result.exit_code != 0 || observed_hash != bytes2hex(sha256(read(lock_path)))
            summary["status"] = "OUTPUT_INVALID"
            summary["reason"] = "The active Julia version lock could not be matched to the recorded software resolution."
            return summary
        end
    end
    summary["lock_file"] = specification.language == :julia ? "Manifest.toml" : "requirements.lock"
    summary["lock_sha256"] = bytes2hex(sha256(read(joinpath(directory, summary["lock_file"]))))
    _toml_write(request_path, record)
    _toml_write(joinpath(directory, "package_versions.toml"), Dict("packages" => summary["package_versions"]))
    summary["status"] = "AVAILABLE"
    return summary
end

end # module
