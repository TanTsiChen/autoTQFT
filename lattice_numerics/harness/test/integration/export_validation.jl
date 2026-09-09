using SHA

@testset "export manifest independently validates archive closure" begin
  repository_root = LatticeNumericsHarness.find_repository_root()
  nonce = string(getpid(), "-", time_ns())
  model_id = "harness-export-smoke-$(nonce)"
  run_id = "run-$(nonce)"
  relative_output = "lattice_numerics/work/$(model_id)/ed/$(run_id)/outputs"
  model_work_root = joinpath(repository_root, "lattice_numerics", "work", model_id)
  output_root = joinpath(repository_root, split(relative_output, '/')...)
  mkpath(output_root)
  try
    report = pipeline_report_artifact()[1]
    report["run_id"] = run_id
    report_path = joinpath(output_root, "report.json")
    markdown_path = joinpath(output_root, "report.md")
    open(report_path, "w") do io
      write(io, LatticeNumericsHarness.Renderer.canonical_json(report), '\n')
    end
    write(markdown_path, "# Deterministic export smoke report\n")
    sealed_sha256 = Dict(
      "report.json" => bytes2hex(sha256(read(report_path))),
      "report.md" => bytes2hex(sha256(read(markdown_path))),
    )

    archive_path = joinpath(output_root, "diagnostics.tar")
    result = LatticeNumericsHarness.export_diagnostics(
      output_root,
      archive_path;
      allowlist = ["report.md", "report.json"],
      source_report_id = report["artifact_id"],
      source_report_type = report["artifact_type"],
      source_report_archive_entry_path = "report.json",
      source_report_path = "$(relative_output)/report.json",
      source_repository_prefix = relative_output,
      sealed_paths = ["report.json", "report.md"],
      sealed_sha256 = sealed_sha256,
      scientific_roles = Dict(
        "report.json" => "SOURCE_REPORT",
        "report.md" => "RENDERED_REPORT",
      ),
      source_report_validator = validate_pipeline_envelope,
      exporter_source_path = joinpath(
        repository_root, "lattice_numerics", "harness", "src", "diagnostics", "Exporter.jl",
      ),
      archive_repository_path = "$(relative_output)/diagnostics.tar",
      portable_manifest_repository_path = "$(relative_output)/export_manifest.json",
      policy_source_path = joinpath(
        repository_root, "lattice_numerics", "library", "common", "conventions",
        "numerical-policies.toml",
      ),
      export_id = "export.$(run_id)",
    )
    manifest = LatticeNumericsHarness.export_manifest_envelope(result, report)
    manifest_path = joinpath(output_root, "manifest-artifact.json")
    open(manifest_path, "w") do io
      write(io, LatticeNumericsHarness.Renderer.canonical_json(manifest), '\n')
    end

    validator = joinpath(repository_root, "lattice_numerics", "tools", "validate_artifact.jl")
    validation = `$(test_julia_cmd()) --startup-file=no $validator $manifest_path`
    @test success(pipeline(validation; stdout = devnull, stderr = devnull))

    original_archive = read(archive_path)
    damaged_archive = copy(original_archive)
    damaged_archive[513] = xor(damaged_archive[513], 0x01)
    write(archive_path, damaged_archive)
    @test !success(pipeline(ignorestatus(validation); stdout = devnull, stderr = devnull))
    write(archive_path, original_archive)
    @test success(pipeline(validation; stdout = devnull, stderr = devnull))
  finally
    rm(model_work_root; recursive = true, force = true)
  end
end
