"""Transactional acceptance driver for caller-reviewed command requests.

Invoke once under run_in_fresh_workspace.jl. The request is TOML with `preflight`
command tables (name, command, blocking), and `models` tables (id, smoke, attempts,
validation, render, summary_outputs). Each smoke has id, command, and plan; each target attempt has
command and plan, whose smoke_id names a passing smoke of the same method,
implementation, and environment. Plans require workflow_id, method_family,
implementation_identity, environment_id, and a controls table. Target plans also
require nonempty required_outputs under outputs/, relative to the attempt directory. Validation
and render are nonempty command-table lists. summary_outputs lists the expected
summary files under outputs/summary/ relative to the successful attempt. Commands are argument arrays, never
shell strings. They come from the reviewed acceptance request, not model documents.

Commands receive LATTICE_NUMERICS_ACCEPTANCE_DIR, LATTICE_NUMERICS_ATTEMPT_DIR,
LATTICE_NUMERICS_WORKFLOW_PLAN, and LATTICE_NUMERICS_WORKFLOW_PLAN_SHA256 as
repository-relative paths / a hash. All outputs stay in the ignored workspace.
Each alternative smoke is independent. Target retries use a new predeclared plan
and a fresh attempt directory. There is no resume option and no workflow engine.
Declare every final-summary spectrum in target required_outputs: typed low-energy
spectra are checked directly against the sealed method and implementation/runtime
identities, in addition to the request's scientific validation commands.
Scientific attempts live at work/<source>/<ed|dmrg>/<unique-run>/; operational
acceptance records stay separate. Known method families derive their artifact method;
other method families explicitly provide artifact_method = "ed" or "dmrg".
"""
module ModelAcceptance

using TOML
using SHA
using UUIDs
import JSON3

include(joinpath(@__DIR__, "..", "harness", "src", "diagnostics", "RegistryLoader.jl"))

_lock(root) = joinpath(root, "lattice_numerics", "resources", "local", "locks", "lattice_numerics_work.lock")
_portable(path, root) = replace(relpath(path, root), '\\' => '/')
_digest(path) = bytes2hex(sha256(read(path)))

function _lease_alive(root, token, owner)
    isempty(token) && return false
    owner > 0 || return false
    lock = _lock(root)
    isdir(lock) && !islink(lock) || return false
    lease = joinpath(lock, "child-lease.toml")
    isfile(lease) && !islink(lease) || return false
    try
        record = TOML.parsefile(lease)
        get(record, "token", "") == token && get(record, "owner_pid", 0) == owner || return false
        return ccall(:kill, Cint, (Cint, Cint), owner, 0) == 0
    catch
        return false
    end
end

function _lease_monitor(root, token, owner)
    initial = stat(_lock(root))
    identity = (initial.device, initial.inode, initial.ctime)
    lost = Ref(false)
    return function ()
        lost[] && return false
        current_identity = try
            current = stat(_lock(root))
            (current.device, current.inode, current.ctime)
        catch
            nothing
        end
        live = current_identity == identity && _lease_alive(root, token, owner) &&
            Int(ccall(:getppid, Cint, ())) == owner
        lost[] = !live
        return live
    end
end

function _write_closed(path, record; guard = () -> true)
    ispath(path) && throw(ArgumentError("acceptance records are immutable"))
    temporary, io = mktemp(dirname(path))
    try
        TOML.print(io, record; sorted = true)
        close(io)
        TOML.parsefile(temporary) == record || error("acceptance record readback failed")
        guard() || error("workspace lease ended during record write")
        mv(temporary, path)
    finally
        isopen(io) && close(io)
        isfile(temporary) && rm(temporary)
    end
    return _digest(path)
end

function _label(value)
    value isa AbstractString && occursin(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$", value) ||
        throw(ArgumentError("acceptance labels must be portable nonempty identifiers"))
    return String(value)
end

function _command(step)
    command = step["command"]
    command isa AbstractVector && !isempty(command) &&
        all(arg -> arg isa AbstractString && !isempty(arg) && !occursin('\0', arg), command) ||
        throw(ArgumentError("commands must be nonempty argument arrays"))
    # Saved commands are replayable without machine-specific absolute paths.
    any(arg -> isabspath(arg) || occursin(r"(?:^|[ =\"'])/(?:Users|home|private|tmp)/", arg), command) &&
        throw(ArgumentError("acceptance commands must use portable executable names and repository-relative paths"))
    return String.(command)
end

function _validate_plan(plan; target = false)
    plan isa AbstractDict || throw(ArgumentError("a workflow plan table is required"))
    _validate_portable_value(plan)
    for key in ("workflow_id", "method_family", "implementation_identity", "environment_id")
        _label(plan[key])
    end
    _artifact_method(plan)
    get(plan, "controls", nothing) isa AbstractDict || throw(ArgumentError("plan controls must be explicit"))
    if target
        _label(plan["smoke_id"])
        _validate_output_paths(plan["required_outputs"])
    end
    return plan
end

function _artifact_method(plan)
    family = plan["method_family"]
    known = family == "dmrg" ? "dmrg" : family in ("full_diagonalization", "lanczos",
        "restarted_lanczos", "symmetry_resolved_lanczos", "symmetry_resolved_restarted_lanczos",
        "stabilizer_formalism") ? "ed" : nothing
    method = get(plan, "artifact_method", known)
    method in ("ed", "dmrg") || throw(ArgumentError("method family requires explicit artifact_method ed or dmrg"))
    known === nothing || method == known || throw(ArgumentError("artifact method conflicts with numerical method family"))
    return method
end

function _validate_portable_value(value)
    if value isa AbstractDict
        for (key, item) in value
            key isa AbstractString || throw(ArgumentError("workflow plan keys must be strings"))
            _validate_portable_value(key)
            _validate_portable_value(item)
        end
    elseif value isa AbstractVector
        foreach(_validate_portable_value, value)
    elseif value isa AbstractString
        occursin(r"[\x00-\x1f\x7f]|(?:^|[\s\"'=])(?:/|~/|[A-Za-z]:[\\/])", value) &&
            throw(ArgumentError("workflow plans must contain portable text and repository-relative paths"))
    elseif value isa Real
        isfinite(value) || throw(ArgumentError("workflow plan numerical controls must be finite"))
    else
        throw(ArgumentError("unsupported workflow plan value"))
    end
end

function _validate_output_paths(outputs; summary = false)
    outputs isa AbstractVector && !isempty(outputs) || throw(ArgumentError("expected outputs must be explicit"))
    for output in outputs
        output isa AbstractString && !isabspath(output) && !('\\' in output) &&
            !any(in(("", ".", "..")), split(output, '/')) ||
            throw(ArgumentError("outputs must be paths inside the attempt directory"))
        startswith(output, summary ? "outputs/summary/" : "outputs/") ||
            throw(ArgumentError("scientific outputs must use the canonical attempt output tree"))
    end
end

function _validate_spectrum_execution_method(document, plan)
    get(document, "artifact_type", "") == "low-energy-spectrum-v1" || return
    controls = filter(control -> get(control, "name", "") == "execution_method",
        get(document, "numerical_controls", []))
    length(controls) == 1 || error("spectrum requires one recorded execution method")
    method = only(controls)["value"]
    for (source_field, plan_field) in (("method_family_id", "method_family"),
        ("implementation_id", "implementation_identity"), ("environment_id", "environment_id"))
        get(method, source_field, nothing) == plan[plan_field] ||
            error("spectrum execution method differs from the sealed target plan")
    end
    display = get(method, "display_name", nothing)
    display isa AbstractString && !isempty(strip(display)) || error("spectrum method display name is required")
    document["implementation"]["implementation_id"] == method["implementation_id"] ||
        error("spectrum method differs from its implementation identity")
    document["environment"]["environment_id"] == method["environment_id"] ||
        error("spectrum method differs from its runtime identity")
    document["method"] == plan["artifact_method"] && document["run_id"] == plan["attempt_id"] ||
        error("spectrum run identity differs from its canonical target attempt")
end

function _read_outputs(path, outputs; plan = nothing)
    _validate_output_paths(outputs)
    hashes = Dict{String,String}()
    for output in outputs
        file = joinpath(path, output)
        isfile(file) && !islink(file) &&
            startswith(realpath(file), realpath(path) * Base.Filesystem.path_separator) ||
            error("required output is missing or outside its attempt")
        hashes[output] = _digest(file)
        if endswith(lowercase(output), ".json")
            document = JSON3.read(read(file, String), Dict{String,Any})
            plan === nothing || _validate_spectrum_execution_method(document, plan)
        end
    end
    return hashes
end

_sanitize_text(text, root) = replace(text, root => "<repository>",
    r"(?<![A-Za-z0-9])/(?:[^\s\"']+/)*[^\s\"']+" => "<local-path>")

function _stderr_summary(path, root)
    raw = isfile(path) ? read(path, String) : ""
    # The complete private stderr remains under resources/local; the acceptance
    # record retains a concise portable diagnostic and the command exit code.
    text = _sanitize_text(raw, root)
    return first(text, min(length(text), 2000))
end

function run_acceptance(request; repository_root = RegistryLoader.find_repository_root())
    root = realpath(repository_root)
    token = get(ENV, "LATTICE_NUMERICS_WORKSPACE_TOKEN", "")
    owner = tryparse(Int, get(ENV, "LATTICE_NUMERICS_WORKSPACE_OWNER", ""))
    owner = something(owner, 0)
    _lease_alive(root, token, owner) || error("acceptance requires the live fresh-workspace parent lock")
    Int(ccall(:getppid, Cint, ())) == owner || error("acceptance must be the workspace wrapper's direct child")
    any(haskey(request, key) for key in ("acceptance_id", "resume", "resume_id")) &&
        throw(ArgumentError("acceptance cannot resume; retry with a new fresh workspace"))
    claim = joinpath(_lock(root), "acceptance-claimed")
    ispath(claim) && error("this workspace lease has already started an acceptance")
    acceptance_id = "acceptance-" * string(uuid4())
    write(claim, acceptance_id)
    alive = _lease_monitor(root, token, owner)
    directory = joinpath(root, "lattice_numerics", "work", "acceptance", acceptance_id)
    mkpath(directory)
    private_logs = joinpath(root, "lattice_numerics", "resources", "local", "acceptance-logs", acceptance_id)
    mkpath(private_logs)
    events = Dict{String,Any}[]
    failures = Dict{String,Any}[]
    command_hashes = Dict{Tuple{String,String,String},String}()
    sealed_plans = Dict{String,String}()
    scientific_outputs = Dict{String,String}()
    scientific_started = Ref(false)
    function event(name; model = "", attempt = "", attempt_directory = "", workflow_plan_path = "")
        record = Dict{String,Any}("sequence" => length(events) + 1, "event" => name,
            "model" => model, "attempt" => attempt, "workspace_lock_held" => alive(),
            "attempt_directory" => attempt_directory, "workflow_plan_path" => workflow_plan_path)
        push!(events, record)
        open(joinpath(directory, "events.log"), "a") do io
            println(io, join((record["sequence"], name, model, attempt, record["workspace_lock_held"]), '\t'))
        end
        return record["sequence"]
    end
    event("acceptance_created")
    function execute(step, phase; model = "", attempt = "", attempt_dir = directory,
        plan_path = "", plan_hash = "")
        alive() || error("workspace lease ended before command launch")
        command = _command(step)
        isempty(plan_path) || _digest(plan_path) == plan_hash || error("sealed plan changed before launch")
        phase in ("smoke", "target") && (scientific_started[] = true)
        sequence = event(phase * "_started"; model, attempt,
            attempt_directory = _portable(attempt_dir, root),
            workflow_plan_path = isempty(plan_path) ? "" : _portable(plan_path, root))
        log_prefix = lpad(string(sequence), 5, '0')
        stdout_path = joinpath(private_logs, log_prefix * ".stdout")
        stderr_path = joinpath(private_logs, log_prefix * ".stderr")
        process = nothing
        interrupted = false
        exit_code = -1
        launch_error = ""
        try
            cmd = addenv(Cmd(Cmd(command); dir = root),
                "LATTICE_NUMERICS_ACCEPTANCE_DIR" => _portable(directory, root),
                "LATTICE_NUMERICS_ATTEMPT_DIR" => _portable(attempt_dir, root),
                "LATTICE_NUMERICS_WORKFLOW_PLAN" => isempty(plan_path) ? "" : _portable(plan_path, root),
                "LATTICE_NUMERICS_WORKFLOW_PLAN_SHA256" => plan_hash)
            process = run(pipeline(ignorestatus(cmd); stdout = stdout_path, stderr = stderr_path); wait = false)
            while !process_exited(process)
                if !alive()
                    interrupted = true
                    kill(process, Base.SIGKILL)
                    break
                end
                sleep(0.02)
            end
            wait(process)
            exit_code = Int(process.exitcode)
        catch error
            launch_error = "command execution failed ($(nameof(typeof(error))))"
        end
        held = alive()
        unchanged = isempty(plan_path) || (isfile(plan_path) && _digest(plan_path) == plan_hash)
        record = Dict{String,Any}("command" => command, "exit_code" => exit_code,
            "stderr" => _stderr_summary(stderr_path, root), "execution_error" => launch_error,
            "scientific_calculation_started" => scientific_started[], "workspace_lock_held" => held,
            "workspace_lease_interrupted" => interrupted, "plan_unchanged" => unchanged,
            "phase" => phase, "model" => model, "attempt_id" => attempt,
            "plan_sha256" => plan_hash, "start_sequence" => sequence)
        passed = exit_code == 0 && held && !interrupted && unchanged && isempty(launch_error)
        record["passed"] = passed
        record["finish_sequence"] = event(phase * "_finished"; model, attempt)
        command_hashes[(phase, model, attempt)] = _write_closed(joinpath(directory, log_prefix * "-command.toml"), record)
        passed || push!(failures, record)
        return passed
    end
    function seal(plan, path; target = false, model, attempt)
        alive() || error("workspace lease ended before plan sealing")
        _validate_plan(plan; target)
        hash = _write_closed(path, plan)
        _validate_plan(TOML.parsefile(path); target)
        sealed_plans[path] = hash
        sequence = event("plan_sealed"; model, attempt, workflow_plan_path = _portable(path, root))
        _write_closed(path * ".seal.toml", Dict("plan_sha256" => hash, "sequence" => sequence,
            "attempt_id" => attempt, "workspace_lock_held" => alive()))
        return hash
    end
    status = "ABORTED"
    reason = ""
    try
        checks = get(request, "preflight", [])
        isempty(checks) && throw(ArgumentError("preflight checks must be explicit"))
        preflight = Dict{String,Any}[]
        for check in checks
            name = _label(check["name"])
            blocking = get(check, "blocking", true)
            blocking isa Bool || throw(ArgumentError("preflight blocking must be Boolean"))
            passed = execute(check, "preflight"; attempt = name)
            push!(preflight, Dict("name" => name, "blocking" => blocking, "passed" => passed))
        end
        _write_closed(joinpath(directory, "preflight.toml"), Dict("checks" => preflight))
        event("preflight_closed")
        all(check -> !check["blocking"] || check["passed"], preflight) || error("blocking preflight check failed")
        models = request["models"]
        isempty(models) && throw(ArgumentError("at least one model is required"))
        ids = [_label(model["id"]) for model in models]
        all(id -> occursin(r"^[a-z0-9][a-z0-9._-]*$", id), ids) ||
            throw(ArgumentError("model source IDs must match canonical run path identifiers"))
        length(unique(ids)) == length(ids) || throw(ArgumentError("model identifiers must be unique"))
        event("models_enumerated")
        smoke_plans = Dict{Tuple{String,String},Any}()
        initial_targets = Dict{Tuple{String,Int},String}()
        for model in models
            isempty(model["smoke"]) && throw(ArgumentError("independent smoke calculations are required"))
            isempty(model["attempts"]) && throw(ArgumentError("target attempts must be explicit"))
            isempty(model["validation"]) && throw(ArgumentError("scientific output validation is required"))
            isempty(model["render"]) && throw(ArgumentError("summary rendering is required"))
            _validate_output_paths(model["summary_outputs"]; summary = true)
            for (index, target) in enumerate(model["attempts"])
                plan = _validate_plan(target["plan"]; target = true)
                initial_dir = joinpath(directory, model["id"], "initial-target-plans")
                mkpath(initial_dir)
                initial_targets[(model["id"], index)] = seal(plan,
                    joinpath(initial_dir, "target-$(index).toml"); target = true,
                    model = model["id"], attempt = "initial-target-$(index)")
            end
            for smoke in model["smoke"]
                id = _label(smoke["id"])
                key = (model["id"], id)
                haskey(smoke_plans, key) && throw(ArgumentError("smoke identifiers must be unique per model"))
                attempt = "smoke-" * string(uuid4())
                plan = deepcopy(smoke["plan"])
                plan["artifact_method"] = _artifact_method(plan)
                plan["attempt_id"] = attempt
                path = joinpath(root, "lattice_numerics", "work", model["id"], plan["artifact_method"], attempt)
                plan_path = joinpath(path, "inputs", "workflow_plan.toml")
                mkpath(dirname(plan_path))
                hash = seal(plan, plan_path; model = model["id"], attempt)
                smoke_plans[key] = (; path, plan_path, hash, attempt, plan)
            end
        end
        smoke_passes = Dict{Tuple{String,String},Bool}()
        for model in models, smoke in model["smoke"]
            key = (model["id"], smoke["id"])
            entry = smoke_plans[key]
            smoke_passes[key] = execute(smoke, "smoke"; model = model["id"], attempt = entry.attempt,
                attempt_dir = entry.path, plan_path = entry.plan_path, plan_hash = entry.hash)
        end
        completed_targets = Any[]
        for model in models
            completed = false
            for (index, target) in enumerate(model["attempts"])
                plan = deepcopy(_validate_plan(target["plan"]; target = true))
                key = (model["id"], plan["smoke_id"])
                get(smoke_passes, key, false) || error("target method lacks a passing independent smoke")
                smoke_plan = smoke_plans[key].plan
                all(plan[field] == smoke_plan[field] for field in
                    ("method_family", "implementation_identity", "environment_id")) ||
                    error("target method, implementation, or environment differs from the smoke")
                attempt = "target-" * string(uuid4())
                plan["attempt_id"] = attempt
                plan["artifact_method"] = _artifact_method(plan)
                plan["initial_plan_sha256"] = initial_targets[(model["id"], index)]
                plan["smoke_plan_sha256"] = smoke_plans[key].hash
                plan["smoke_evidence_sha256"] = command_hashes[("smoke", model["id"], smoke_plans[key].attempt)]
                path = joinpath(root, "lattice_numerics", "work", model["id"], plan["artifact_method"], attempt)
                plan_path = joinpath(path, "inputs", "workflow_plan.toml")
                mkpath(dirname(plan_path))
                hash = seal(plan, plan_path; target = true, model = model["id"], attempt)
                passed = execute(target, "target"; model = model["id"], attempt,
                    attempt_dir = path, plan_path, plan_hash = hash)
                if passed
                    try
                        hashes = _read_outputs(path, plan["required_outputs"]; plan)
                        for (relative, digest) in hashes
                            scientific_outputs[joinpath(path, relative)] = digest
                        end
                    catch error
                        sequence = event("output_validation_failed"; model = model["id"], attempt)
                        failure = Dict{String,Any}("command" => _command(target), "exit_code" => 0,
                            "stderr" => _sanitize_text(sprint(showerror, error), root),
                            "phase" => "output_validation", "failure_kind" => "OUTPUT_INVALID",
                            "scientific_calculation_started" => true, "workspace_lock_held" => alive(),
                            "attempt_id" => attempt, "plan_sha256" => hash, "passed" => false)
                        push!(failures, failure)
                        _write_closed(joinpath(directory, lpad(string(sequence), 5, '0') * "-output-validation.toml"), failure)
                        passed = false
                    end
                end
                if passed
                    for check in model["validation"]
                        passed &= execute(check, "validation"; model = model["id"], attempt,
                            attempt_dir = path, plan_path, plan_hash = hash)
                    end
                end
                if passed
                    push!(completed_targets, (; model, attempt, path, plan_path, hash))
                    completed = true
                    break
                end
                event("retry_requires_new_attempt"; model = model["id"], attempt)
            end
            completed || error("all target attempts failed")
        end
        for entry in completed_targets
            for render in entry.model["render"]
                execute(render, "render"; model = entry.model["id"], attempt = entry.attempt,
                    attempt_dir = entry.path, plan_path = entry.plan_path, plan_hash = entry.hash) ||
                    error("summary rendering failed")
            end
            hashes = _read_outputs(entry.path, entry.model["summary_outputs"])
            _write_closed(joinpath(entry.path, "summary-readback.toml"), Dict("files" => hashes))
            event("summary_readback_closed"; model = entry.model["id"], attempt = entry.attempt)
        end
        for (path, digest) in sealed_plans
            isfile(path) && !islink(path) && _digest(path) == digest ||
                error("an earlier sealed workflow plan changed before acceptance completion")
        end
        for (path, digest) in scientific_outputs
            isfile(path) && !islink(path) && _digest(path) == digest ||
                error("a scientific output changed after target validation")
        end
        event("sealed_evidence_rechecked")
        alive() || error("workspace lease ended before acceptance completion")
        status = "COMPLETED"
    catch error
        reason = _sanitize_text(sprint(showerror, error), root)
    end
    event("final_report_writing")
    report = Dict(
        "acceptance_id" => acceptance_id, "status" => status, "reason" => reason,
        "scientific_calculation_started" => scientific_started[], "workspace_lock_held" => alive(),
        "failures" => failures, "events" => events)
    report_path = joinpath(directory, "acceptance_report.toml")
    try
        _write_closed(report_path, report; guard = () -> status != "COMPLETED" || alive())
    catch
        report["status"] = status = "ABORTED"
        report["reason"] = "workspace lease ended before the final report closed"
        report["workspace_lock_held"] = alive()
        _write_closed(report_path, report)
    end
    if status == "COMPLETED" && !alive()
        mv(report_path, joinpath(directory, "interrupted-final-report.toml"))
        report["status"] = status = "ABORTED"
        report["reason"] = "workspace lease ended during final report publication"
        report["workspace_lock_held"] = false
        _write_closed(report_path, report)
    end
    event("final_report_closed")
    return status == "COMPLETED" ? 0 : 1
end

function main(args = ARGS; repository_root = RegistryLoader.find_repository_root())
    length(args) == 1 || throw(ArgumentError("provide one reviewed acceptance request TOML file"))
    return run_acceptance(TOML.parsefile(only(args)); repository_root)
end

end

if abspath(PROGRAM_FILE) == @__FILE__
    try
        exit(ModelAcceptance.main())
    catch error
        println(stderr, "Acceptance could not start: ", sprint(showerror, error))
        exit(1)
    end
end
