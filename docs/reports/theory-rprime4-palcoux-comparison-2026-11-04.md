# Relationship to the Palcoux repository: Rprime(4) and its centre

Dated comparison, 4 November 2026. This report compares the exact certificate
with Sebastien Palcoux's
[`grothendieck-ring-classification` repository](https://github.com/sebastienpalcoux/grothendieck-ring-classification/tree/d3fd129542428bd174d39f02b4b0862b396851ff)
at commit `d3fd129542428bd174d39f02b4b0862b396851ff`. A read-only remote HEAD
check on this date returned the same commit. Conclusions about what the
external repository supplies are restricted to that snapshot.

Both projects study the **same known fusion ring $R'(4)=R6\_4\_155$**.
The external repository reconstructs exact candidate modular data and derives
conditional categorical consequences. Our certificate provides an actual
unitary categorification and realizes those data through its centre. The
increment is categorical realization and unitarity, not the first discovery
of that ring or modular table.

## Objects being compared

| Object | Meaning | Relationship |
|---|---|---|
| Rank-six $R'(4)$ | Known non-self-dual fusion ring with two noninvertible FP dimensions $4+3\sqrt2$ | The external record is `R6_4_155` |
| Rank-six $\mathcal C_+$ | Actual unitary categorification of that ring | Our complete $N,F$, duality and positive compatible forms establish existence |
| Rank-52 $Z(\mathcal C_+)$ | Drinfeld centre of the UFC, hence a UMTC | Realizes the prospective centre studied externally |
| Rank-26 $\mathcal B$ | Factor in $Z(\mathcal C_+)\simeq\mathrm{Semion}\boxtimes\mathcal B$ | Its $S,T,N$ match the external candidate exactly |
| Rank-16 $\mathcal F$ | Centralizer of the specified fermion $h$ inside $\mathcal B$ | Realizes the external local sector as a non-split unitary super-modular category |

The external [continuation record](https://github.com/sebastienpalcoux/grothendieck-ring-classification/blob/d3fd129542428bd174d39f02b4b0862b396851ff/evidence/frontier/replay/current/r155/CONTINUATION.md)
identifies the ring. It is not the already constructed $R'(2)$ case.
Different rank-twelve constructions appearing in the two projects are not
identified with each other merely because their ranks agree.

## What the external repository establishes

Its reconstruction starts from the ring and necessary consequences of
categorifiability, obtains candidate centre dimensions, twists and partial
$S$ data, then completes a rank-26 modular datum. It uses finite modular-group
representations of $\mathrm{SL}_2(\mathbb Z/24\mathbb Z)$, Galois symmetry and
modular relations. Exact checks include Verlinde integrality and additional
consistency conditions. Its uniqueness statement is within the specified
inputs, representation assumptions and labelling/Galois conventions, not a
classification of all categorifications.
[Reconstruction method](https://github.com/sebastienpalcoux/grothendieck-ring-classification/blob/d3fd129542428bd174d39f02b4b0862b396851ff/supplements/rank6/research/frontier/new_research/r155_modular/README.md).

The repository also supplies a compatible forgetful fusion-ring map to the
rank-six ring and checks multiplication. That is not a construction of the
coherent tensor functor: the required associators or an alternative actual
categorification theorem are absent. Its own status note explicitly retains
the categorification problem.
[Modular identification status](https://github.com/sebastienpalcoux/grothendieck-ring-classification/blob/d3fd129542428bd174d39f02b4b0862b396851ff/supplements/rank6/research/frontier/new_research/r155_models/MODULAR_IDENTIFICATION_STATUS.md).

WZW calculations serve identification and exclusion after this reconstruction.
They do not produce the candidate through a WZW or Kac construction. The
reported absence of a direct standard WZW match does not exclude every
quantum-group subcategory, condensation, coset or derived construction.
[Scope of the WZW comparison](https://github.com/sebastienpalcoux/grothendieck-ring-classification/blob/d3fd129542428bd174d39f02b4b0862b396851ff/supplements/rank6/research/frontier/new_research/r155_models/MODULAR_IDENTIFICATION_STATUS.md).

The candidate fusion table already yields the complete four-element list of
fusion subcategories, interpreted conditionally on categorification:

$$
\mathrm{Vec}\subset\mathrm{sVec}\subset\mathcal F\subset\mathcal B,
\qquad \text{ranks }1,2,16,26.
$$

The same work studies possible supports of connected etale algebras and
conditional condensation consequences. These statements are explicit about
their categorification premises; they do not themselves construct a category.
[Conditional categorical analysis](https://github.com/sebastienpalcoux/grothendieck-ring-classification/blob/d3fd129542428bd174d39f02b4b0862b396851ff/supplements/rank6/research/frontier/new_research/r155_categorical/full_fusion_etale_classification.md).

## What the autoTQFT construction adds

The earlier project campaign already supplied complete nonunitary $N,F$ for
the rank-six parent. The subsequent $w\mapsto w^5$ Galois conjugate becomes
$\mathcal C_+$ with an explicitly checked compatible positive metric. This
is not a basis change making the original embedding unitary, and positivity
does not follow automatically from Galois conjugation.
[Parent UFC certificate](evidence/rprime4-topological-2026-11-04/ufc/certificate.md).

The mathematical chain is

$$
\text{complete }(N,F)+\text{duality}+\text{compatible positive forms}
\longrightarrow\mathcal C_+\text{ is UFC}
\longrightarrow Z(\mathcal C_+)\text{ is UMTC}.
$$

Explicit half-braidings, tube-algebra calculations and centralizers then
identify $\mathcal B$ and $\mathcal F$. Their existence comes from the actual
UFC and the applicable categorical theorems. Their $S,T,N$ are calculated from
that realization, rather than presumed to be realizable because a modular
table passes necessary tests.
[Full certificate and theorem hypotheses](evidence/rprime4-topological-2026-11-04/certificate.md).

For physical interpretation, $\mathcal C_+$ itself is not braided. Its centre
and factors supply braided theories. The fermionic result retains the spin
modular pair $(\mathcal B,h)$ and actual inclusion $\mathcal F\subset\mathcal B$;
the super-modular fusion table alone does not replace this extension data.

The UFC, centre and sector calculations are author-directed follow-up work,
separate from the earlier campaign's nonunitary construction. They must not
be retroactively counted as results already obtained by that campaign.
[Provenance](evidence/rprime4-topological-2026-11-04/provenance.json).

## Exact correspondence

A single fixed bijection of simple objects preserves the unit and matches:

| Compared data | Complete scope | Result |
|---|---:|---|
| Normalized rank-26 $S$ | 676 entries | Exact equality |
| Twists | 26 entries | Exact equality |
| Rank-26 fusion tensor $N$ | 17,576 integers | Exact equality |
| Fusion-closed subsets | All four labelled subsets | Exact equality under the same bijection |
| Fermion and local sector | External label 0 and its rank-16 centralizer support | Exact agreement |

The [modular comparison record](evidence/rprime4-topological-2026-11-04/data/prior-comparison.json)
binds the bijection, source commit and input hashes. The
[additional relationship record](evidence/rprime4-topological-2026-11-04/palcoux-relationship.json)
checks the four complete supports and specified fermion against the external
categorical receipt. It does not independently replay that repository's other
etale-algebra or Morita arguments.

The directly compared modular and fusion data are rank 26. The rank-52
correspondence follows using the semion factorization; the rank-16
correspondence also retains the same distinguished fermion. These comparisons
establish that our categories realize the candidate data. They do not prove
uniqueness of categorification, or braided equivalence from equality of
$S,T,N$. The external snapshot supplies no constructed $F,R$ category with
which to perform that stronger comparison.

## Attribution and novelty

| Possible claim | Appropriate attribution |
|---|---|
| Discovery of a new rank-six fusion ring | Unsupported: $R'(4)$ is already known |
| First construction of this rank-26 modular table | Unsupported: it was already reconstructed in the external repository |
| First identification of subcategory ranks $1,2,16,26$ | Unsupported: the earlier candidate analysis already lists them |
| Exactly verified unitary categorification of $R'(4)$ | The central result of this certificate; novelty wording still requires the stated literature review |
| Realization of the previously conditional modular data | Supported by the actual categorical construction and exact comparison |
| Actual prime UMTC and non-split super-modular category | Supported; their conditional structural basis already occurs in the candidate data |
| Inequivalence to every previously known construction | Not established |

In particular, primeness and non-splitness can be inferred conditionally from
the earlier subcategory and centralizer structure. Our contribution makes
those properties hold in actual unitary categories and independently replays
the necessary enumeration. The attribution should preserve that distinction.
An excluded construction route or absence from a comparison list does not
establish comprehensive novelty.

Computational independence and discovery history are separate. The
[standalone replay](evidence/rprime4-topological-2026-11-04/verify.py) first
checks the UFC and derives its centre objects, modular data and fusion rules;
only then does it read the external modular table for comparison. This shows
the table is not an input to those construction checks. It does not show that
the researchers were previously unaware of the external candidate or expected
structure. Nor does a local report date establish public priority.

Attribution should cite the specific versioned research files and their actual
authorship records. Repository ownership alone is not evidence that every
argument was authored by one person.

## Suggested manuscript wording

> Earlier work in the *grothendieck-ring-classification* repository reconstructed
> candidate modular data for a rank-26 factor of the prospective centre of a
> categorification of $R'(4)$, while leaving categorical realization unresolved.
> We provide an exactly verified unitary categorification of this fusion ring.
> Its Drinfeld centre decomposes as $\mathrm{Semion}\boxtimes\mathcal B$, and the
> modular data and fusion rules of $\mathcal B$ agree exactly with the earlier
> candidate. This realizes the previously conditional data in a unitary category
> and supplies a non-split super-modular fermion centralizer with a specified
> minimal modular extension.

The citation should identify the fixed repository snapshot. A discussion of
prime/non-split structure should also credit the earlier conditional analysis.
Full derived $F,R$ coordinates, explicit spin-surface spaces and microscopic
realization remain distinct from the categorical existence and exact-data
results established here.
