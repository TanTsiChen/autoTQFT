# Multiplicity-budget continuation receiving — 2026-10-28

The October audit below retains its original source scope. The later
[all-braided receiving](#all-braided-receiving--2026-11-12) records the independently
reviewed #673 result; it does not rewrite the earlier proof inventory.

## Subject and receiving boundary

This audit receives the later **Multiplicity Laws Research Campaign / Aristotle
proof continuation**, not a new category or a production search rule. Its source
is [`mb-case-study-20261015` at `e66ce39f3`](https://github.com/TanTsiChen/autoTQFT/tree/e66ce39f3ecfe7b7baa638b61baa4dff2aecb018/prototype/lean_budget):
226 Lean root modules, 50,465 source lines. The general multiplicity-budget
conjecture remains open. “Only the odd case has been proved” does not describe
this delivery.

The receiving gap was failure to distinguish three source sets:

| Source set | Relationship and previous receiving |
| --- | --- |
| Original `9d88e5d8` campaign, 27 Lean modules | All 27 files remain byte-identical in the later delivery. |
| Supplied 35-module continuation audited on October 9 | That audit reported five conditional even-case exclusions, native-computation axioms and three admitted categorical suppliers. Of these 35 files, 29 are unchanged in the later delivery; the five certificate files and `Gaps.lean` changed. |
| Later GitHub delivery `e66ce39f3`, 226 modules | Contains formal categorical suppliers, kernel proof replacements and substantially more scoped results. It was not covered by the 35-module audit or imported into main by the later written-bridge review. |

The [October 9 audit](multiplicity-laws-receiving-2026-09-30.md#delivered-proof-trajectories-and-aristotle-continuation--2026-10-09)
and [five-case written bridge](even-centre-premises-2026-10-25.md) retain their
historical scopes. This report does not rewrite either original delivery or
its attribution. Keeping research sources on the cited branch is sufficient;
receiving their results does not require copying 226 modules into the live
framework, adding Lean to ordinary category verification, or adopting their
unproved conjecture as a rejection predicate.

## Rebuild and kernel/declaration checks

The unchanged source rebuilt successfully in 832.22 seconds (9,194 Lake jobs,
including dependencies). The delivery declares
Lean `v4.35.0-rc3`, mathlib revision
`c55e6e786f49471c72fbddbec5415808896aec1e`, and QICLean revision
`af43b1c6f147a4a717583c9e6f4049a1306ea34e`. An isolated receiving directory
reuses the existing dependency-download cache; the proof source is not patched.

The whole-package inventory covers 6,914 declarations from all 226 modules,
including 5,549 proposition-valued declarations; these counts include generated
helpers, not 5,549 distinct scientific theorems. The inventory uses Lean's
axiom metadata from the fresh build. Exactly four declarations depend on
`sorryAx`: `budget_core_N_ge_five`, `budget_core`, `budget_spherical` and
`budget_theorem`. No other nonstandard or native-computation axiom dependency
was found in the project inventory.

Separately, the existing `prototype/lean/ResearchAudit.lean` inspected 32 actual
theorem types without importing axiom-extension caches. All are safe, nonpartial
propositions. Twenty-eight have only standard axioms; the other four are exactly
the admitted budget declarations above. Standard axiom declarations and their
loaded origins were compared with the installed Lean standard library, not
accepted merely by name. This selected inspection took 48.88 + 11.21 seconds.

The inventory also contains eight compiler-generated `._unsafe_rec` helpers:
`tpow`, `tpowCat`, `tpowSuccIso`, `twistPow`, `twistPowC`, `PRot.U`, `PRot.sc`
and `SubSph.tpowIso`. They are partial implementation helpers, not propositions;
their corresponding mathematical definitions are safe and total. No project
declaration is marked unsafe. Fresh replay skips partial implementation helpers;
they are not received as proof endpoints.

Fresh-kernel replay of an aggregate importing all 226 roots **passed** in
1,333.53 seconds, completing at 2026-10-28 06:27:03 UTC with `AUDIT_EXIT=0`.
The aggregate also imports Mathlib, so this replays the imported dependency
declarations, not just the campaign modules. This uses the same trusted Lean
kernel, not a separately implemented proof checker. A successful build or kernel
replay alone does not establish absence of admitted axioms or fidelity of a
formal statement to its prose; the inventory and scoped semantic inspection
above remain necessary to interpret the result. In particular, replay success
does not turn the four `sorryAx`-dependent declarations into proved theorems.

The replay sequence, from the extracted `prototype/lean_budget` package with
its declared toolchain on PATH, is:

```sh
lake exe cache get
lake build
# ReceiverAll.lean contains one import for each of the 226 declared roots;
# the aggregate and receiving output stay outside the delivered source.
LEAN_PATH="$MB_AUDIT" lake env lean -R "$MB_AUDIT" \
  -o "$MB_AUDIT/ReceiverAll.olean" "$MB_AUDIT/ReceiverAll.lean"
LEAN_PATH="$MB_AUDIT" lake env leanchecker --fresh ReceiverAll
LEAN_PATH="$MB_AUDIT" lake env lean --run \
  "$THEORY_ROOT/prototype/lean/ResearchAudit.lean" ReceiverAll \
  AutoTQFT.centreDataEven_exists AutoTQFT.budget_theorem
```

The inspector is unchanged at framework commit `9f8212423`. The last example
deliberately selects one closed supplier and one admitted total theorem;
its JSON must not be flattened into a single success verdict. Receiving
scripts, declaration exports and build/replay logs are retained in the local
`theory-mb226-audit-20261028-uPhOSC37` work unit. The two temporary toolchain
download archives were removed after installation; the reusable environment,
source and evidence remain. No private research input is part of this audit.

## Mathematical scope checked against the definitions

Write `M` for the largest fusion multiplicity. The target is
`M² + M <= FPdim(C) - rank(C) + 2` for complex fusion categories. In the
rank-one-complement reduction, `X` is the distinguished nonunit simple,
`N = FPdim(K)` is the dimension of its integral complement, and
`kappa = N k`. **N is not the category rank**, and “even cases” does not mean
that every listed N is even.

`FusionRealization` records an actual complex-linear, finite semisimple,
abelian rigid monoidal category, a complete simple-object labelling and the
specified Hom-space multiplicities. It does not assume the budget, centre
identities or divisibility conclusion. `SphericalRealization` adds a spherical
structure, not unitarity. The new same-ring spherical-realizability theorem
has explicit rank-one, irrational FP-dimension and positive-kappa premises.
`FPDimExists` and `TrivialRealization` provide respectively an existence theorem
for the dimension character and a concrete nonvacuity control; neither alone
validates every subsequent formalization choice.

| Result | Scope and receiving interpretation |
| --- | --- |
| `ds_lemma_4_3`, `conjecture_iff_sharp'` | The previously admitted divisibility bridge and reduction are supplied for their actual rank-one/irrational premises. The divisibility result corresponds to known literature, not an automatically new discovery. |
| `centreData_exists`, `centreDataEven_exists` | Construct centre data from spherical categorical realizations. The latter retains the irrational FP-dimension premise. These replace the two previously admitted suppliers. |
| Five `isEmpty_centreDataEven_*` endpoints | The `(N,kappa)` pairs `(4,12),(4,16),(5,20),(6,18),(7,28)` now use kernel proof terms rather than the older native-computation certificate axioms. Together with the supplied bridges they are not merely conditional arithmetic tests. |
| `no_sphericalRealization_N_two`, `..._N3`, `..._N4` | Uniform exclusions for N=2,3,4 and every k>=3, under the stated rank-one/irrational hypotheses. They are not just five finite cases. |
| `no_sphericalRealization_N16_K128` and further moment/certificate results | Additional scoped exclusions and reusable arithmetic machinery. Each keeps its own parameters and categorical premises. |
| `SphericalRealization.no_pointed_of_two` | All character branches for pointed K, irrational dimension, k>0, N=2 mod 3 and 3 dividing k. No unexplained branch-selection assumption is retained. |
| `no_integralRepEquiv_S3`, `..._Q8`, `..._Dic3` | Exclude specified **spherical** rank-one realizations with an actual complex-linear tensor equivalence K≃Rep(G). A matching fusion ring alone does not supply that equivalence. These do not eliminate every nonpointed complement. |
| `CentreDataEven.conductor_doubling_dvd`, `SphericalRealization.fsInd_traceFormP` | A stronger conductor constraint and a limitation of the specified higher-prime rotation trace test. The latter is not a no-go theorem for every possible higher-indicator method. |
| `IntegratedBranch*` | Formal results about the stated integrated/norm-orbit equations. The delivery reports ten branches excluded linearly and four more with positivity, while ten have nonnegative solutions. The category-to-Izumi-coordinate bridge and full nonlinear exclusion are not supplied. These results do not prove nonexistence at Z/6+24 and do not construct a category. |

The categorical definitions, bridge constructions and the displayed endpoint
premises were inspected. This is a scoped semantic review, not a line-by-line
review of every proof and every exploratory script in the branch. Exact
verification of a formal proposition and novelty relative to the literature
remain different questions. In particular,
[Dong–Schopieray, Lemmas 4.1 and 4.3](https://arxiv.org/html/2407.15955v1#S4.SS1)
already supply relevant spherical/divisibility background; this receiving does
not assert priority for the formalized results.

The same-ring spherical-realizability endpoint preserves ring parameters, which
is enough to transfer the listed ring-parameter obstructions. Its stated type
alone does **not** transport a chosen equivalence K≃Rep(G). Therefore the
conditional nonpointed theorems are received at their spherical/equivalence
premises, not silently promoted to every categorification of the same ring.

## What remains unproved

`Budget.lean` has two explicit `sorry` terms inside the single theorem
`budget_core_N_ge_five`:

1. Pointed K with N>=5 outside `N=2 mod 3` and `3|k`.
2. General nonpointed K with N>=5.

The actual theorem also retains k>=3, irrational dimension and the
not-both-odd premise. Its downstream `budget_core`, `budget_spherical` and
`budget_theorem` therefore cannot be received as proved. Selected conditional
nonpointed results do not fill the general nonpointed hole.
These are gaps in uniform coverage: particular parameters or extra-structure
subcases inside those branches can already be excluded.

Some source comments are stale: `Gaps.lean` still describes its divisibility
supplier as open although the declaration has a proof; `CentreLayer1.lean`
still speaks of `sorry` targets. Conversely, the title “budget theorem” does
not make the admitted final theorem complete. Receiving follows checked
declarations and their actual premises, not those comments. Original files
remain unchanged for this audit.

## Follow-through

The unchanged-source rebuild, declaration inventory, selected statement/axiom
inspection and all-import fresh-kernel replay are complete. This closes the
mechanical and scoped semantic receiving described here, not a line-by-line
review of the entire campaign or a proof of the general conjecture. The audit
process has exited; no replacement run is needed.

Status and Roadmap now distinguish this later source from the earlier snapshot.
Preserve the old audits as dated evidence. The remaining author handoff is to
cite the later source and its qualified results, keeping general coverage and
novelty/priority assessment separate. The manuscript itself has not been edited.
No automatic pruning, new framework dependency, category-DB promotion or
additional research campaign is authorized by this unit. The fresh replay is
a one-off receiving check, not a new ordinary-development or research gate.

## All-braided receiving — 2026-11-12

[PR #673](https://github.com/TanTsiChen/autoTQFT/pull/673), reviewed at
`30fed9205b2348d843e40a93b8da151854007ee5`, is merged as
[`70b103e6e`](https://github.com/TanTsiChen/autoTQFT/commit/70b103e6e7f11becb4060be7b39257ffb989b3a9)
into `mb-case-study-20261015`. This is a research-branch merge, not a wholesale
import into main. The original campaign and supplemental proof contributions
remain in that history. The [source review packet](https://github.com/TanTsiChen/autoTQFT/blob/70b103e6e7f11becb4060be7b39257ffb989b3a9/docs/reports/braided-multiplicity-budget-2026-11-07.md)
contains the proof chain, pinned dependencies and reproduction commands.

The expanded endpoint
`AutoTQFT.BraidedFusionRealization.multiplicity_budget_explicit` proves

`M² + M <= FPdim(C) - rank(C) + 2`

for a complex braided fusion category in the explicit `FusionRealization`
representation. `M` is the maximum over all fusion coefficients and
`FPdim(C)` is the sum of squared simple FP dimensions. The theorem requires
neither unitarity nor modularity/nondegeneracy, parity, bounded rank or bounded
multiplicity. The actual braiding is retained through the reduction, and
FP-dimension existence is proved rather than assumed as an unresolved supplier.
Symmetric and degenerate braided categories are included; arbitrary commutative
fusion rings are not.

The [independent review](https://github.com/TanTsiChen/autoTQFT/pull/673#pullrequestreview-5816269736)
rebuilt all fourteen changed modules and three inherited definition/consumer
modules, checked a separately written Hom-space statement, and passed
`leanchecker --fresh -v BraidedBudget` in 913.305 seconds. Thirteen selected
declarations were safe, nonpartial propositions with only standard logical
axioms, checked by declaration and origin. The
[follow-up review](https://github.com/TanTsiChen/autoTQFT/pull/673#pullrequestreview-5882093588)
again rebuilt all fourteen changed modules, checked the 102-module scope-consumer
closure and replayed that consumer. The theorem's own 100-module local closure
does not import `Budget.lean`; the earlier admitted non-braided branches are
not proof premises. Both reviews found no actionable defect in their stated scope.
These are received checks on the unchanged reviewed source, not new Lean runs
performed for this documentation update.

The explicit model uses `Type 1` objects, `Type 0` Hom spaces and finite chosen
simple labels. Review checked the definitions against ordinary complex fusion
categories; a general equivalence/universe-transport theorem into that model is
not separately formalized. Replay uses Lean's own kernel and reused compiled
unchanged dependencies, not a second checker or a wholly cold environment build.

The all-braided FP-dimension result is therefore no longer an outstanding proof
task. The unrestricted **non-braided** conjecture, literature priority and author
adoption remain separate. Do not substitute arbitrary spherical dimensions,
describe this as only an odd-parameter result, or infer a new category from it.
This receiving changes no production verifier, pruning predicate, category DB,
research-host policy or runtime dependency; research sources stay on the cited
branch. Any future search use must independently justify its actual premises.
