# Lattice Hamiltonian Contract

**Audience:** authors and consumers of lattice Hamiltonian specifications

**Status:** active

**Purpose:** provide a standalone, explicit vocabulary for lattice geometry,
local Hilbert spaces, and Hamiltonian definitions

## Scope

`lattice_contract/` is a documentation-only specification library. It gives
authors a common language for describing a lattice Hamiltonian without relying
on a drawing, a model nickname, or an unstated convention. It contains no
solver, executable registry, numerical-method settings, benchmark data, or
claim about a model's phase.

The module has three independent content layers:

1. [`lattices/`](lattices/INDEX.md) defines geometry, named support classes,
   and geometric candidate symmetries.
2. [`local_hilbert_spaces/`](local_hilbert_spaces/INDEX.md) defines ordered
   local bases, operators, algebras, charges, and internal-symmetry candidates.
3. [`hamiltonian_specs/`](hamiltonian_specs/STANDARD.md) defines the required
   format for a complete Hamiltonian Markdown document.

The module does not depend on another repository directory. A consumer may
cite these documents, but that citation does not give this module control over
the consumer and does not create a cross-module registry.

## Completeness rule

> A Hamiltonian specification is complete only when every lattice object,
> local operator, boundary identification, summation domain, coefficient, and
> preserved symmetry is defined without relying on an unstated convention.

A familiar name is never a substitute for a definition. In particular,
"square lattice", "nearest neighbour", "periodic boundary conditions",
"spin operator", and "usual phase convention" remain ambiguous until the
document cites and specializes the corresponding definitions.

## Canonical references

All references are repository-relative paths.

### Referencing a lattice

Select one entry from [`lattices/INDEX.md`](lattices/INDEX.md) and cite both:

```text
lattice_contract/lattices/<lattice-id>/lattice.md
lattice_contract/lattices/<lattice-id>/symmetries.md
```

The Hamiltonian document must use the selected file's canonical site label

\[
s=(i,j,\alpha),
\qquad
\mathbf r(i,j,\alpha)
=i\mathbf a_1+j\mathbf a_2+\boldsymbol\tau_\alpha,
\]

and must name every bond, plaquette, or other support class it sums over. A
geometric symmetry listed by the lattice is only a candidate. It becomes a
Hamiltonian symmetry only after finite-size, boundary, local-space, and
term-by-term invariance checks.

### Referencing a local Hilbert space

Select one or more entries from
[`local_hilbert_spaces/INDEX.md`](local_hilbert_spaces/INDEX.md) and cite each
definition by repository-relative path. State exactly which sites or basis
labels receive each local space. Operator symbols, basis order, component
order, statistics, and normalization are inherited from the cited file and
must not be silently redefined.

For an ordinary bosonic space, the cited definition is infinite-dimensional.
If a downstream representation uses a finite occupation cutoff, the
Hamiltonian specification must declare that representation choice separately;
the cutoff does not change the exact local-space definition.

### Writing a Hamiltonian specification

1. Read [`hamiltonian_specs/STANDARD.md`](hamiltonian_specs/STANDARD.md).
2. Fill [`hamiltonian_specs/TEMPLATE.md`](hamiltonian_specs/TEMPLATE.md).
3. Cite the selected lattice, symmetry, and local-space documents.
4. Define the finite quotient and the action of every boundary identification
   on all affected operator generators.
5. Define every parameter and every Hamiltonian term, including the exact
   support domain, orientation, product order, counting, and adjoint rule.
6. Classify all checked symmetry candidates and distinguish the full exact
   symmetry set from a mutually commuting subset usable for sectorization.

The reusable authoring prompt is
[`hamiltonian_specs/prompts/write_hamiltonian.md`](hamiltonian_specs/prompts/write_hamiltonian.md).
It requires an explicit repository-relative `OUTPUT_PATH` ending in `.md`; no
default output location is inferred.

The documents under [`hamiltonian_specs/examples/`](hamiltonian_specs/examples/)
illustrate the format. They are explanatory specifications, not built-in
numerical models or benchmark expectations.

## Extending the library

### Adding a lattice

1. Create `lattices/<new-id>/lattice.md` and `symmetries.md`.
2. Define exact primitive vectors, basis positions, site labels, named support
   classes, finite-size conventions, and convention-sensitive orientations.
3. Give every candidate symmetry an explicit action on `(i,j,alpha)` and real
   space, its order, its chosen origin, and its finite-boundary applicability.
4. Add the new entry to `lattices/INDEX.md`.

The new files describe geometry only. They must not contain a Hamiltonian,
coupling value, numerical method, benchmark, or expected phase.

### Adding a local Hilbert space

1. Create one definition under the appropriate
   `local_hilbert_spaces/` subject folder.
2. Define the ordered basis, dimension, statistics, every permitted operator,
   its action or matrix, the full algebra, adjoints, charges, and candidate
   internal symmetries.
3. Add the new entry to `local_hilbert_spaces/INDEX.md`.

The new file describes a local space only. It must not define a lattice or a
Hamiltonian.

### Adding a Hamiltonian document

Write one Markdown file at the caller-selected repository-relative path. If a
needed lattice or local space is absent, define and index it first. Do not
invent a private convention inside the Hamiltonian and give it the name of an
existing library entry.

## Interpretation boundary

These documents make a Hamiltonian unambiguous; they do not prove that a
Hamiltonian has a given symmetry, phase, gap, or topological order. Such claims
require evidence outside this standalone definition module.
