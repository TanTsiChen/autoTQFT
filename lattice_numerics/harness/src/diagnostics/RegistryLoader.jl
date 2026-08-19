module RegistryLoader

using TOML

export find_repository_root, load_harness_registries

function find_repository_root(start = @__DIR__)
  git = Sys.which("git")
  git === nothing && error("Git is required to locate the repository root.")
  root = try
    strip(read(pipeline(`$git -C $start rev-parse --show-toplevel`, stderr = devnull), String))
  catch
    error("Unable to locate the Git repository root.")
  end
  isdir(joinpath(root, "lattice_numerics")) ||
    error("Repository root does not contain lattice_numerics.")
  return root
end

function registry_path(root, relative)
  path = normpath(joinpath(root, split(String(relative), '/')...))
  rel = relpath(path, root)
  (rel == ".." || startswith(rel, "../")) && error("Registry path escapes the repository.")
  isfile(path) || error("Registry file is missing: $(relative)")
  return path
end

function index_by(entries, key, label)
  result = Dict{String, Any}()
  for entry in entries
    entry isa AbstractDict || error("$(label) entry is not an object.")
    haskey(entry, key) || error("$(label) entry lacks $(key).")
    id = String(entry[key])
    haskey(result, id) && error("Duplicate $(label) ID: $(id)")
    result[id] = entry
  end
  return result
end

function load_harness_registries(
  root = find_repository_root();
  criterion_registry = "lattice_numerics/library/common/diagnostics/criterion_registry_v2.toml",
  claim_registry = "lattice_numerics/library/common/diagnostics/claim_registry_v2.toml",
  policy_registry = "lattice_numerics/library/common/conventions/numerical-policies.toml",
)
  criterion_doc = TOML.parsefile(registry_path(root, criterion_registry))
  claim_doc = TOML.parsefile(registry_path(root, claim_registry))
  policy_doc = TOML.parsefile(registry_path(root, policy_registry))
  criteria = index_by(get(criterion_doc, "criteria", Any[]), "criterion_id", "criterion")
  claims = index_by(get(claim_doc, "claims", Any[]), "claim_id", "claim")
  policies = Dict{String, Any}(
    String(key) => value for (key, value) in get(policy_doc, "policies", Dict{String, Any}())
  )
  suite_metadata = get(criterion_doc, "suites", Any[])
  suite_entries = Any[]
  for metadata in suite_metadata
    suite_path = String(metadata["path"])
    suite_document = TOML.parsefile(registry_path(root, suite_path))
    String(suite_document["suite_id"]) == String(metadata["suite_id"]) ||
      error("Suite metadata and contract IDs differ for $(metadata["suite_id"]).")
    merged = Dict{String, Any}(String(key) => value for (key, value) in metadata)
    for (key, value) in suite_document
      merged[String(key)] = value
    end
    merged["path"] = suite_path
    merged["criterion_ids"] = String[
      entry isa AbstractDict ? String(entry["criterion_id"]) : String(entry)
      for entry in get(suite_document, "criteria", Any[])
    ]
    push!(suite_entries, merged)
  end
  suites = index_by(suite_entries, "suite_id", "suite")
  return (
    root = root,
    criterion_document = criterion_doc,
    claim_document = claim_doc,
    policy_document = policy_doc,
    criteria_by_id = criteria,
    claims_by_id = claims,
    policies_by_id = policies,
    suites_by_id = suites,
  )
end

end
