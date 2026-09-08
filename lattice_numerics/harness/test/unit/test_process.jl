@testset "Test subprocesses retain the CLI-selected project" begin
  active = Base.active_project()
  @test active !== nothing
  helper = abspath(joinpath(@__DIR__, "..", "test_process.jl"))
  mktempdir() do directory
    other = joinpath(directory, "other-project")
    mkdir(other)
    write(joinpath(other, "Project.toml"), "[deps]\n")
    source = raw"""
    using Test
    @test !haskey(ENV, "JULIA_PROJECT")
    include(ARGS[1])
    expected = abspath(Base.active_project())
    expected_depot = abspath.(DEPOT_PATH)
    grandchild = "using JSON3; @assert abspath(Base.active_project()) == ARGS[1]; " *
      "@assert JSON3.read(JSON3.write([2, 3]), Vector{Int}) == [2, 3]"
    child = "using JSON3; @assert abspath(Base.active_project()) == ARGS[1]; " *
      "@assert abspath.(DEPOT_PATH) == " * repr(expected_depot) * "; " *
      "run(`\$(Base.julia_cmd()) --startup-file=no -e \$(ARGS[2]) \$(ARGS[1])`)"
    command = `$(test_julia_cmd()) --startup-file=no -e $child $expected $grandchild`
    cd(ARGS[2]) do
      @test success(pipeline(command; stdout = stdout, stderr = stderr))
    end
    other = ARGS[3]
    other_depot = joinpath(other, "depot")
    explicit = "@assert dirname(abspath(Base.active_project())) == ARGS[1]; " *
      "@assert DEPOT_PATH == [ARGS[2]]; @assert Base.find_package(string(:JSON3)) === nothing"
    command = addenv(`$(test_julia_cmd()) --startup-file=no --project=$other -e $explicit $other $other_depot`,
      "JULIA_DEPOT_PATH" => other_depot)
    @test success(pipeline(command; stdout = stdout, stderr = stderr))
    @test !haskey(ENV, "JULIA_PROJECT")
    """
    # Start the reproducer with only --project, never an ambient JULIA_PROJECT.
    command = addenv(`$(Base.julia_cmd()) --startup-file=no --project=$(dirname(active)) -e $source $helper $directory $other`,
      "JULIA_PROJECT" => nothing, "JULIA_LOAD_PATH" => "@:@stdlib")
    @test success(pipeline(command; stdout = stdout, stderr = stderr))
  end
end
