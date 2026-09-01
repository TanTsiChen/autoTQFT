using Test
using SHA

module WorkspaceLifecycleUnitHarness

const HARNESS_SOURCE_ROOT = normpath(joinpath(@__DIR__, "..", "..", "src"))

include(joinpath(HARNESS_SOURCE_ROOT, "diagnostics", "RegistryLoader.jl"))
include(joinpath(HARNESS_SOURCE_ROOT, "runtime", "WorkspaceLifecycle.jl"))

end


const WORKSPACE_LIFECYCLE_UNIT = WorkspaceLifecycleUnitHarness.WorkspaceLifecycle
const WORKSPACE_LIFECYCLE_SOURCE = normpath(joinpath(
  @__DIR__,
  "..",
  "..",
  "src",
  "runtime",
  "WorkspaceLifecycle.jl",
))

function workspace_lifecycle_fake_repository(parent)
  root = joinpath(parent, "fake-repository")
  mkdir(root)
  mkpath(joinpath(root, "lattice_numerics", "resources"))
  mkpath(joinpath(root, "lattice_numerics", "work"))
  return realpath(root)
end

function workspace_lifecycle_lock_path(root)
  return joinpath(
    root,
    "lattice_numerics",
    "resources",
    "local",
    "locks",
    "lattice_numerics_work.lock",
  )
end

@testset "fresh workspace is exact, empty, and initialized once" begin
  mktempdir() do temporary_parent
    root = workspace_lifecycle_fake_repository(temporary_parent)
    work = joinpath(root, "lattice_numerics", "work")
    old_nested = joinpath(work, "old", "nested")
    mkpath(old_nested)
    write(joinpath(old_nested, "stale.txt"), "stale")
    outside = joinpath(root, "outside-workspace.txt")
    write(outside, "preserve")

    log_io = IOBuffer()
    callback_count = Ref(0)
    result = WORKSPACE_LIFECYCLE_UNIT.with_fresh_workspace(
      repository_root = root,
      log_io = log_io,
    ) do workspace
      callback_count[] += 1
      @test workspace == work
      @test isempty(readdir(workspace))
      for size_id in ("size-a", "size-b", "size-c")
        write(joinpath(workspace, "$(size_id).txt"), size_id)
      end
      return :completed
    end

    @test result == :completed
    @test callback_count[] == 1
    @test !ispath(joinpath(work, "old"))
    @test sort(readdir(work)) == ["size-a.txt", "size-b.txt", "size-c.txt"]
    @test read(outside, String) == "preserve"
    @test !ispath(workspace_lifecycle_lock_path(root))

    expected_hash = bytes2hex(sha256(read(WORKSPACE_LIFECYCLE_SOURCE)))
    @test WORKSPACE_LIFECYCLE_UNIT.source_sha256() == expected_hash
    log_text = String(take!(log_io))
    @test length(findall("phase=preflight", log_text)) == 1
    @test length(findall("phase=completion", log_text)) == 1
    @test occursin("target=lattice_numerics/work", log_text)
    @test occursin("source_sha256=$(expected_hash)", log_text)
    @test occursin("status=SUCCESS", log_text)
    @test !occursin(root, log_text)
  end
end

@testset "workspace target safety rejects links and dangerous paths" begin
  mktempdir() do temporary_parent
    root = workspace_lifecycle_fake_repository(temporary_parent)
    work = joinpath(root, "lattice_numerics", "work")
    outside = joinpath(temporary_parent, "outside-target")
    mkdir(outside)
    sentinel = joinpath(outside, "sentinel.txt")
    write(sentinel, "preserve")
    rm(work; recursive = true)
    symlink(outside, work)

    call = () -> WORKSPACE_LIFECYCLE_UNIT.with_fresh_workspace(
      _ -> nothing;
      repository_root = root,
      log_io = devnull,
    )
    @test_throws WORKSPACE_LIFECYCLE_UNIT.WorkspaceSafetyError call()
    @test read(sentinel, String) == "preserve"
  end

  mktempdir() do temporary_parent
    root = joinpath(temporary_parent, "fake-repository")
    mkdir(root)
    outside_lattice = joinpath(temporary_parent, "outside-lattice")
    mkpath(joinpath(outside_lattice, "work"))
    sentinel = joinpath(outside_lattice, "work", "sentinel.txt")
    write(sentinel, "preserve")
    symlink(outside_lattice, joinpath(root, "lattice_numerics"))

    call = () -> WORKSPACE_LIFECYCLE_UNIT.with_fresh_workspace(
      _ -> nothing;
      repository_root = root,
      log_io = devnull,
    )
    @test_throws WORKSPACE_LIFECYCLE_UNIT.WorkspaceSafetyError call()
    @test read(sentinel, String) == "preserve"
  end

  mktempdir() do temporary_parent
    root = workspace_lifecycle_fake_repository(temporary_parent)
    lattice_root = joinpath(root, "lattice_numerics")
    work = joinpath(lattice_root, "work")
    outside = joinpath(temporary_parent, "outside")

    @test_throws WORKSPACE_LIFECYCLE_UNIT.WorkspaceSafetyError begin
      WORKSPACE_LIFECYCLE_UNIT._validate_workspace_target(root, root)
    end
    @test_throws WORKSPACE_LIFECYCLE_UNIT.WorkspaceSafetyError begin
      WORKSPACE_LIFECYCLE_UNIT._validate_workspace_target(root, lattice_root)
    end
    @test_throws WORKSPACE_LIFECYCLE_UNIT.WorkspaceSafetyError begin
      WORKSPACE_LIFECYCLE_UNIT._validate_workspace_target(root, outside)
    end
    traversal = joinpath(work, "..", "work")
    @test_throws WORKSPACE_LIFECYCLE_UNIT.WorkspaceSafetyError begin
      WORKSPACE_LIFECYCLE_UNIT._validate_workspace_target(root, traversal)
    end
    @test_throws WORKSPACE_LIFECYCLE_UNIT.WorkspaceSafetyError begin
      WORKSPACE_LIFECYCLE_UNIT._canonical_repository_root(dirname(realpath("/")))
    end
  end
end

@testset "workspace lock refuses concurrency before cleanup" begin
  mktempdir() do temporary_parent
    root = workspace_lifecycle_fake_repository(temporary_parent)
    work = joinpath(root, "lattice_numerics", "work")
    entered = Channel{Nothing}(1)
    release = Channel{Nothing}(1)

    first = @async WORKSPACE_LIFECYCLE_UNIT.with_fresh_workspace(
      repository_root = root,
      log_io = devnull,
    ) do workspace
      write(joinpath(workspace, "active.txt"), "active")
      put!(entered, nothing)
      take!(release)
      return :first_completed
    end

    take!(entered)
    @test isfile(joinpath(work, "active.txt"))
    second = () -> WORKSPACE_LIFECYCLE_UNIT.with_fresh_workspace(
      _ -> write(joinpath(work, "second.txt"), "second");
      repository_root = root,
      log_io = devnull,
    )
    @test_throws WORKSPACE_LIFECYCLE_UNIT.WorkspaceBusyError second()
    @test isfile(joinpath(work, "active.txt"))
    @test !isfile(joinpath(work, "second.txt"))

    put!(release, nothing)
    @test fetch(first) == :first_completed
    @test !ispath(workspace_lifecycle_lock_path(root))
  end
end

@testset "workspace lock is released on callback failure" begin
  mktempdir() do temporary_parent
    root = workspace_lifecycle_fake_repository(temporary_parent)
    marker = ErrorException("intentional callback failure")
    failure_log = IOBuffer()
    observed = try
      WORKSPACE_LIFECYCLE_UNIT.with_fresh_workspace(
        _ -> throw(marker);
        repository_root = root,
        log_io = failure_log,
      )
      nothing
    catch error
      error
    end

    @test observed === marker
    @test occursin("status=FAILED", String(take!(failure_log)))
    @test !ispath(workspace_lifecycle_lock_path(root))

    result = WORKSPACE_LIFECYCLE_UNIT.with_fresh_workspace(
      () -> :reacquired;
      repository_root = root,
      log_io = devnull,
    )
    @test result == :reacquired
    @test !ispath(workspace_lifecycle_lock_path(root))
  end
end
