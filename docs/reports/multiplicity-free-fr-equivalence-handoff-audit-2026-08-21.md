# Multiplicity-free exact F/R equivalence handoff audit — 2026-08-21

## Outcome

The repository already has the complete scalar pair-decision mathematics. It
does not need a second F/R gauge solver for multiplicity-free
`spec@v3 scalar@v1` inputs. The missing executable boundary was narrower: a
complete-N fibre produced by the three-database action had no disjoint,
claim-neutral handoff that proved its direction and completeness before an
exact C7 request, while keeping every nonempty fibre unresolved.

This increment adds that handoff. It grants no category-equivalence, external
record-disposition, own-canon partition, novelty, admission, release, writer,
or product authority and does not execute Julia.

## Existing capability inventory

| Layer | Existing surface | Exact proposition | Boundary |
|---|---|---|---|
| complete labelled N fibre | `prototype/solver_verifier_complete_based_ring_isomorphism.py` plus its independent implementation | all unit/dual-preserving bijections matching every fusion coefficient | empty is a necessary exclusion; nonempty is never equivalence |
| scalar F/R pair decision | `prototype/candidate_equivalence.py` and `prototype/jl/candidate_equivalence_driver.jl` | exhaustive based-ring relabelling followed by complete scalar character-lattice orbit equality/separation | one pair only; no quotient, novelty, admission, writer, or product authority |
| proved-parent C7 | `prototype/solver_verifier_equivalence_executor.py` | the same exact pair proposition after consuming two positive parent receipts, without replaying C1--C5 | candidate wiring; separate release/assurance obligations remain |
| SP2 identity | `prototype/causal_discovery_braided_identity.py` and scalar orbit-identity components | canonical identity of one complete valid scalar presentation under the joint F/R ruleset | one-presentation identity is not scope completeness |
| own-canon comparison | `prototype/solver_verifier_own_canon_scalar_reference.py` and its frozen reference scope | equality/separation of two already established complete scalar SP2 identities | the current reference universe is incomplete; an empty lookup is not novelty |
| category-v2 adapter | `prototype/solver_verifier_category_v2_sp2_pair_adapter.py` | deterministic pair disposition between already adapted complete memberships | it cannot manufacture membership or assurance |
| matrix successor | `docs/design/equivalence-v2-candidate-pair-decision.md` and `prototype/jl/src/MatrixEquivalence.jl` | proof-carrying partial pair decision under the full product-GL gauge group | proposal-only; positive search can be incomplete and negative replay lacks an implementation-independent compiler |

The relevant accepted scalar semantics are ADR 0016, ADR 0023, ADR 0041,
and ADR 0042. The external scientific bindings are:

- `Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1`, whose
  registered locator is Theorems 1.2--1.3, Corollary 1.4, Definitions 3.1 and
  3.8, and Theorem 1.5; and
- `Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1`, whose
  registered locator is Section 4.1's simultaneous F/R gauge and based-ring
  relabelling actions, orbit/equivalence correspondence, and stabilizer
  paragraph.

Those entries are fully described in `docs/SCIENTIFIC_REFERENCES.md`. They do
not prove local validity, implementation correctness, a finite search
denominator, an external source role, or novelty.

## Narrow executable proposition

`prototype/multiplicity_free_fr_equivalence_handoff.py` accepts:

1. one candidate and one reference `spec@v3 scalar@v1` document;
2. complete exact N/F/R coordinate universes on both sides, derived from each
   complete N tensor;
3. no unrecognised coordinates; and
4. one stored two-path complete-N fibre in the direction
   `candidate_labels_to_reference_labels`.

It freshly replays the fibre against both reconstructed based-ring subjects
and emits exactly one routing state:

- `EMPTY_COMPLETE_N_FIBRE_NO_C7_PAIR_EXECUTION`; or
- `NONEMPTY_COMPLETE_N_FIBRE_EXACT_C7_REQUIRED`.

The second state is deliberately not a mathematical verdict. The handoff
records the downstream pair proposition and executor but sets
`invoked_by_this_handoff=false`, `f_or_r_gauge_equations_executed=false`, and
every authority field to false. Local pentagon/hexagon validity must still
arrive through exact positive parent receipts; C7 must then account for every
fibre map under `equivalence@v1-joint-fr-gauge@2`.

The self-contained output binds both canonical presentation byte strings, the
full replayed fibre, its direction and count, the downstream proposition, and
the semantic nonclaims. Its schema is
`prototype/schemas/multiplicity_free_fr_equivalence_handoff_v1_candidate.schema.json`.

## Completeness certificate and complexity

The certificate proves only handoff completeness:

- both scalar N/F/R coordinate universes equal their N-derived universes;
- the stored N fibre freshly agrees with the primary constraint-backtracking
  enumerator and the independent colour-block permutation enumerator;
- every retained map is direction-bound; and
- the mapping count determines the routing state without inspecting F/R
  equality or guessing a category verdict.

For rank `r`, N and completed-map equality rechecks use `O(r^3)` tensor
coordinates. Each based-ring subject validation also checks associativity by
four label loops and one length-`r` sum, hence `O(r^5)` time. The scalar F-key
scan is `O(r^6)` and the R-key scan is `O(r^3)`. The currently reused
`C7._coordinate_data` helper additionally materializes gauge rows of width
`O(r^3)` for every F/R key even though this handoff discards them; its precise
extra cost is `O((|F|+|R|)|V|)` time and space, with a coarse worst-case
`O(r^9)` bound. A future key-only helper may remove that representation cost
only if it preserves the same complete N-derived coordinate proposition.

If the exact colour blocks have sizes `b_i`, the independent complete-fibre
reference enumerates `prod_i b_i!` candidate bijections and checks a completed
map in `O(r^3)` time. Because it materializes each block's permutation list
before the Cartesian product, its additional list workspace is
`O(sum_i (b_i! * b_i))`. Retaining `m` accepted maps uses `O(mr)` output space
in addition to the exact input and coordinate universes. One
`FIBRE.replay_result` deliberately repeats the proposition through both the
primary constraint-backtracking route and the independent colour-block route.
The public build path then constructs once and invokes the frozen public
validator, so a build repeats the complete body/fibre replay a second time;
direct validation performs one such two-route replay. These repetitions are
integrity checks, not independent claims or hidden sampling.

All of these are semantic finite-domain costs, not configurable caps; no
timeout, map limit, rank cutoff, or sampled permutation set is introduced.

The downstream scalar C7 character-lattice route is not executed here. Its
cost depends on the number of fibre maps, complete F/R coordinates, integer
character-matrix dimensions and exact algebraic-number sizes. The existing
implementation, rather than this handoff, owns that proposition.

## One-fault matrix

The focused no-Julia test covers the semantic controls below and 75 explicit
callpoint substitutions (direct, production alias, and both); every forged
function must remain unentered:

| Fault or control | Required result |
|---|---|
| identical pointed Z3 presentations, two N maps | nonempty fibre, exact C7 required, no authority |
| mutate one exact F value without changing N | same nonempty routing; never equivalence from N |
| `Vec(Z4)` versus `Vec(V4)` | empty complete N fibre routing, still no handoff authority |
| remove one required R coordinate | reject |
| retain an unrecognised coordinate | reject |
| use a noncanonical rational exact value | reject |
| send a matrix-indexed presentation | reject |
| forge an empty fibre for an isomorphic pair | reject on fresh two-path replay |
| reverse fibre direction | reject |
| flip category-equivalence authority | reject |
| assign an empty status to a nonempty fibre | reject |
| mutate a presentation digest or mapping count | reject |
| replace any frozen CI/schema/hash/DBS/C7/fibre/local-core direct callpoint, production alias, or both | reject before the forged function is entered |
| replace the production guard, public-route factory, public build/validate route, or its alias | reject before the forged function is entered |
| replace build's public validate target directly, by alias, or both | build rejects before the forged validator is entered |
| substitute Boolean `true` for an integer mapping count | reject |

## Remaining work

The next integration step is not another scalar equivalence algorithm. It is
an exact adapter from a category-reference occurrence that genuinely supplies
a complete F/R presentation into two positive-parent receipts and this
handoff, followed by the existing C7 executor. Most current three-database
rows supply only rank/N or theorem-level locators; those rows cannot enter this
path until a reviewed exact-presentation bridge exists. A nonempty N fibre for
such a row therefore remains unresolved.

Independently, own-canon still needs a complete selected internal scope before
an empty identity lookup can support a partition statement, and the matrix
route still needs its separate assurance/release and stable general identity
work. None of those obligations is weakened by this scalar handoff.
