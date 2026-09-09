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
    section_name = replace(heading, r"^##\s+" => "")
    count(==(heading), headings) > 0 ||
      push!(issues, "Missing section: $(section_name).")
    count(==(heading), headings) <= 1 ||
      push!(
        issues,
        "The section \"$(section_name)\" appears more than once. " *
        "Keep it only once.",
      )
  end
  for heading in headings
    section_name = replace(heading, r"^##\s+" => "")
    heading in REQUIRED_MODEL_HEADINGS ||
      push!(
        issues,
        "Unexpected section: $(section_name). Remove it or rename it to a " *
        "required section.",
      )
  end
  headings == REQUIRED_MODEL_HEADINGS || push!(
    issues,
    "The model sections are not in the required order. " *
    "Reorder them to match MODEL_SPEC.md.",
  )

  contract_references = contract_markdown_references(content)
  for contract_reference in contract_references
    contract_reference in known_files ||
      push!(
        issues,
        "The model description points to a definition file that does not exist: " *
        "$(contract_reference). Check the path in model.md.",
      )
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
    "The model description must point to exactly one lattice-definition file. " *
    "Found $(length(lattice_references)).",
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
      push!(
        issues,
        "The model description does not point to the symmetry-definition file " *
        "for the selected lattice: $(expected_symmetry). Check the path in model.md.",
      )
    length(symmetry_references) == 1 || push!(
      issues,
      "The model description must point to exactly one symmetry-definition file. " *
      "Found $(length(symmetry_references)).",
    )
  end

  local_space_references = filter(
    reference -> startswith(reference, "lattice_contract/local_hilbert_spaces/") &&
                 basename(reference) != "INDEX.md",
    contract_references,
  )
  isempty(local_space_references) && push!(
    issues,
    "The model description must point to at least one local-state definition file.",
  )
  return issues
end

end
