module SchemaCompatibility

using SHA
using TOML

export validate_schema_locks, schema_family

const LOCKED_SCHEMA_IDS = Set([
  "criterion-record-v1", "observable-diagnostic-v1", "claim-ledger-v1",
  "comprehensive-topology-report-v1", "report-rendering-receipt-v1",
  "criterion-record-v2", "observable-diagnostic-v2", "claim-ledger-v2",
  "comprehensive-topology-report-v2", "report-rendering-receipt-v2",
  "ed-size-campaign-v2", "boundary-twist-flow-v2", "mes-basis-v2", "modular-s-v2",
  "benchmark-eligibility-receipt-v1", "diagnostic-export-manifest-v1",
  "modular-data-series-v1", "numerical-validation-summary-v1",
  "numerical-summary-rendering-receipt-v1",
  "low-energy-manifold-candidates-v1",
  "fusion-rules-v1",
])

function schema_family(value)
  version = value isa AbstractDict ? String(get(value, "schema_version", "")) : String(value)
  endswith(version, "-v1") && return "v1"
  endswith(version, "-v2") && return "v2"
  return "unknown"
end

function file_sha256(path)
  return open(path, "r") do io
    bytes2hex(sha256(io))
  end
end

function lock_entries(document)
  for key in ("locks", "schemas", "schema_locks")
    haskey(document, key) && return document[key]
  end
  return Any[]
end

function validate_schema_locks(repository_root, lock_path = "lattice_numerics/library/common/artifacts/schema-locks.toml")
  full_lock_path = joinpath(repository_root, split(lock_path, '/')...)
  isfile(full_lock_path) || error("Schema lock file is missing.")
  document = TOML.parsefile(full_lock_path)
  String(get(document, "schema_version", "")) == "diagnostic-schema-locks-v1" ||
    error("Unsupported schema-lock format.")
  entries = lock_entries(document)
  isempty(entries) && error("Schema lock file contains no locks.")
  seen = Set{String}()
  results = Any[]
  for entry in entries
    id = String(get(entry, "schema_id", get(entry, "id", get(entry, "type", ""))))
    isempty(id) && error("Schema lock lacks an ID.")
    id in seen && error("Duplicate schema lock: $(id)")
    push!(seen, id)
    relative = String(get(entry, "path", get(entry, "schema", "")))
    startswith(relative, "lattice_numerics/") || error("Schema lock path is not repository-relative.")
    path = joinpath(repository_root, split(relative, '/')...)
    isfile(path) || error("Locked schema is missing: $(relative)")
    actual = file_sha256(path)
    expected = String(get(entry, "sha256", ""))
    actual == expected || error("Schema lock mismatch for $(id).")
    push!(results, Dict("schema_id" => id, "path" => relative, "sha256" => actual))
  end
  seen == LOCKED_SCHEMA_IDS || begin
    missing = sort!(collect(setdiff(LOCKED_SCHEMA_IDS, seen)))
    extra = sort!(collect(setdiff(seen, LOCKED_SCHEMA_IDS)))
    error("Schema-lock set differs from the required set; missing=$(missing), extra=$(extra).")
  end
  renderer = get(document, "legacy_renderer", nothing)
  renderer isa AbstractDict || error("Schema locks omit the frozen v1 renderer identity.")
  renderer_path = String(get(renderer, "source_path", ""))
  source = joinpath(repository_root, split(renderer_path, '/')...)
  isfile(source) || error("Frozen v1 renderer source is missing.")
  file_sha256(source) == String(get(renderer, "source_sha256", "")) ||
    error("Frozen v1 renderer source hash changed.")
  return results
end

end
