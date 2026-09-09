const MODEL_SOURCE_TEST_CONTRACT_ROOT = "lattice_" * "contract"
const MODEL_SOURCE_TEST_NUMERICS_ROOT = "lattice_" * "numerics"

model_source_test_contract_path(parts...) =
  join((MODEL_SOURCE_TEST_CONTRACT_ROOT, parts...), "/")

model_source_test_numerics_path(parts...) =
  join((MODEL_SOURCE_TEST_NUMERICS_ROOT, parts...), "/")

function model_source_captured_error(f)
  try
    f()
    return nothing
  catch exception
    return exception
  end
end

function model_snapshot_test_artifact(data, snapshot_hash)
  artifact = validation_report()
  artifact["schema_version"] = "model-snapshot-v1"
  artifact["artifact_type"] = "model-snapshot-v1"
  artifact["artifact_id"] = "model-snapshot"
  artifact["model_snapshot_sha256"] = snapshot_hash
  artifact["data"] = data
  return artifact
end

function write_model_source_test_file(root, relative_path, contents)
  path = joinpath(root, split(relative_path, '/')...)
  mkpath(dirname(path))
  write(path, contents)
  return path
end

function model_source_test_document()
  lattice_path = model_source_test_contract_path("lattices", "test", "lattice.md")
  symmetry_path =
    model_source_test_contract_path("lattices", "test", "symmetries.md")
  local_path = model_source_test_contract_path(
    "local_hilbert_spaces",
    "test",
    "local.md",
  )
  headings = join(
    ModelSource.ModelContractValidation.REQUIRED_MODEL_HEADINGS,
    "\n\n",
  )
  return """
  # Test model

  $(headings)

  - `$(lattice_path)`
  - `$(symmetry_path)`
  - `$(local_path)`
  - duplicate citation: `$(lattice_path)`
  """
end

function populate_model_source_test_contract(repository_root)
  write_model_source_test_file(
    repository_root,
    model_source_test_contract_path("lattices", "test", "lattice.md"),
    "# Lattice\n\n`$(model_source_test_contract_path("not-recursively-copied.md"))`\n",
  )
  write_model_source_test_file(
    repository_root,
    model_source_test_contract_path("lattices", "test", "symmetries.md"),
    "# Symmetries\n",
  )
  write_model_source_test_file(
    repository_root,
    model_source_test_contract_path(
      "local_hilbert_spaces",
      "test",
      "local.md",
    ),
    "# Local space\n",
  )
  write_model_source_test_file(
    repository_root,
    model_source_test_contract_path("not-recursively-copied.md"),
    "# Not a direct dependency\n",
  )
end

@testset "model snapshot schema compatibility" begin
  schema_path = joinpath(SCHEMA_ROOT, "model-snapshot-v1.schema.json")
  legacy_data = Dict{String, Any}(
    "source_kind" => "builtin",
    "model_id" => "test-model",
    "snapshot_path" =>
      "lattice_numerics/work/test-model/ed/schema-smoke/inputs/model/model.md",
    "normalized_sha256" => ZERO_HASH,
    "validation_status" => "PASS",
  )
  legacy = model_snapshot_test_artifact(legacy_data, ZERO_HASH)
  @test isnothing(validate_registered_schema(legacy, schema_path))
  @test validate_model_snapshot_bundle!(legacy; repository_root = REPOSITORY_ROOT)

  files = Any[
    Dict{String, Any}("bundle_path" => "model.md", "sha256" => ZERO_HASH),
    Dict{String, Any}(
      "bundle_path" =>
        model_source_test_contract_path("lattices", "test", "lattice.md"),
      "sha256" => repeat("1", 64),
    ),
  ]
  bundle_hash = ModelSource.canonical_bundle_sha256(files)
  bundled_data = deepcopy(legacy_data)
  bundled_data["snapshot_files"] = files
  bundled_data["bundle_sha256"] = bundle_hash
  bundled = model_snapshot_test_artifact(bundled_data, bundle_hash)
  @test isnothing(validate_registered_schema(bundled, schema_path))

  missing_bundle_hash = deepcopy(bundled)
  delete!(missing_bundle_hash["data"], "bundle_sha256")
  @test_throws ErrorException validate_registered_schema(
    missing_bundle_hash,
    schema_path,
  )

  missing_files = deepcopy(bundled)
  delete!(missing_files["data"], "snapshot_files")
  @test_throws ErrorException validate_registered_schema(missing_files, schema_path)
end

@testset "model source resolution and deterministic dependency bundle" begin
  mktempdir() do repository_root
    populate_model_source_test_contract(repository_root)
    write_model_source_test_file(
      repository_root,
      model_source_test_numerics_path("models", "INDEX.md"),
      """
      | Model ID | Specification | Other |
      | --- | --- | --- |
      | `test-model` | `$(model_source_test_numerics_path("models", "test-model", "model.md"))` | test |
      """,
    )
    write_model_source_test_file(
      repository_root,
      model_source_test_numerics_path("models", "test-model", "model.md"),
      model_source_test_document(),
    )

    builtin = ModelSource.resolve_model_source(
      repository_root;
      kind = "builtin",
      model_id = "test-model",
    )
    @test builtin.source_kind == "builtin"
    @test builtin.model_id == "test-model"

    repository = ModelSource.resolve_model_source(
      repository_root;
      kind = "repository",
      source_uri = "repo://" *
        model_source_test_numerics_path("models", "test-model", "model.md"),
    )
    @test repository.model_bytes == builtin.model_bytes
    @test repository.source_uri ==
      "repo://" * model_source_test_numerics_path(
        "models",
        "test-model",
        "model.md",
      )
    @test_throws ErrorException ModelSource.resolve_model_source(
      repository_root;
      kind = "repository",
      source_uri = "repo://" *
        model_source_test_numerics_path("models", "..", "outside.md"),
    )

    mktempdir() do external_root
      external_path = joinpath(external_root, "model.md")
      write(external_path, model_source_test_document())
      external = ModelSource.resolve_model_source(
        repository_root;
        kind = "external",
        external_path = external_path,
        opaque_source_id = "input-model",
      )
      @test !occursin(external_path, sprint(show, external))
      @test !occursin(external_path, sprint(show, ModelSource.source_metadata(external)))

      first_path =
        "lattice_numerics/work/input-model/ed/snapshot-one/inputs/model/model.md"
      first_snapshot = ModelSource.snapshot_model_source(
        repository_root,
        external,
        first_path,
      )
      @test first_snapshot["source_kind"] == "external"
      @test first_snapshot["opaque_source_id"] == "input-model"
      @test !occursin(external_path, sprint(show, first_snapshot))
      @test read(joinpath(repository_root, split(first_path, '/')...), String) ==
        model_source_test_document()

      expected_paths = [
        model_source_test_contract_path("lattices", "test", "lattice.md"),
        model_source_test_contract_path("lattices", "test", "symmetries.md"),
        model_source_test_contract_path(
          "local_hilbert_spaces",
          "test",
          "local.md",
        ),
        "model.md",
      ]
      @test String[entry["bundle_path"] for entry in first_snapshot["snapshot_files"]] ==
        expected_paths
      snapshot_root = dirname(joinpath(repository_root, split(first_path, '/')...))
      for dependency in expected_paths[1:3]
        @test isfile(joinpath(snapshot_root, split(dependency, '/')...))
      end
      @test !ispath(joinpath(
        snapshot_root,
        MODEL_SOURCE_TEST_CONTRACT_ROOT,
        "not-recursively-copied.md",
      ))

      @test ModelSource.canonical_bundle_sha256(first_snapshot["snapshot_files"]) ==
        ModelSource.canonical_bundle_sha256(reverse(first_snapshot["snapshot_files"]))

      changed_path = deepcopy(first_snapshot["snapshot_files"])
      changed_path[1]["bundle_path"] =
        model_source_test_contract_path("lattices", "test", "renamed.md")
      @test ModelSource.canonical_bundle_sha256(changed_path) !=
        first_snapshot["bundle_sha256"]

      write_model_source_test_file(
        repository_root,
        model_source_test_contract_path("lattices", "test", "lattice.md"),
        "# Changed lattice\n",
      )
      second_snapshot = ModelSource.snapshot_model_source(
        repository_root,
        external,
        "lattice_numerics/work/input-model/ed/snapshot-two/inputs/model/model.md",
      )
      @test second_snapshot["bundle_sha256"] != first_snapshot["bundle_sha256"]

      duplicate_files = deepcopy(first_snapshot["snapshot_files"])
      push!(duplicate_files, deepcopy(only(
        entry for entry in duplicate_files if entry["bundle_path"] == "model.md"
      )))
      duplicate_error = model_source_captured_error(
        () -> ModelSource.canonical_bundle_sha256(duplicate_files),
      )
      @test duplicate_error isa ErrorException
      duplicate_message = sprint(showerror, duplicate_error)
      @test occursin("The same model file was included twice: model.md.", duplicate_message)
      @test occursin("Remove the duplicate reference and try again.", duplicate_message)
    end
  end
end

@testset "model snapshot source failures leave no partial bundle" begin
  mktempdir() do repository_root
    populate_model_source_test_contract(repository_root)
    mktempdir() do external_root
      missing_model = joinpath(external_root, "missing.md")
      write(
        missing_model,
        "`$(model_source_test_contract_path("lattices", "test", "missing.md"))`\n",
      )
      missing_source = ModelSource.resolve_model_source(
        repository_root;
        kind = "external",
        external_path = missing_model,
      )
      missing_path =
        "lattice_numerics/work/missing/ed/missing/inputs/model/model.md"
      missing_error = model_source_captured_error(
        () -> ModelSource.snapshot_model_source(
          repository_root,
          missing_source,
          missing_path,
        ),
      )
      @test missing_error isa ErrorException
      missing_message = sprint(showerror, missing_error)
      @test occursin("points to a file that does not exist", missing_message)
      @test occursin(
        model_source_test_contract_path("lattices", "test", "missing.md"),
        missing_message,
      )
      @test occursin("Check the path in model.md.", missing_message)
      @test !ispath(dirname(joinpath(repository_root, split(missing_path, '/')...)))

      traversal_bytes = collect(codeunits(
        "`$(model_source_test_contract_path("lattices", "test", "..", "private.md"))`\n",
      ))
      @test_throws ErrorException ModelSource.discover_contract_dependencies(
        traversal_bytes,
      )
      for false_reference in (
        "../$(model_source_test_contract_path("lattices", "test", "lattice.md"))",
        "..\\$(model_source_test_contract_path("lattices", "test", "lattice.md"))",
        "prefix$(model_source_test_contract_path("lattices", "test", "lattice.md"))",
        "$(model_source_test_contract_path("lattices", "test", "lattice.md")).bak",
        "$(model_source_test_contract_path("lattices", "test", "lattice.md"))/extra",
      )
        @test isempty(ModelSource.discover_contract_dependencies(
          collect(codeunits("`$(false_reference)`\n")),
        ))
      end

      safe_model = joinpath(external_root, "safe.md")
      write(safe_model, "# Safe model\n")
      safe_source = ModelSource.resolve_model_source(
        repository_root;
        kind = "external",
        external_path = safe_model,
      )
      escaped_work = joinpath(external_root, "escaped-work")
      mkpath(escaped_work)
      numerics_root = joinpath(repository_root, MODEL_SOURCE_TEST_NUMERICS_ROOT)
      mkpath(numerics_root)
      symlink(escaped_work, joinpath(numerics_root, "work"))
      @test_throws ErrorException ModelSource.snapshot_model_source(
        repository_root,
        safe_source,
        "lattice_numerics/work/escape/ed/escape/inputs/model/model.md",
      )
      @test isempty(readdir(escaped_work))

      invalid_model = joinpath(external_root, "invalid-structure.md")
      write(
        invalid_model,
        replace(
          model_source_test_document(),
          "## Hamiltonian Metadata\n\n" => "";
          count = 1,
        ),
      )
      invalid_source = ModelSource.resolve_model_source(
        repository_root;
        kind = "external",
        external_path = invalid_model,
      )
      invalid_path =
        "lattice_numerics/work/invalid/ed/invalid/inputs/model/model.md"
      invalid_error = model_source_captured_error(
        () -> ModelSource.snapshot_model_source(
          repository_root,
          invalid_source,
          invalid_path,
        ),
      )
      @test invalid_error isa ErrorException
      invalid_message = sprint(showerror, invalid_error)
      @test occursin("The model description could not be used.", invalid_message)
      @test occursin("Missing section: Hamiltonian Metadata.", invalid_message)
      @test !occursin(';', invalid_message)
      @test !ispath(dirname(joinpath(
        repository_root,
        split(invalid_path, '/')...,
      )))

      outside_file = joinpath(external_root, "outside-contract.md")
      write(outside_file, "# Outside\n")
      escaping_link = joinpath(
        repository_root,
        MODEL_SOURCE_TEST_CONTRACT_ROOT,
        "escaping.md",
      )
      symlink(outside_file, escaping_link)
      symlink_model = joinpath(external_root, "symlink.md")
      write(
        symlink_model,
        "`$(model_source_test_contract_path("escaping.md"))`\n",
      )
      symlink_source = ModelSource.resolve_model_source(
        repository_root;
        kind = "external",
        external_path = symlink_model,
      )
      @test_throws ErrorException ModelSource.snapshot_model_source(
        repository_root,
        symlink_source,
        "lattice_numerics/work/symlink/ed/symlink/inputs/model/model.md",
      )
    end
  end
end

@testset "model snapshot artifact bundle semantics" begin
  mktempdir() do repository_root
    populate_model_source_test_contract(repository_root)
    mktempdir() do external_root
      external_path = joinpath(external_root, "model.md")
      write(external_path, model_source_test_document())
      source = ModelSource.resolve_model_source(
        repository_root;
        kind = "external",
        external_path = external_path,
        opaque_source_id = "artifact-model",
      )
      snapshot = ModelSource.snapshot_model_source(
        repository_root,
        source,
        "lattice_numerics/work/artifact-model/ed/artifact/inputs/model/model.md",
      )
      data = deepcopy(snapshot)
      data["validation_status"] = "PASS"
      artifact = model_snapshot_test_artifact(data, snapshot["bundle_sha256"])
      @test validate_model_snapshot_bundle!(
        artifact;
        repository_root = repository_root,
      )

      wrong_identity = deepcopy(artifact)
      wrong_identity["model_snapshot_sha256"] = ZERO_HASH
      @test_throws ErrorException validate_model_snapshot_bundle!(
        wrong_identity;
        repository_root = repository_root,
      )

      wrong_manifest = deepcopy(artifact)
      wrong_manifest["data"]["bundle_sha256"] = ZERO_HASH
      @test_throws ErrorException validate_model_snapshot_bundle!(
        wrong_manifest;
        repository_root = repository_root,
      )

      wrong_primary = deepcopy(artifact)
      wrong_primary["data"]["normalized_sha256"] = ZERO_HASH
      @test_throws ErrorException validate_model_snapshot_bundle!(
        wrong_primary;
        repository_root = repository_root,
      )

      incomplete_manifest = deepcopy(artifact)
      filter!(
        entry -> entry["bundle_path"] == "model.md" ||
          !endswith(String(entry["bundle_path"]), "/symmetries.md"),
        incomplete_manifest["data"]["snapshot_files"],
      )
      incomplete_hash = ModelSource.canonical_bundle_sha256(
        incomplete_manifest["data"]["snapshot_files"],
      )
      incomplete_manifest["data"]["bundle_sha256"] = incomplete_hash
      incomplete_manifest["model_snapshot_sha256"] = incomplete_hash
      @test_throws ErrorException validate_model_snapshot_bundle!(
        incomplete_manifest;
        repository_root = repository_root,
      )

      duplicate_path = deepcopy(artifact)
      push!(
        duplicate_path["data"]["snapshot_files"],
        deepcopy(only(
          entry for entry in duplicate_path["data"]["snapshot_files"]
          if entry["bundle_path"] == "model.md"
        )),
      )
      @test_throws ErrorException validate_model_snapshot_bundle!(
        duplicate_path;
        repository_root = repository_root,
      )

      model_path = joinpath(
        repository_root,
        split(artifact["data"]["snapshot_path"], '/')...,
      )
      original_model_bytes = read(model_path)
      invalid_model_bytes = collect(codeunits(replace(
        String(original_model_bytes),
        "## Hamiltonian Metadata\n\n" => "";
        count = 1,
      )))
      invalid_contract = deepcopy(artifact)
      model_entry = only(
        entry for entry in invalid_contract["data"]["snapshot_files"]
        if entry["bundle_path"] == "model.md"
      )
      model_entry["sha256"] = bytes2hex(sha256(invalid_model_bytes))
      invalid_contract["data"]["normalized_sha256"] = model_entry["sha256"]
      invalid_bundle_hash = ModelSource.canonical_bundle_sha256(
        invalid_contract["data"]["snapshot_files"],
      )
      invalid_contract["data"]["bundle_sha256"] = invalid_bundle_hash
      invalid_contract["model_snapshot_sha256"] = invalid_bundle_hash
      write(model_path, invalid_model_bytes)
      try
        @test_throws ErrorException validate_model_snapshot_bundle!(
          invalid_contract;
          repository_root = repository_root,
        )
      finally
        write(model_path, original_model_bytes)
      end

      dependency_entry = only(
        entry for entry in artifact["data"]["snapshot_files"]
        if entry["bundle_path"] ==
           model_source_test_contract_path("lattices", "test", "lattice.md")
      )
      dependency_path = joinpath(
        repository_root,
        split(dirname(artifact["data"]["snapshot_path"]), '/')...,
        split(dependency_entry["bundle_path"], '/')...,
      )
      displaced_dependency = dependency_path * ".missing"
      mv(dependency_path, displaced_dependency)
      try
        @test_throws ErrorException validate_model_snapshot_bundle!(
          artifact;
          repository_root = repository_root,
        )
      finally
        mv(displaced_dependency, dependency_path)
      end

      write(dependency_path, "# Tampered snapshot\n")
      @test_throws ErrorException validate_model_snapshot_bundle!(
        artifact;
        repository_root = repository_root,
      )
    end
  end
end
