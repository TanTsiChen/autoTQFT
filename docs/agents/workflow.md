# Research workflow

[autoTQFT](../../README.md) · [Contents](../README.md) · [Agentic framework](../SCIENCE_OVERVIEW.md)

An agent can learn from a violated equation or from a measurement that admits several explanations. The two studies below trace how these different kinds of feedback shaped the next calculation. Researchers set the initial goals and redirected the studies at key points.

[Rank-six fusion rules](#from-fusion-rules-to-a-category) · [Fibonacci bilayer](#from-a-target-to-a-lattice-model) · [A Hamiltonian without a target](#from-a-hamiltonian-to-observables)

<p align="center">
  <a href="../assets/research-questions.svg"><img src="../assets/research-questions.svg" width="678" alt="Three starting points for a study and the corresponding scientific questions."></a>
</p>

The numerical study in the last row can run on its own. In a model search, it takes place between the proposal and the comparison in the middle row.

## From fusion rules to a category

An open-ended search led the category agent to [fusion rules proposed by Meng and Yu](https://arxiv.org/abs/2608.06064). The rules *R*′(4) specify six simple objects. Could the agent construct the 19,257 entries of the associativity matrices so that every [pentagon equation](../category/anyon-theory.md#the-pentagon-equation) holds?

**Use the group structure.** Four invertible simple objects form the group ℤ₂ × ℤ₂ under fusion. Fusing by any of them permutes the two remaining simple objects. This let the agent organize the equations by the number of non-invertible inputs among the four simple objects being fused. Starting with the equations for at most one non-invertible input, the agent allowed one more at each step. The resulting subsystem remained closed, and earlier solutions supplied coefficients for the new equations.

| Non-invertible inputs | How the search changed |
| :---: | --- |
| At most one | The scalar equations left three signs undetermined, giving eight possibilities. |
| Two | The agent tried matrices that permute channels up to phases. For the chosen permutations only four sign assignments survived. |
| Three | Linear relations among 17,952 entries reduced the search to two families with 281 independent parameters each. |
| Four | A choice of fusion bases and further equations reduced the remaining problem to 28 complex parameters. |

**Check the proposed solution.** The agent used numerical fitting and high-precision arithmetic to identify candidate algebraic numbers. The reductions depended on a particular choice of matrices. The [exact verifier](../category/verifier.md) checked the complete data against the original axioms and all pentagon equations, independently of that choice. One solution settled the existence question.

**Ask what the category describes.** Researchers next asked about physical applications and quantum computation. The category admits no braiding. The [subsequent construction](../RESEARCH_HIGHLIGHTS.md#topological-orders-and-quantum-computation-by-braiding) used a unitary realization of the same fusion rules, its Drinfeld centre and fermion condensation to obtain two topological orders. The agent found a qutrit encoding common to both. Proving that the braids act universally on a register required an additional argument about operations between qutrits.

[Follow the dated research record](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/category-timeline.md) · [Try a failed verification](../category/verifier.md#worked-example-with-one-wrong-sign)

## From a target to a lattice model

Researchers asked for a microscopic realization of chiral Fibonacci order. The agent identified a possible mechanism. The SU(2)₃ theory factors into Fibonacci and anti-semion theories. An additional semion layer supplies a partner for the anti-semion. Condensing the bosonic pair would leave Fibonacci order. **Which interaction could induce this condensation?**

Early studies of coupled bosonic layers gave no clear evidence for the target. At the researchers’ suggestion, the agent broadened the search to spin models while the bosonic search continued. It selected [spin-3/2](https://arxiv.org/abs/2212.14223) and [spin-1/2](https://arxiv.org/abs/1304.0717) layers on square lattices.

<p align="center">
  <a href="../assets/interlayer-couplings.png"><img src="../assets/interlayer-couplings.png" width="790" alt="Proposed interlayer couplings, numerical assessment and revision in the spin bilayer search."></a>
</p>

**Revise the interaction.** Some trial couplings produced low-lying states that local bond measurements could distinguish. Others barely changed the states of the uncoupled layers. The proposer used both calculations and symmetry arguments to decide which interactions to pursue.

| Observation | Next proposal or calculation |
| --- | --- |
| Spin selection rules made an octupole interaction vanish within the product of the two low-energy subspaces. | Try a mixed chirality term that can connect those states. |
| The lowest singlet retained much less weight in one layer’s low-energy subspace than in the other’s. | Add a second term with the roles of the layers exchanged. |
| Onsite exchange couples all momenta equally. | Couple the total spins on facing plaquettes to suppress exchange between staggered spin components. |
| The plaquette interaction projected onto the parent subspaces gave a pair of low-lying singlets. | Solve the full Hamiltonian, including excitations of the parent layers. |

**Request a more discriminating measurement.** On a 3 × 3 torus the numerical agent found two low singlets separated from the remaining spectrum. Several orders could give two ground states. After reviewing the spectrum, researchers requested modular data and later a scan of the coupling strength. At weaker couplings the singlet splitting decreased relative to the gap, yet the estimated modular *S* matrix moved further from the Fibonacci prediction.

[Inspect the finite-size results](../RESEARCH_HIGHLIGHTS.md#chiral-fibonacci-order-in-a-spin-bilayer) · [Run a model search](../lattice/search.md#prepare-a-proposal)

## From a Hamiltonian to observables

A Hamiltonian and its physical constraints are sufficient to begin a numerical study. For example, a low-energy pair can arise from symmetry breaking or topological order. The range of a local spin measurement over the pair can distinguish these possibilities in a particular model.

[Numerical investigation](../NUMERICAL_SIMULATIONS.md) · [Testset 1 local spin measurements](../../examples/testset-1/README.md#local-spin-measurements)

## When a study needs a new method

Researchers can review the observations, refine the question or ask the agent to develop a new tool. For example, fusion multiplicities required matrix-valued consistency checks. On a finite torus, identifying valid cylinder cuts required a way to [check the winding of a lattice region](../../prototype/autotqft/numerical/entanglement.md#check-winding). Both tools can be used in subsequent studies.

[Research roadmap](../RESEARCH_ROADMAP.md) · [Research highlights](../RESEARCH_HIGHLIGHTS.md)
