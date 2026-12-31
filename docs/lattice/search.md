# Lattice model search

[autoTQFT](../../README.md) · [Contents](../README.md) · [Lattice research](../LATTICE_MODELS.md)

A search begins with a target theory and a research question. Which interactions could produce the required anyon statistics? Could a known construction work with simpler local degrees of freedom? The brief can also specify constraints on symmetry, interaction range or geometry.

[Research workflow](#research-workflow) · [Prepare a proposal](#prepare-a-proposal) · [Comparison and feedback](#comparison-and-feedback) · [Worked example](#the-fibonacci-bilayer)

## Research workflow

<p align="center">
  <a href="../assets/model-search.svg"><img src="../assets/model-search.svg" width="708" alt="A numerical study receives a Hamiltonian and physical constraints. The proposer and the comparison agent also have the target. Both reports inform the next proposal."></a>
</p>

### Lattice model proposer

The `lattice-proposal` agent reads the brief and the available category data, predictions and prior work through `describe` and `category_data`. The default research preference, `neutral`, leaves the choice between microscopic models and exact constructions open. A brief can favour either with `microscopic` or `exact`.

Before investing in a calculation, the proposer compares its idea with the closest known Hamiltonians. It examines local spaces, interactions, geometry and possible equivalences. An analytical argument, a reusable method or a counterexample can answer the question at this stage.

For a numerical candidate, the proposer writes the source formula, the [machine-readable Hamiltonian](contract.md), the physical conditions and notes on how the terms are assembled. The `check` tool inspects the model definition. `propose` records the candidate and, for a revision, identifies its predecessor. The proposer then selects an action with `decide`.

| Action | What happens next |
| --- | --- |
| `research` | Continue investigating a question using the findings so far. |
| `check` | Send selected material and a specific question to an independent reviewer. |
| `study` | Select a valid candidate for [numerical investigation](../NUMERICAL_SIMULATIONS.md). Specify the physical question and any essential constraints. |
| `stop` | Pause the investigation, abandon a candidate or complete the research episode, recording the reason. |

The independent review can concern a physical argument or a derivation as well as a model. It is distinct from the mechanical check of the input files.

[Proposer instructions](../../.agents/skills/program-lattice-proposal/SKILL.md) · [Available tools and arguments](../../prototype/autotqft/realization/lattice_program.py)

## Prepare a proposal

For the category-based workflow, the [task preparer](../../prototype/autotqft/realization/lattice_task.py) takes a retained, verified category and a brief. A TQFT interpretation is optional. Supply other target predictions in the brief or as reference material when needed.

After [verifying the semion category](../../examples/semion/README.md#verify-and-interpret-the-data), use the same shell and the `example` directory created there.

```sh
printf '%s\n' 'Investigate short-range spin Hamiltonians for the supplied semion theory. Explain the mechanism and identify a testable question.' > "$example/brief.md"
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.lattice_task \
  --category-root "$example/category" --brief "$example/brief.md" \
  --output "$example/proposal"
```

The output directory contains the input for one proposer session. [Launch the proposer](../guides/model-search.md#preparing-and-launching-a-proposal) with `--lattice-task "$example/proposal"`. The [research host](../../prototype/autotqft/realization/research_host.py) coordinates subsequent decisions, independent checks and studies.

If a Hamiltonian and its physical constraints are already available, [start a numerical session directly](../guides/numerical-research.md#ordinary-file-numerical-research). This path needs no category or interpretation.

## Comparison and feedback

A `study` decision leads to [two separate research sessions](../guides/numerical-research/proposals.md). The numerical agent investigates the physical question without the target predictions. It reports observations, their interpretation and uncertainty. The comparison agent then reads that assessment alongside the target and any competing explanations.

The comparison considers which predictions are testable at the measured sizes, boundary conditions and symmetry sectors. Several theories can have the same ground-state degeneracy. Modular data can help distinguish them if the calculation resolves the relevant subspace. The proposer receives both reports and decides whether to change the interaction, ask for a different calculation or conclude the study.

## The Fibonacci bilayer

The proposer investigated whether a spin bilayer could realize chiral Fibonacci order. The [two spin layers](../assets/spin-layers.png) supply an anti-semion and a semion whose composite is bosonic. Condensing the composite would leave Fibonacci order. This proposed mechanism fixes the role of each layer but leaves the **interlayer interaction** undetermined.

<p align="center">
  <a href="../assets/interlayer-couplings.png"><img src="../assets/interlayer-couplings.png" width="800" alt="The search for a Fibonacci spin bilayer alternates between proposing couplings and testing candidate models."></a>
</p>

In the **plaquette exchange** interaction, each upper spin couples equally to all four spins on the opposite plaquette. Dark lines highlight the partners of one upper spin.

[How the numerical findings changed the proposed couplings](../agents/workflow.md#from-a-target-to-a-lattice-model) · [What the full Hamiltonian showed](../RESEARCH_HIGHLIGHTS.md#chiral-fibonacci-order-in-a-spin-bilayer)
