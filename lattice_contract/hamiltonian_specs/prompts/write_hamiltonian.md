# Prompt: Write a Complete Hamiltonian Specification

**Audience:** agents and people authoring Hamiltonian Markdown files

**Status:** active

**Purpose:** require a fail-closed output path and a complete specification at
that exact path

Use this prompt with a model description and exactly one output-path input of
the form

```text
OUTPUT_PATH=<repository-relative path ending in .md>
```

## Mandatory fail-closed path gate

Before reading model conventions or writing any file:

1. Locate the Git repository root and read every applicable repository agent
   instruction.
2. Require exactly one nonempty `OUTPUT_PATH` value. If it is missing, empty,
   or supplied more than once, even with duplicate values, stop and report the
   error.
3. Treat the value as a literal path, not a shell expression. Do not expand
   `~`, environment variables, command substitutions, or glob characters.
4. Reject an absolute path, including a POSIX path beginning with `/`, a
   Windows drive-qualified path, a UNC path, or a URI.
5. Reject a path containing a `..` component. Resolve existing symlinks and
   the nearest existing parent, and reject the path if the resolved target can
   lie outside the repository root.
6. Require the literal filename to end in lowercase `.md`. Reject a directory
   path and every other suffix.

If any check fails, create or modify nothing. Report the rejected value and
the failed rule. Never guess a default output directory, repair the path
silently, or substitute another filename.

After validation, write the Hamiltonian specification to exactly
`OUTPUT_PATH`. All other writes are forbidden except complete, in-scope shared
lattice or local-space definitions that are demonstrably missing and must be
added before the output can cite them.

## Required source reading

Read, in this order:

1. `lattice_contract/README.md`;
2. `lattice_contract/hamiltonian_specs/STANDARD.md`;
3. `lattice_contract/hamiltonian_specs/TEMPLATE.md`;
4. `lattice_contract/lattices/INDEX.md`;
5. the selected lattice's `lattice.md` and `symmetries.md`;
6. `lattice_contract/local_hilbert_spaces/INDEX.md`;
7. every selected local Hilbert-space definition.

Do not infer a definition from a familiar model name. If the requested
lattice, named support, local space, or local operator is missing, first add a
complete definition under the appropriate `lattice_contract/` library folder
and add its index entry. Re-read and cite that definition only after it
exists. If repository instructions do not authorize the necessary definition
write, stop without producing a falsely complete Hamiltonian and report the
blocker.

## Authoring task

Fill every section of `TEMPLATE.md` and remove all placeholders and drafting
instructions. The result must be English Markdown and must include:

- a stable Hamiltonian ID, title, description, status, and revision;
- repository-relative citations to one lattice definition, its symmetry file,
  and every local-space definition;
- `Lx`, `Ly`, canonical `(i,j,alpha)` labels, the representative finite
  domain, basis labels, and any size restrictions;
- every named support class used by the Hamiltonian;
- an exact assignment of local spaces to sites and the ordered local basis;
- every operator symbol, normalization, adjoint, and relevant algebra;
- every parameter's domain, units, constraints, and uniformity rule;
- all coordinate boundary identifications;
- the transformation across each independent boundary of every affected
  operator generator and adjoint, including induced number-operator rules and
  corner consistency;
- the full Hamiltonian and a separate definition for every term;
- each term's coefficient, exact anchor/displacement domain, operator order,
  directed/undirected status, reverse-support rule, exact counting rule,
  Hermitian-conjugate rule, and orientation or phase convention;
- a term-by-term Hermiticity demonstration;
- every geometric candidate from the lattice symmetry file and every internal
  candidate from the local-space files;
- one candidate-by-candidate classification using only `PRESERVED`, `BROKEN`,
  `CONDITIONAL`, `NOT_AVAILABLE`, or `UNRESOLVED`, with an invariance reason,
  exact condition, or named breaking term;
- the full exact symmetry set established at the declared parameters;
- a pairwise commuting, nonredundant sectorization subset, with its
  commutation and maximum/maximal status justified;
- a convention summary; and
- `None.` for Hamiltonian-defining missing or unresolved items before the
  status may be `complete`; a precisely scoped `UNRESOLVED` symmetry row may
  remain when it does not make `H` ambiguous and its reason is listed.

For an ordinary bosonic local space, distinguish the exact
infinite-dimensional space from any explicitly optional finite occupation
representation cutoff. Do not relabel a cutoff as part of the exact model.

## Prohibited shortcuts

Do not use "nearest neighbour," "standard convention," "usual sign," or
similar shorthand in place of a cited definition. Do not use `+ h.c.` until
the directed monomial, exact domain, product order, and once-only adjoint rule
have been stated. Do not leave implicit a factor of `1/2`, bond
deduplication, periodic wrap, Pauli-versus-spin normalization, fermion order,
component order, arrow orientation, boundary phase, or symmetry assumption.

Do not add a solver, numerical method, execution setting, resource estimate,
benchmark, expected phase, or topological-order conclusion.

## Final validation

Before finishing:

1. Confirm that the only output Hamiltonian file is exactly `OUTPUT_PATH` and
   that every additional shared-definition write, if any, was necessary and
   authorized.
2. Resolve every repository-relative citation and Markdown link.
3. Check that every operator, coefficient, support, displacement, and boundary
   action used by `H` is defined.
4. Check that each support is counted exactly as claimed, including after
   finite-quotient reduction.
5. Check every adjoint and every candidate-symmetry row term by term.
6. Check that all proposed simultaneous sector labels commute and are
   independent, or explicitly mark redundancy.
7. Check that no placeholder, missing Hamiltonian definition, forbidden
   shorthand, non-English prose, or excluded numerical/physical conclusion
   remains.

If any validation fails, do not label the document `complete`. Repair the
definition within the authorized scope or stop and report the exact blocker.
