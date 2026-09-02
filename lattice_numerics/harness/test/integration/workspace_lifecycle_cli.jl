using Test

const WORKSPACE_LIFECYCLE_CLI = normpath(joinpath(
  @__DIR__,
  "..",
  "..",
  "..",
  "tools",
  "run_in_fresh_workspace.jl",
))

include(WORKSPACE_LIFECYCLE_CLI)

function workspace_lifecycle_cli_fake_repository(parent)
  root = joinpath(parent, "fake-cli-repository")
  mkdir(root)
  mkpath(joinpath(root, "lattice_numerics", "resources"))
  mkpath(joinpath(root, "lattice_numerics", "work"))
  return realpath(root)
end

function workspace_lifecycle_julia_arguments()
  return String[String(argument) for argument in Base.julia_cmd().exec]
end

function workspace_lifecycle_cli_lock_path(root)
  return joinpath(
    root, "lattice_numerics", "resources", "local", "locks",
    "lattice_numerics_work.lock",
  )
end

@testset "fresh workspace CLI preserves child exit codes" begin
  mktempdir() do temporary_parent
    root = workspace_lifecycle_cli_fake_repository(temporary_parent)
    work = joinpath(root, "lattice_numerics", "work")
    write(joinpath(work, "stale.txt"), "stale")
    child_arguments = vcat(
      ["--"],
      workspace_lifecycle_julia_arguments(),
      ["--startup-file=no", "-e", "exit(23)"],
    )
    log_io = IOBuffer()

    @test run_in_fresh_workspace_main(
      child_arguments;
      repository_root = root,
      log_io = log_io,
    ) == 23
    @test isempty(readdir(work))
    log_text = String(take!(log_io))
    @test endswith(
      log_text,
      "The calculation stopped with exit code 23.\n" *
      "No incomplete result was marked as finished.\n",
    )
    @test !occursin("The calculation stopped because of an error.", log_text)
    @test !occursin("status=", log_text)
    @test !occursin("phase=", log_text)
    @test !occursin("source_sha256=", log_text)
    @test !ispath(workspace_lifecycle_cli_lock_path(root))
  end

  mktempdir() do temporary_parent
    root = workspace_lifecycle_cli_fake_repository(temporary_parent)
    driver = """
    include($(repr(WORKSPACE_LIFECYCLE_CLI)))
    code = run_in_fresh_workspace_main(
      ARGS[2:end];
      repository_root = ARGS[1],
      log_io = devnull,
    )
    exit(code)
    """
    outer_arguments = vcat(
      workspace_lifecycle_julia_arguments(),
      ["--startup-file=no", "-e", driver, root, "--"],
      workspace_lifecycle_julia_arguments(),
      ["--startup-file=no", "-e", "exit(37)"],
    )
    process = run(ignorestatus(Cmd(outer_arguments)))

    @test process.exitcode == 37
    @test isempty(readdir(joinpath(root, "lattice_numerics", "work")))
  end
end

@testset "CLI validation does not initialize a workspace" begin
  mktempdir() do temporary_parent
    root = workspace_lifecycle_cli_fake_repository(temporary_parent)
    sentinel = joinpath(root, "lattice_numerics", "work", "sentinel.txt")
    write(sentinel, "preserve")
    log_io = IOBuffer()

    @test run_in_fresh_workspace_main(
      String[];
      repository_root = root,
      log_io = log_io,
    ) == 64
    @test read(sentinel, String) == "preserve"
    message = String(take!(log_io))
    @test occursin("Could not start the calculation.", message)
    @test occursin("Reason: This command needs a program to run.", message)
    @test occursin("Next step:", message)
    @test occursin("Example:", message)
    @test !occursin("Usage:", message)
  end
end

@testset "diagnostic, render, validation, and export CLIs do not clean work" begin
  tools_root = normpath(joinpath(@__DIR__, "..", "..", "..", "tools"))
  protected_tools = [
    "assemble_diagnostics.jl",
    "export_diagnostics.jl",
    "render_diagnostic_report.jl",
    "validate_artifact.jl",
    "validate_diagnostic_report.jl",
    "validate_knowledge_base.jl",
  ]
  for tool_name in protected_tools
    source = read(joinpath(tools_root, tool_name), String)
    @test !occursin("with_fresh_workspace", source)
    @test !occursin("WorkspaceLifecycle", source)
  end
end
