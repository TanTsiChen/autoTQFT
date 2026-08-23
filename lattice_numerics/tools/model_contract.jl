module ModelContractValidation

export REQUIRED_MODEL_HEADINGS,
  contract_markdown_references,
  model_contract_issues

const CONTRACT_REFERENCE_PATTERN =
  r"(?<![A-Za-z0-9_./\\-])lattice_contract/[A-Za-z0-9_./-]+\.md(?![A-Za-z0-9_./\\-])"

const REQUIRED_MODEL_HEADINGS = [
  "## Hamiltonian Metadata",
  "## Lattice Reference",
  "## Finite Geometry and Site Labels",
  "## Local Hilbert Space",
  "## Parameters",
  "## Boundary Conditions",
  "## Hamiltonian",
  "## Hermiticity",
  "## Candidate Symmetries",
  "## Preserved, Broken, and Conditional Symmetries",
  "## Full Exact Symmetry Set",
  "## Maximum Commuting Set for Numerical Sectorization",
  "## Convention Summary",
  "## Missing or Unresolved Definitions",
  "## Optional candidate topological orders",
  "## Optional benchmark entry points",
  "## Model-level validation invariants",
]

function model_headings(content)
  return [
    strip(line) for line in eachline(IOBuffer(content))
    if startswith(strip(line), "## ")
  ]
end

function contract_markdown_references(content)
  return sort!(unique(
    match.match for match in eachmatch(CONTRACT_REFERENCE_PATTERN, content)
  ))
end

function model_contract_issues(content, known_files)
  issues = String[]
  headings = model_headings(content)
  for heading in REQUIRED_MODEL_HEADINGS
    count(==(heading), headings) > 0 ||
      push!(issues, "missing model heading: $(heading)")
    count(==(heading), headings) <= 1 ||
      push!(issues, "repeated model heading: $(heading)")
  end
  for heading in headings
    heading in REQUIRED_MODEL_HEADINGS ||
      push!(issues, "unexpected model heading: $(heading)")
  end
  headings == REQUIRED_MODEL_HEADINGS || push!(
    issues,
    "model headings must appear exactly once in the required order",
  )

  contract_references = contract_markdown_references(content)
  for contract_reference in contract_references
    contract_reference in known_files ||
      push!(issues, "missing contract reference: $(contract_reference)")
  end

  lattice_references = filter(
    reference -> occursin(
      r"^lattice_contract/lattices/[^/]+/lattice\.md$",
      reference,
    ),
    contract_references,
  )
  length(lattice_references) == 1 || push!(
    issues,
    "must cite exactly one lattice_contract lattice.md; found $(length(lattice_references))",
  )

  symmetry_references = filter(
    reference -> occursin(
      r"^lattice_contract/lattices/[^/]+/symmetries\.md$",
      reference,
    ),
    contract_references,
  )
  if length(lattice_references) == 1
    lattice_directory = dirname(only(lattice_references))
    expected_symmetry = replace(joinpath(lattice_directory, "symmetries.md"), '\\' => '/')
    expected_symmetry in symmetry_references ||
      push!(issues, "must cite matching contract symmetry file: $(expected_symmetry)")
    length(symmetry_references) == 1 || push!(
      issues,
      "must cite exactly one lattice symmetry definition; found $(length(symmetry_references))",
    )
  end

  local_space_references = filter(
    reference -> startswith(reference, "lattice_contract/local_hilbert_spaces/") &&
                 basename(reference) != "INDEX.md",
    contract_references,
  )
  isempty(local_space_references) && push!(
    issues,
    "must cite at least one concrete lattice_contract local Hilbert space",
  )
  return issues
end

end
