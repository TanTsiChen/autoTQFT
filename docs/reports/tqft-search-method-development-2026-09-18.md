# Model-driven category method development toward potentially new braided categories — 2026-09-18

This report records twenty-nine `method-development` sessions launched from
2026-09-18. Sessions 1 to 27 pursued the goal "a potentially new TQFT and the method/program that
finds it". Every session used the shared DSH launcher on the `relay-openai`
route with `gpt-6-astra` at reasoning effort `max` (an explicit `--effort max`
that the relay accepted; the launch record retains the effective request
configuration), 16 proposal slots, a 3600 s identity budget and eight method
versions. Sessions 01 and 02 ran on the frozen main commit `ea5ced44`; sessions
03 and 04 ran on the frozen local commit `844b78e7`, which adds the bounded
`AUTOTQFT_METHOD_MAX_OUTPUT_BYTES` ceiling (16 MiB declared for those runs).
Briefs, launch and verification drivers, the post-hoc analysis tools and the
proposer-generated method sources are copied under
`prototype/campaigns/tqft_search_20260918/` as inert campaign records; run
roots, retained evidence and experiment outputs stay under the machine-local
work root. Nothing here is a release, a novelty claim or product
state. Firewall class `source_blind`: no external record was supplied to any
session; the catalogue comparison below is a separate post-hoc reading.

## What the generated methods construct

Every method was written by the model inside the session, executed only in the
confined worker backend, and every emitted presentation crossed the unchanged
completion, qualified exact verifier, SP2 identity and evidence owners.

| Session | Method (version) | Construction stated by the proposer | Domain run | Verified terminal roots |
| --- | --- | --- | --- | --- |
| 01 | `tl-rational-recoupling` v1, qualified | quantum Racah 6j sums in a square-root-free trivalent gauge over the real Chebyshev field, A1 ribbon braiding | levels 2, 6, 8 | ranks 3, 7, 9 (SU(2)_2, SU(2)_6, SU(2)_8) |
| 01 | `diagonal-boson-condensation` v1 -> v2, v2 qualified | local modules of the boson 1+(k,2) in SU(2)_k x C(Z4,q_s): a fusion-changing Z2 zesting (odd-by-odd fusion twisted by the simple current k) | (2,1), (6,1), (6,3), (6,5), (6,7); (10,1) exceeded 1 MiB | rank 3 once, rank 7 four times with four distinct identities |
| 02 | `symmetric-group-parity-cocycle` v1, qualified | D(S3) from monomial Yetter-Drinfeld representations and exact intertwiner overlaps, then the abelian 3-cocycle twist (alpha = (-1)^(pqr), beta = i^(pq)) of the flux-parity grading | parity_twist 0, 1 | rank 8 twice, distinct identities |
| 02 | `dihedral-parity-cocycle` v1, concluded unresolved | the same for D(D5) with the parity twist | rotation order 5 exceeded 1 MiB | none |
| 02 | `cyclic-lift-braided-zesting` v1, concluded unresolved | a cyclic-lift zesting | lift order 4 exceeded 1 MiB | none |

Session 01 took 2635.9 s (9 of 16 slots, 8 of 8 validations terminal, validation
CPU 498.3 s, rank-9 identity 206.5 s); session 02 took 1422.2 s (4 slots, 2 of 2
terminal, validation CPU 126.1 s). No verifier counterexample occurred in
either session. The rank-11 and rank-16 experiments ended as the typed class
`unsupported_output` on presentation size alone (construction under one second,
peak sampled RSS under 140 MB), which motivated the bounded ceiling override.

## Post-hoc reading (machine-local diagnostics, no authority)

Two floating-point tools (`analyze_retained.py` and `match_anyonwiki.py` in
the campaign directory's `tools/`) read the retained `SPEC.json`
files: transparency of every object from the gauge-invariant monodromy
R(a,b,c)R(b,a,c) and invertibility of the monodromy-weighted S-matrix, and
fusion-ring isomorphism against the cached AnyonWiki list of multiplicity-free
rings up to rank 9 with its categorifiability flags.

- All ten retained braidings of sessions 01 and 02 are non-degenerate under
  the floating-point monodromy test (only the unit is transparent).
- Rank <= 9 rings match catalogued entries with a modular categorification
  flag: SU(2)_6 (FR^{7,0}_7), Zest(SU(2)_6) (FR^{7,2}_11; AnyonWiki names this
  ring exactly), SU(2)_8 (FR^{9,0}_27) and Rep(D(D3)) (FR^{8,0}_14). AnyonWiki
  lists every multiplicity-free fusion category up to rank 7, so no rank <= 7
  output can be new; the rank-8 outputs are the untwisted and a twisted double
  of S3, both classical. None of these is a novelty result.
- Associatively zesting D(S3) by its sign boson B (lambda(1,1) = B, so that T0
  and T1 become dual to each other) gives a fusion ring isomorphic to AnyonWiki
  ring FR^{8,2}_15, whose FC/PFC/UFC/BFC flags are blank and whose MFC flag is
  listed F. This motivated session 04. A verified braided categorification
  would be a potentially new braided fusion category in the precise sense that
  the catalogue records none; a non-degenerate one would conflict with the
  listed MFC flag and must go through the external-claim process before any
  statement is made.

## Sessions 03 and 04 (frozen `844b78e7`, 16 MiB ceiling)

Session 03's `diagonal-fermion-zesting` v1 (the same local-module zesting of
SU(2)_k x C(Z4,q_s) by the boson 1+(k,2), now with k = 6, 10, 14 and one odd
phase each) reached terminal identities at rank 7 and rank 11. The rank-7
identity equals session 01's Zest(SU(2)_6) root exactly, a cross-session
reproduction by an independently written derivation. The rank-11 output
(Zest(SU(2)_10): 16,906 F and 265 R coordinates, 1.48 MB) verified 182,468
predicates in 412.0 s and computed its exact SP2 identity in 921.9 s (1649.4 s
in total, worker peak sampled RSS about 10.9 GB, retained root 2.79 GB). Its
braiding is non-degenerate under the post-hoc monodromy test; its fusion ring
has two invertibles, non-self-dual odd labels, global dimension about 89.57
and no product decomposition, and lies beyond the cached AnyonWiki ring list
(rank <= 9). It is an instance of the braided zesting family for SU(2)_k with
k = 2 mod 4, so it is new to this repository and untabulated in the accessible
catalogue, not a new construction in the literature. The rank-15 candidate
(Zest(SU(2)_14), 10.05 MB) entered verification with 94,533,328 pentagon
predicates at roughly 4.7 million per 900 s.

Session 04's `dihedral-yd-zesting` derives D(D_n) (n = 3, 5) from monomial
Yetter-Drinfeld representations with an optional sign-boson associative
zesting (lambda(1,1) = B), a normalized sign 3-cochain, a scalar braided
zesting phase i^t and the optional parity cocycle. The lambda = B inputs
(t = 1, with and without the parity twist) both ended as `verifier_rejection`:
the feedback diagnostic re-run reports every pentagon equation satisfied and
the inverse hexagon failing at (T0,T0,T0,T0,E,C0) (residue -2*sqrt(3)*i/3 in
the twisted case). The proposer's own algebra shows the two hexagons demand
t11^2 = -w and t11^2 = w simultaneously for lambda = B, so this scalar
ansatz admits no braiding; the associative zesting of D(S3) by B is a
verified fusion-category structure on ring FR^{8,2}_15 in the diagnostic only,
and no braided evidence is retained.

Both runs have since ended. Session 04 took 10866.5 s over six slots and one
method in three versions: two terminal identities (both rank 8, the untwisted
and the parity-twisted D(S3)), two `verifier_rejection`, and two `unresolved`
at stage identity. Its two terminal identities are byte-equal to session 02's
two, so the campaign's four sessions produced twelve terminal validations
carrying ten distinct SP2 identities. Version 3 was qualified on the lambda = 0
inputs. The two rank-16 D(D5) candidates both verified completely and both
exhausted the declared 3600 s identity budget, ending as the typed nonresult
`unresolved` at stage identity with their whole verifications retained under
their `complete_verification_root`s.

Session 03 took 17364.2 s over three slots. Its third validation request, the
rank-15 Zest(SU(2)_14) candidate (8.92 MB parameter payload), is recorded as
`unresolved` at stage `completion` with zero elapsed seconds and no `reason`
field. That record is exactly the conservative in-flight placeholder that
`validate_candidate` checkpoints to disk before calling the evidence owner: the
call never returned. The progress log shows what it did do -- the qualified
exact verifier reached 36,889,508 of 94,533,328 pentagon predicates in
14,454 s of wall clock before the run surface ended the session, could not
reach the worker over the protocol ("worker request ledger exceeded 30000 ms")
and assembled the manifest from the on-disk ledger. Nothing about the typed
outcome is wrong -- an interrupted verification is a nonresult either way --
but roughly four hours of exact checking is invisible in the per-request
accounting, and the progress log is its only evidence. The operational
consequence is recorded in PROJECT_CONTINUITY: at rank >= 15 a single
verification exceeds a whole session's wall clock, so such a candidate needs a
dedicated verification run rather than an in-session validate call.

## Where an uncatalogued braided category can actually be looked for

The campaign's first four sessions all proposed by *evaluating a named
construction*, and every rank <= 9 output landed on a ring the catalogue
already carries with a modular flag. To choose the next targets a third
machine-local post-hoc tool reads the cached AnyonWiki ring list directly and
mines the *open braided cells*: rings whose BFC (braided fusion category) flag
is blank, meaning the catalogue records no decision either way. For each it
computes commutativity, the Frobenius-Perron dimensions, the global dimension,
the group formed by the invertible objects and whether the ring factors as a
tensor product of smaller rings.

Three readings matter, and all three are readings of a cached external page
with no authority:

- Every ring page in that list is named `FR_n_1_m_k`, and the `1` is the
  multiplicity index. The entire rank <= 9 list is multiplicity-free. The
  present verifier family `untrusted-presented-scalar-braided-presentation@v1`
  is likewise multiplicity-free, so this campaign cannot reach the corner of
  the subject the catalogue does not cover; a multiplicity-carrying family
  would be a separate qualification.
- Of the 85 open cells at ranks 7-9, 36 have a non-commutative fusion ring and
  so admit no braiding for a trivial reason. The remaining 49 are the live
  ones. None of the ten shortlisted by smallest global dimension factors as a
  tensor product of smaller rings.
- A blank flag is not a theorem-level negative and is not evidence of novelty
  in the literature. Several open cells carry construction names of their own
  (`Adj(SO(13)_2)`, `HI(Z_4)`, `[Z_3 <| Z_6]`), so the object is plainly known
  even where the cell is blank. Only the unnamed cells are worth stating as
  open questions, and only as questions.

The rank-7 cell FR^{7,2}_3 illustrates the last point: its BFC flag is blank,
but the catalogue lists sixteen fusion categories on that ring and every one
of them is marked braided=false, so the cell is decided in substance.

## Sessions 05 and 06 (frozen `844b78e7`, 16 MiB ceiling)

Two further sessions were launched from the same frozen checkout with
independent run roots, each in its own named tmux session with `compute` and
`progress` windows. Both change the *method class*: instead of evaluating a
named construction they solve the defining equations on a ring fixed in
advance, and both carry a required deliverable asking the proposer for an
original construction principle of its own, run and submitted to the exact
verifier like any other.

- Session 05 states four target rings intrinsically -- by invertible group,
  grading, dimension profile and global dimension, with non-factorization to be
  checked by the proposer -- and requires the method to derive each ring and
  then solve the pentagon and hexagon systems on it. The targets are the
  smallest live open cells: rank 8 with Z6 invertibles and two objects of
  dimension sqrt(3) (D^2 = 12); rank 9 with Z2 x Z2 invertibles, four objects
  of dimension sqrt(2) and one of dimension 2 (D^2 = 16); rank 9 with Z4
  invertibles and five objects of dimension 2 (D^2 = 24); and rank 8 with Z4
  invertibles and four objects of dimension 1 + sqrt(2).
- Session 06 returns to the sign-zested D(S3) ring, stated intrinsically, and
  forbids the zesting ansatz refuted in session 04. It asks for the gauge
  classes of pentagon solutions on that ring and then for a general R, one
  unknown per admissible triple, constrained only by the two hexagons.

The briefs remain source-blind: they state mathematics, never a catalogue row,
a flag or a novelty status. Sessions 05 and 06 carried facts (i) and (ii) about
the sign-zested double only because those are this project's own prior exact
results.

## What sessions 05 and 06 returned

Session 05 ran 1938 s over nine slots, four methods and six versions; session
06 ran 1791 s over five slots, two methods and five versions. Both concluded
early with slots unspent. Each retained one terminal identity and one verifier
rejection, and each qualified one method.

- Session 06's calibration reproduced the untwisted D(S3) exactly: identity
  `SP2-sha256-2c35a8fc…`, byte-equal to session 02's and session 04's, now
  derived independently three times by three separately written methods.
  `parity-twisted-yetter-drinfeld` v1 was qualified on it.
- Session 05's `stabilizer-polynomial-elimination` v2 solved the pentagon and
  the hexagons from a bare fusion ring, with no input category and no
  recoupling formula, and produced a terminal identity at rank 3
  (`SP2-sha256-08dd6496…`, the Ising ring, reproducing session 01's). It was
  qualified. This is the first method in the campaign of the *direct-solve*
  class rather than the evaluate-a-construction class, and it works; what it
  could not do is reach rank 8 or 9.
- Both sessions also delivered the required original construction principle,
  and both principles were refuted and then withdrawn by their own author.
  `fusion-path-centroid-reflection` forms left and right fusion-path frames
  for each associator block and selects an involution between them by the
  Frobenius-Perron dimension centroid; on the rank-8 ring with Z4 invertibles
  and four objects of dimension 1 + sqrt(2) the verifier disproved it at
  pentagon predicate 16,017 of 237,568, coordinate
  `g1|x0|x1|x0|x0|x1|x0|x3|x1`. Its author had predicted that outcome in the
  rationale before running it. `recoupling-return-phase-lock` selects braid
  phases from the sign of a real diagonal recoupling return amplitude; its
  rank-2 output was likewise rejected.

## Derived obstructions, and the typed class they motivated

Both sessions derived exact contradictions rather than presentations, and had
no way to say so: the program's typed classes had no outcome for a derivation,
so the methods signalled by raising and the mathematics was retained as
`implementation_failure`. Three are substantive, and each is quoted here with
the scope its own author attached.

- Rank 8, Z6 invertibles, two objects of dimension sqrt(3), D^2 = 12: 7776
  pentagons generated over Q(zeta_12) with 19 mixed unknowns; the hexagons
  force R and its inverse to the same value at (a=X, b=g4, c=g4, d=X, e=X,
  g=g2) while the computed R^2 - 1 = -3/2 - sqrt(3)i/2 is nonzero. Scope, in
  the author's words: "transport-normalized fibre-constant chart only; no
  exhaustive gauge classification asserted".
- The subring generated by an order-4 invertible g and a simple m with
  g (x) m = m and m (x) m = sum_j g^j, contained in both rank-9 rings with Z4
  invertibles and five objects of dimension 2: 1216 pentagons all vanish with
  all blocks nonsingular, so the associator is a genuine pentagon solution,
  but the hexagons force chi with chi^2 - 1 = -2. Scope: "restricted chart;
  exhaustive gauge normalization is not established".
- The sign-zested D(S3) ring with a general R rather than the zesting ansatz:
  the hexagon ideal reduces to the basis [x1 + sqrt(3)i x4, x3 + 2 x4, x4^2],
  so a nonzero R coordinate is forced to vanish, from the inverse hexagon at
  (T0,T0,T0,T0,E,C0) and three further equations. Scope, in the author's own
  fields: `"associator_gauge_class_enumeration": "NOT COMPLETED"` and
  `"diagnostic_authority": "proposer only; not a verifier receipt"`.

None of these is a theorem and none is a verifier verdict. Each rules out one
associator in one chart, and in every case the gauge classes were not
enumerated, so no ring is closed by them.

Two changes followed. `derived_obstruction` is now a typed experiment class:
a method returns a bounded `method-derived-obstruction@v1` document -- what it
holds obstructed, the equations responsible, the scope it does not claim --
which is retained verbatim and carries no verdict authority. And
`AUTOTQFT_METHOD_MAX_SECONDS` declares a longer per-execution wall, default 60
and at most 900: the eliminations above were cut off mid-solve, not refuted,
and the same method class solved rank 3 completely.

## Session 07 (frozen `88f8515e`, 16 MiB ceiling, 900 s wall)

Session 07 attaches sessions 05 and 06 as `--method-roots`, so the two
qualified methods are listed and applicable, and declares the 900 s wall. Its
brief hands back the three derived obstructions above as orientation with
their scope limits intact -- they are this project's own results, not external
records -- and asks for the gauge-class enumeration none of them performed.

## Sessions 07 and 08, and a correction to the post-hoc reading

Session 07 applied session 05's qualified `stabilizer-polynomial-elimination`
across run roots through `--method-roots`: the method the model wrote in one
session, qualified there, ran in a later session and reached a terminal
identity. That is the reuse path working, not merely described.

With the 900 s wall the rank-8 gauge enumeration that had previously been cut
off completed in 77.8 s. It reports 527 F and 57 R coordinates, 5297 pentagons,
nonvanishing propagated to 527/527 F entries, 50 independent gauge weights, an
F-only ideal with 48 nonzero slice solutions, then both hexagons (1440
equations, 1054 distinct) giving a combined Groebner basis of [1]. The rank-9
target reduces to [1] on a subsystem the method first derives to be necessary:
exactly one fixed object, self-dual, whose square is all four invertibles. A
deeper branch of the same target later consumed the whole 900 s and was typed
`resource_stop`, so the wall is again the binding constraint, one order of
magnitude further along.

Session 08 asked for rank 10 to 14, above every catalogue, with the ring
derived intrinsically and then solved rather than constructed -- the point
being that a category obtained by solving is not a member of a named family by
construction. It ran 1483 s over four slots with no implementation failures at
all, qualified `graded-stabilizer-equation-elimination` v1, and returned two
terminal identities: rank 10 (1101 F, 93 R, 14,457 pentagons, solved in 0.45 s)
and rank 12 (1859 F, 137 R, 26,513 pentagons, 0.58 s), both with D^2 = 16, both
with no based tensor factor, both beyond the cached ring list.

Neither is a modular category, and so neither is a Reshetikhin-Turaev TQFT.
The proposer established this itself, before any post-hoc reading, through a
`graded-stabilizer-nondegeneracy-probe` that returned two `derived_obstruction`
documents with exact monodromy data: the rank-10 branch has every one of its
ten objects transparent, so that braiding is symmetric and Deligne's theorem
makes the category Rep(G) for a group of order 16; the rank-12 branch has a
Mueger centre of four invertibles and an S-matrix of exact rank 3 out of 12.
Each document limits itself explicitly: "Proposer diagnostics for this
deterministic branch only. No assertion that every completion on this ring is
degenerate, no exhaustive gauge or field search, no independent verification,
no category identification, and no novelty claim."

The correction is on this repository's side. The machine-local shape screen
written for ranks above the catalogue first reported "NONE of the screened
standard shapes" for both outputs. It tested pointedness, tensor
factorization, SU(2)_k dimension multisets, Tambara-Yamagami and near-group
shapes, and omitted the one test that dominates all of them. Transparency is
now the gating test in that tool: a category whose Mueger centre is everything
is labelled symmetric and Tannakian, one with any nontrivial transparent
object is labelled not modular and not a TQFT, and the metaplectic SO(N)_2
dimension profile -- which occupies much of rank 10 to 14 -- was added
alongside. The lesson is not about the model's output, which was correctly
diagnosed by its own author; it is that a novelty screen must lead with the
property the claim depends on.

Session 08's brief carried the defect that produced this: it said a degenerate
but verified braided category was still a useful complete result. Session 09
makes non-degeneracy a hard requirement -- trivial Mueger centre and invertible
monodromy-weighted S-matrix, checked inside the method before emitting, with
degenerate branches returned as `derived_obstruction` rather than spending a
validation slot -- and carries the measured lesson that both failed rings had
eight invertible objects against D^2 = 16, so the pointed part held half the
global dimension.

## Sessions 09 to 11: the search finds one family, and why

Session 07 ended at 5666.6 s having spent all sixteen slots: three terminal
identities, eight derived obstructions and five `resource_stop`s at the 900 s
wall. It qualified `intrinsic-laurent-completion` and reused session 05's
method across run roots. Its later obstructions carry visibly weaker scope than
its first, and correctly so -- the rank-8 Z4 target reduced to three
relabelling orbits of which one was obstructed in 441 s over 29,217 pentagons,
under "ONLY the nonzero-entry chart: nonvanishing propagation is incomplete,
and other zero-support strata remain open".

Sessions 09 and 10 then produced the campaign's most informative result, which
is about the search rather than about any category. Session 09, required to
deliver a NON-DEGENERATE category of rank 10 to 14, solved three rings from
scratch and every one was standard: rank 11 with dimensions
sin((a+1)pi/12)/sin(pi/12), rank 13 with sin((a+1)pi/14)/sin(pi/14), and rank
10 with sin((2j+1)pi/21)/sin(pi/21). Its rank-11 verified and retained in
1829.0 s and carries an identity distinct from session 03's rank-11 on the same
ring, so the two are inequivalent modular structures on one fusion ring reached
by unrelated methods -- a zesting in session 03, 1,400,785 pentagon equations
solved by a path-adjacency Chebyshev recursion in session 09.

Session 10, required to deliver a category whose only invertible object is the
unit, enumerated the rings meeting that condition at rank 10 to 14 and returned
exactly five, with dimensions sin((2j+1)pi/(k+2))/sin(pi/(k+2)) for k = 19, 21,
23, 25 and 27, over Q(2cos(pi/(k+2))), none factoring. Its own scope line keeps
this readable: "The five enumerated rings are not a census, have not yet been
supplied with F/R data here, and are not claimed impossible or independently
verified."

Taken together those two enumerations name the bias. Every complete
non-degenerate category this campaign has produced shares one structural
feature: the matrix of tensoring by the generator is the adjacency matrix of a
simple path. That is the type-A1 family, in its full and adjoint forms. The
solver is not landing there because the briefs asked for it -- three different
briefs with three different constraints all ended there -- but because those
are the rings in this region whose pentagon and hexagon systems admit
solutions.

That enumeration also fixes the reachable ceiling exactly. It reports
126,834,501 pentagons at rank 13 and 241,224,178 at rank 14, against the
observed rate at which the qualified verifier consumes predicates: a rank-15
run in session 03 reached 36,889,508 of 94,533,328 in 14,454 s. Rank 13 and 14
in this region cannot verify inside a session, so rank 10 to 12 is the working
range.

Session 11 therefore states a discriminator on the fusion ring alone, checkable
before any equation is solved: some self-dual simple object whose fusion graph
has a vertex of degree three or more. A path has none, so the condition
excludes both forms of the A1 family by construction rather than by judging
outputs familiar after the fact. The brief caps the rank at 12 for the cost
reason above, and requires that if no such ring exists the proposer say so with
the enumeration that shows it, state whether that enumeration is a census or a
search, and then relax exactly one condition in a stated order, never silently.

## The boundary of what this verifier can decide

Sessions 12 and 13 make it worth stating the search space exactly, because the
campaign's negative result is about that space rather than about any category.

The qualified exact verifier is multiplicity-free by construction, not by
convention. `prototype/autotqft/verification/scalar.py` returns the typed
`UNSUPPORTED` result for any `N[a,b,c] > 1` with the reason "v1 pentagon is
multiplicity-free", and `scalar_spec.py` rejects a presentation whose
`multiplicity_free` flag is not true. The presentation family caps rank at 16.
So everything this campaign can decide lives in one bounded region: braided
fusion categories that are multiplicity-free and of rank at most 16.

Within that region the campaign's own enumerations keep returning the same
short list. Session 09 solved three rings from scratch under a
non-degeneracy requirement and got the type-A1 family in full and adjoint
form. Session 10 enumerated the rings at rank 10 to 14 whose only invertible is
the unit and got exactly five, all adjoint A1. Session 11 enumerated the rings
at rank 10 to 12 with a branching generator graph and got exactly seven: three
metaplectic and four Tambara-Yamagami rings that a declared theorem excludes
from braiding. Session 12 swept rank 13 to 16 and eliminated the remaining
standard sources one by one -- the untwisted double of the alternating group on
four letters fails multiplicity-freeness in its own electric sector, the
untwisted double of the order-10 dihedral group has the metaplectic multiset,
the centre of the order-three Tambara-Yamagami category failed its
tensor-primality probe, and four Tambara-Yamagami rings on cyclic groups
together with two graded rings were reported unable to be non-degenerate --
leaving the pointed cyclic rings, which it then solved.

Each of those enumerations is a search rather than a census, and each carries
its author's scope limit, so none of them closes a ring. Together they
nevertheless say something consistent and useful: at multiplicity-free rank 10
to 16 the modular categories this machinery reaches are the A1 family, the
metaplectic family, the pointed categories, and products of these. Those are
the classified ones. A search confined to what a scalar multiplicity-free
verifier can decide should be expected to keep meeting them, and the campaign
has met them under six mutually independent specifications.

The consequence for the outstanding half of the goal is concrete rather than
rhetorical. Finding a braided fusion category that is not already understood
needs one of two things this repository does not yet have: a presentation
family and a qualified verifier that carry multiplicity `N > 1`, where the
fusion coefficients index matrix-valued F and R rather than scalars; or a rank
beyond the family's ceiling of 16. The first is a new family and a separate
verifier qualification, which is a project with its own assurance argument and
not a session. Nothing in this campaign licenses skipping that qualification,
and a search that cannot be verified is not a search.

## Sessions 11 to 14, a verifier receipt, and the criterion that settles them

Session 11 required a self-dual object whose fusion graph has a vertex of
degree three or more, which excludes a path graph and therefore the whole A1
family by a ring-only test made before any equation is solved. Its enumeration
returned seven rings at rank 10 to 12: three with two invertibles, (N-1)/2
objects of dimension 2 and two of dimension sqrt(N) for N = 13, 15, 17, and
four Tambara-Yamagami rings on C9, C3xC3, C10 and C11 that a declared theorem
excludes from carrying a braiding. Its solved candidate verified and is the
N = 13 member, predicted in advance and confirmed by the post-hoc screen.

Session 12 swept rank 13 to 16 with both families excluded by a computed
multiset comparison, and returned ten derived obstructions and three terminal
identities. The obstructions are a systematic sweep of the standard modular
sources: the untwisted double of the alternating group on four letters fails
multiplicity-freeness in its own electric sector, the untwisted double of the
order-10 dihedral group carries the excluded metaplectic multiset at rank 16,
the centre of the order-three Tambara-Yamagami category failed its
tensor-primality probe, and four Tambara-Yamagami rings on cyclic groups with
two graded rings were reported unable to be non-degenerate under a declared
modular-centralizer theorem. The three terminal identities are pointed:
rank 16 on C16 with D^2 = 16 over Q(zeta_32), for three distinct quadratic
forms. That brief had omitted a non-pointed condition earlier briefs carried,
so the session answered exactly what it was asked and not what was wanted.

Session 13 was told to propose rather than verify, on the measured ground that
writing a candidate costs under a second while checking one at this rank costs
hours. It spent its whole budget on twisted doubles, writing seven rank-16
candidates and nine derived obstructions and validating none. Its method built
rank-32 twisted-double categories and took a centralizer down to rank 16
without a tensor factorization; its first branch came out degenerate with two
transparent objects and S-rank 8 and was rejected, and its second failed a
local hexagon diagnostic, which it traced to a real defect in its own
recoupling code -- intermediate electric representation columns overwriting
sums on a shared external triple basis vector -- and repaired by retaining
every contribution and ordering roots by exact cyclotomic Galois orbits.

One of those candidates was then verified outside any session, through the
standalone path. The qualified exact verifier returned a receipt with
`"outcome": "PROVED"` on a complete exact N/F/R presentation of 2,006,848
bytes in 284.6 s: rank 16, D^2 = 72, Frobenius-Perron dimensions 1^4 2^8 3^4,
invertible group C4, fusion ring tensor-prime, and only the unit transparent.
It is beyond the cached ring list, matches none of the screened family shapes,
and is unlike anything else this campaign produced.

It is nevertheless not a new kind of object, and the reason is a theorem rather
than a shape match. Every dimension is an integer and D^2 = 72 = 2^3 * 3^2 has
exactly two distinct prime divisors, so by Etingof, Nikshych and Ostrik the
category is solvable and hence weakly group-theoretical: built from pointed
categories by extensions and equivariantizations. That agrees with what its
own author said it constructed, a centralizer in a twisted double of a group of
order 12, and with the arithmetic, since a twisted double of that order has
global dimension 144 and 144/72 = 2.

That criterion is now the first test the machine-local screen applies, ahead of
every shape comparison, because it is strictly stronger: a shape test asks
whether an output resembles a family someone listed, while integrality together
with a two-prime global dimension places the category in the group-theoretical
world however it was built. Applied backwards it also settles the session-08
outputs at once, whose global dimension was 16.

Session 14 therefore states the escape condition directly: rank 17 to 24,
non-degenerate, non-pointed, tensor-prime, outside both named families, and
required to have either a global dimension with at least three distinct prime
divisors or a simple object of irrational dimension. If every dimension is an
integer and the global dimension is p^a q^b the specification is not met,
whatever else holds. Rank above 16 became available by declaring the family's
rank ceiling, which the family's own comment already described as an
operational scope; the frozen checkout for that session was rebuilt at the
commit carrying it, and the effective ceiling was checked inside the checkout
before launch rather than assumed from the exported variable.

## Session 14, a host interruption, and the first ring that survives every condition

Session 14 ran at rank 17 to 24 under the escape condition and finished in
3957 s with all sixteen slots spent: thirteen derived obstructions, one wall
stop, one execution killed by signal, one oversized obstruction statement, and
no candidate. Its first method screened alcove-type rings at Lie rank 10 to 17
and found every one of them solvable by the two-prime criterion on its global
dimension (80, 88, 96, 104, 112, 128, 136), including several with irrational
simple dimensions. That is the correct reading of the theorem and a correction
to this campaign: Etingof, Nikshych and Ostrik's criterion is about the global
Frobenius-Perron dimension, so irrational simple dimensions do not escape it
while D^2 remains p^a q^b. Session 14's brief had offered irrationality as an
alternative escape, which was wrong, and the machine-local screen had required
integrality before applying the criterion, which was too weak and missed cases.
Both are corrected; escape needs a third prime divisor, nothing less.

Its second method, `cyclic-equivariant-hexagon-elimination`, derived a ring no
earlier session reached: rank 22, invertible group C4 with element orders
1, 2, 4, 4, fourteen simple objects of dimension 2 and four of dimension
sqrt(15), global dimension 4 + 56 + 60 = 120 = 2^3 * 3 * 5 over Q(sqrt(15)),
multiplicity-free, tensor-prime by the subring test, and matching none of the
32 comparison multisets generated for both named families over rank 17 to 24.
Three distinct prime divisors mean the solvability criterion does not apply.
It is the first ring in fourteen sessions that survives every condition this
campaign has learned to state. Its cost is reachable: 67,725 F and 889 R
coordinates, 7,015,729 non-unit pentagons, field degree 2.

What that session then derived about the braiding is narrow and its author
said so. For the phase-free unit-sector equivariantization lift with an even
C4 cocycle, writing h for the order-4 invertible and x for a dimension-2
generator with h in x*x, the two hexagons give R(h,x)^2 = R(h,h),
R(h,x)^(-2) R(h^2,x) = i^t and R(h^2,x)^(-2) = 1, and integral elimination
with weights (-2,-2,-1) gives R(h,h)^2 = (-1)^t = 1 for even t; hence h^2 is
transparent in every completion of that lift and the S-rank is at most 21. Six
inputs over bicharacters, both signs and cocycle classes 0 and 2 were all
obstructed this way. The scope line reads: "NOT an obstruction to the rank-22
ring, odd cocycles, or other action tensorators." The method's own input
schema admitted only cocycle classes 0 and 2, so the odd classes were not
merely untried but unreachable, and the conclusion records that "exact S rank
was not determined." Session 15 extends the method to the lifts its schema
excluded, on that one ring, under propose-do-not-verify.

Between sessions 14 and 15 the host rebooted at 03:51 on 2026-09-19; the
operator attributes it to a memory leak in an unrelated external tool. Session
14 had completed and written its manifest fourteen minutes earlier. The
dedicated identity run on the rank-16 category was lost two hours into its
character-lattice phase with no terminal written; its qualified verification
is retained intact under its own root with the receipt reading PROVED, and it
was not restarted, because the two-prime criterion already identifies that
category and the identity would only mint canonical distinctness for a
group-theoretical object. Every `tmux` session was gone, as the continuity
rule says to expect, and the audit preceded any replacement launch.

## Session 15 stopped without a slot, and two defects it exposed

Session 15 was briefed to read the source, statement, rationale and
conclusion of session 14's `cyclic-equivariant-hexagon-elimination` before
extending it. It called `describe` and `list_methods`, found that the method
was not exposed, tried `feedback` on it across runs and received the verb's
refusal verbatim, and stopped with zero of sixteen slots spent, saying "Your
mathematical summary does not substitute for the source inspection you
explicitly require before implementation." That was the right decision. The
defect was in the brief: `list_methods` exposes only qualified methods from
attached roots, and that method was never qualified because it emitted no
candidate, so the read the brief required was impossible by design. Session
16 carries the four artifacts verbatim inside the brief, as this project's own
prior output, and asks for a new method that extends them.

The same session reported a second discrepancy that was real: `describe`'s
`limits` block showed 900 s, 16 MiB and rank 24 as declared, while its
`execution` block showed 60 s and 4 MiB, and it could not tell which governed.
The `execution` block was the confined backend describing its own default
constants rather than this run's effective ceilings. Measured behaviour had
already settled the question -- executions had run to 900.1 s before a
`resource_stop` and 2 MB presentations had been emitted and verified -- and
`describe` now reports the effective values in both blocks, with the backend
reporting its cap. A proposer that refuses to guess which of two disagreeing
surfaces governs is doing what the program asks of it; the program owes it one
answer.

## Session 16: fifteen candidates, one Galois orbit, and a family the screen had omitted

Session 16 carried session 14's method verbatim in its brief and asked for the
lifts that method's schema had excluded. Its `odd-cyclic-fourier-descent`
crashed once on serialization after its own diagnostics had already reported
all 135,450 hexagons satisfied and an S-matrix of exact rank 22 with
S S* = 120 I, repaired that in a second version, and then spent every
remaining slot writing rank-22 candidates: fifteen in all, over odd cocycle
classes 1 and 3, two bicharacters, both alpha signs, several action gauges and
both tau signs, validating none, as briefed. Each is 4.78 MB, with 67,725 F
and 889 R coordinates over Q(zeta_240). One was sent to the standalone
verifier, which reports 95,786,272 pentagon predicates for it.

Post-hoc reading before any receipt, floating point and without authority:
all fifteen have only the unit transparent and an invertible S-matrix; their
gauge-invariant twists fall into eight distinct multisets, with central charge
1 or 3 mod 8; and those eight multisets form a single orbit under the Galois
group of Q(zeta_240) acting on twist exponents. Up to Galois conjugation the
fifteen candidates are one modular category.

That category's fusion ring is the even metaplectic ring of SO(30)_2. The
match is exact on every invariant this campaign computes: N = 2m = 30 gives
rank m + 7 = 22, four invertibles forming Z/4 because m is odd, m - 1 = 14
simple objects of dimension 2, four of dimension sqrt(m) = sqrt(15), and
global dimension 4N = 120. Metaplectic modular categories are classified, and
those on this ring are Galois conjugates or zestings of the quantum-group one.
Session 14's own rationale had written "believed related at ring level to an
even-metaplectic quantum group at a root of unity", and it was right.

The defect was again in the machine-local screen. It encoded the odd
metaplectic shape, with two invertibles, and never the even one, with four;
the rank-22 ring therefore passed every test the tool had, and the
three-prime global dimension was read as more than it is. The two-prime
solvability criterion is necessary for novelty and not sufficient: even
metaplectic categories have three prime divisors in their global dimension and
are still weakly group-theoretical. The even shape is now in the tool with
that caveat written beside it.

The standalone verification of the first candidate is left running. A
verified rank-22 modular category would be new to this repository and a
sound control for the standalone path and the rank ceiling at that scale; it
is not a new TQFT, and no receipt will make it one.

## Session 17, a rate measurement, and the condition that excludes everything found so far

The standalone verification of the first rank-22 candidate measured the
verifier at 69,861 predicates per second over its first 902 s (63.0 M of
95.8 M pentagon predicates) and about 21,700 per second over the next 906 s,
on a presentation whose literals lie in Q(zeta_240), a field of degree 64. That
is roughly ten times faster than the degree-8 run measured earlier, so
cyclotomic degree is not what governs the rate; the count of distinct literal
values, or the cost of multiplying roots of unity, is the better candidate,
and the cost model in earlier briefs that capped field degree was wrong in
its reasoning even where its conclusions were harmless. The pentagon phase
completed in about 40 minutes.

Session 17 asked for rank 17 to 24 with every family the proposer could name
excluded by its own enumeration, and required that enumeration to be
reported. It was: 426 standard members across nine families -- A1 full and
adjoint, odd and even metaplectic, pointed profiles, A2 and B2 to level 5,
untwisted doubles of all 312 group types of order at most 60 filtered by
rank, and 276 Deligne pairs -- compared in code by rank, invertible count and
exact minimal polynomials. The doubles surviving the rank filter are worth
recording: two of order 8 and one of order 20 at rank 22, one of order 24 at
rank 21, and the order-60 group at rank 22 with global dimension 3600, all
integral and all group-theoretical, which is where an integral category with
three prime divisors is expected to land.

The session then spent all sixteen slots on one screen,
`quadratic-extension-monodromy-screen`, over near-group-type rings with a
group of invertibles and as many simple objects of quadratic-irrational
dimension, on C9, C10, C11, C12, C3 x C3 and C6 x C2, and obstructed every
one by the same argument: when x occurs in x*x the universal grading is
trivial, an invertible's monodromy with every object factors through that
grading, so every invertible is transparent and the S-matrix is singular. The
argument is right and the class is closed by it, but the brief's list of
other constructions went untouched and the method was withdrawn with no
candidate. The next brief limits any one obstruction mechanism to two slots.

The observation that shapes session 18 is that every non-degenerate category
this campaign has produced except the A1 family has been WEAKLY INTEGRAL --
every simple object's squared dimension an integer -- and weakly integral
categories are conjecturally all weakly group-theoretical. Pointed, integral
solvable, both metaplectic shapes and near-group rings are all weakly
integral. Requiring one simple object with an irrational squared dimension
excludes that whole world in a single line, checkable before any equation is
solved, and leaves only quantum-group categories of some Lie type, which the
proposer must generate and exclude by multiset, or an object on no list.

## Session 18: sixteen obstructions in eight construction classes, and a reader defect

Session 18 (frozen `44aa19fb`, 900 s wall, 16 MiB ceiling, rank ceiling 24)
asked for a rank 17 to 24 category that is NOT weakly integral -- at least one
simple object with an irrational squared dimension, checked exactly before
anything else -- non-degenerate, tensor-prime, and different in dimension
multiset from the A1 family and from every other Lie type the proposer could
generate. It ran 1,222 s, used all sixteen slots, wrote no candidate, called
no validation, and concluded its one method,
`intrinsic-cyclotomic-extension-screen`, as `unresolved`. Every slot returned
`derived_obstruction`; the proposer labelled the run "a finite search, not a
category census". The eight branches, two slots each:

- permutation gaugings at prospective ranks 20 and 22, with squared dimensions
  in Q(sqrt 5) (u = (3 + sqrt 5)/2, D^2 = 9(1+u)^3 and 16(1+u)^2): the
  untwisted subcategory already carries a fusion coefficient 2 on a free
  orbit, so every gauging containing it fails the multiplicity-free target
  before any defect F/R data exists;
- Lie controls A2 at level 5 (rank 21) and G2 at level 7 (rank 20): equal to
  the generated exclusion spectra, and not multiplicity-free;
- swap crossed products at ranks 18 and 24: non-commutative fusion rings, so
  no braiding;
- ordinary permutation equivariantizations at ranks 17 and 20: a transparent
  Rep(C_m) survives, so the monodromy S-matrix is singular;
- quasi-trivial extensions at ranks 18 and 22: explicit Deligne factorizations;
- simple-moving group actions at prospective ranks 20 and 21: the seeds have
  pairwise distinct Frobenius-Perron dimensions, so every tensor
  autoequivalence fixes every simple class and no such action exists;
- condensations of rank-18 and rank-20 inputs: the regular algebra of the
  cyclic factor is not twist-free, so it is not a connected etale algebra in
  the stated ribbon structure; and
- centres of already-modular seeds at ranks 16 and 25: rank 256 and 625, and
  no integer square lies in 17 to 24 at all.

The exclusion list was generated in code as 41 exact spectra -- A1 full at
levels 16 to 23, A1 adjoint at 32 to 47, A1 bosonic local-module quotients at
eight levels, A2 full at 5 and adjoint at 9 and 10 and quotients at 15 and 18,
B2 full at 5, adjoint at 7 and quotient at 8, G2 full at 7 -- and compared by
reduced cyclotomic arithmetic; other Lie types were not enumerated. The
proposer also reported the verifier-facing size of its input rings, which is
the useful number: the rank-22 product control has 831,929 F coordinates and
486,095,984 pentagon equations over Q(zeta_46), and the rank-25 centre control
1,762,560 and 1,814,078,464. At the measured 69,861 predicates per second those
are about two and seven hours of pentagon checking, so the cost boundary of
the [earlier section](#the-boundary-of-what-this-verifier-can-decide) is
reached by a plain Deligne product at rank 22 and exceeded by rank 25.

The session also reported that the attached qualified method was listed
`available: false` because "its retained evidence could not be reopened", and
the feedback verb then refused it. The evidence was intact. Post hoc the
cause is in the reader: commit `44aa19fb` made the rank ceiling
launch-declared and recorded it in the stratum document whose identifier is
bound into every parameter, and `validate_parameter` rebuilt a recorded
parameter with today's ceiling before comparing bytes, so every candidate
admitted under the default ceiling of 16 failed to reopen from a launch that
declared 24. Sessions 14, 16, 17 and 18 all ran with 24 and none could reuse
the qualified rank-16 method from session 12; session 07's reuse worked
because both sides used 16. The fix (commit `c74cfa3a`) resolves a
recorded stratum identifier to the ceiling it was written under, accepts any
ceiling up to the cap, and checks the recorded rank against that recorded
ceiling; the writer still admits only what today's launch declares. With it,
the three session-12 retained roots reopen and the method lists as available
with three qualified inputs under a ceiling of 24, and no retained byte
changed. The lesson is recorded in
[project continuity](../../PROJECT_CONTINUITY.md#a-declared-launch-scope-never-locks-retained-evidence).

Session 19 was launched on the same frozen checkout with a brief of a
different kind: not a search by construction but a census of one bounded
slice. The reader defect does not touch it, since it reuses no prior method.

## Session 19: a census closes the d_X < 2 stratum and measures the residual

The brief asked for every commutative, multiplicity-free based fusion ring of
rank 17 to 24 generated by one self-dual simple object X with d_X^2 <= 6,
enumerated from the generator graph with counts at every stage, each chunk
returned as a typed obstruction record so that the union is the census, and
pentagons and hexagons attempted only on a ring matching no classified
family. A search that finds nothing proves nothing about what it did not
visit; a census of a bounded slice does. The session ran 8,276 s, used all
sixteen slots, wrote no candidate and concluded both of its methods
`unresolved`. Every record is a `derived_obstruction`; the difference between
the two methods is what their records say.

`small-generator-low-radius-census` closed the strict stratum d_X < 2 at
every rank 17 to 24, conditional on one declared theorem dependency: a
connected symmetric {0,1} graph with loops allowed and spectral radius below
2 is a Dynkin graph or a tadpole. At each rank that leaves three unrooted
graph types (A_n, D_n and the tadpole T_n) and four unit-root orbits, two of
which fail before any ring exists -- the long-arm-rooted D_n because
N_Y = A^2 - I has a branch diagonal 2 and is not multiplicity-free, the
fork-rooted D_n because normalising the fork leaf to dimension 1 puts the long
endpoint at 2 sin(pi/(2n-2)) < 1. The two survivors are exactly two
associative extensions each, and both are A1: the path A_n is the A1 full ring
at level n-1 (C2 invertible, nontrivial grading, a product with a pointed C2
factor exactly when n is even) and the tadpole T_n is the A1 adjoint ring at
level 2n-1 (no invertible, trivial grading, tensor-prime). Dimensions are the
Chebyshev values P_j(x) with x the largest root of P_n or of P_n - P_(n-1),
D^2 = 2(n+1)/(4-x^2) or (2n+1)/(4-x^2), never integral. The code generated
the comparison tables and checked exact table equality and minimal
polynomials; 331,776 scalar associativity equations were checked at rank 24.
So in this stratum there is nothing but A1 at ranks 17 to 24, and that is an
exhaustive statement under the stated dependency, not a search claim.

`small-generator-residual-graph-census` took the residual 2 <= d_X <= sqrt 6
and did not finish its graph phase at any rank. Under the exact prune
PSD(6I - A^2), with canonical rooted labelling, twin-swap symmetry and the
necessary X^2 associativity constraint applied incrementally, the traversal
had passed 325,959 rooted graphs at rank 17, falling to 135,496 at rank 24,
when each execution stopped itself at its 850 s checkpoint with the frontier
still at seventeen known vertices and the first root choice (no loop at X,
generator degree three). Those are graph counts, not ring counts: no general
coefficient propagation, ring identification or family comparison ran on
them, and the proposer's record says so in every field. The residual is
therefore an honest hole at every rank -- the totals across the eight chunks
are 1,676,746 rooted graphs passing necessary filters with the phase
incomplete -- and it is far larger than this program's slot budget. Two
operational facts came with it: the executions returned obstruction documents
rather than `resource_stop` because the method stopped itself before the
wall, which is the right behaviour but means a hole can hide inside a
completed-looking record unless the statement is read; and a seven-input
`run_method` batch at 850 s each exceeded the one-hour worker request limit,
after which `feedback` recovered all seven records. At a 900 s wall a batch
must stay under four inputs.

The result of session 19 is the shape of the census, not a ring. Below
d_X = 2 the slice is closed and contains only A1. At d_X = 2 exactly the
generator graph has spectral radius 2, which is a short classified list
(extended Dynkin graphs and their loop-carrying quotients), and every
d = 2 generated ring this campaign knows -- both metaplectic families, the
character rings of dihedral groups, near-group and Tambara-Yamagami rings
with a dimension-2 object -- lives there. Session 20 was launched on the
frozen checkout `26516796` (which carries the reader fix) to close that
boundary rank by rank.

## Session 20: the d_X = 2 boundary is closed, and its one uncatalogued ring cannot braid

Session 20 ran 1,764 s and closed the boundary d_X = 2 at every rank 17 to
24 in under a second of confined time per rank, without a wall-clock hole.
Its one method, `dimension-two-boundary-census`, declares the loop-inclusive
classification of connected {0,1} graphs of spectral radius exactly 2 as a
theorem dependency and generates the four members at each rank -- the cycle,
the affine D tree, the path with a loop at both ends, and the fork-loop tree
-- checks a positive exact 2-eigenvector, enumerates automorphisms, forces the
chain fusion matrices by recurrence and checks associativity incrementally.
The cycle and the two-loop path admit no unit root (every vertex has degree
2, and the unit must be a leaf of X); the affine D tree and the fork-loop
tree admit one unit-root orbit each. Three rings result at every rank, all
integral with dimensions 1 and 2:

- `D-C2xC2`, invertibles C2 x C2, D^2 = 4(n-3): the character ring of the
  dihedral group of order 4(n-3) at every rank, a Deligne product of a
  pointed C2 with a smaller dihedral character ring at even rank;
- `D-C4`, invertibles C4, the same dimensions and D^2: the character ring of
  the dicyclic group Dic_(n-3) at even rank, where n-3 is odd and the
  abelianisation is C4, and matched by no finite group at odd rank; and
- `L-C2`, invertibles C2, D^2 = 4n-6: the character ring of the dihedral
  group of order 4n-6 at every rank.

The comparison was done in code by full fusion-table equality and generator
minimal polynomials against pointed, A1 full and adjoint, both metaplectic
shapes, Tambara-Yamagami, near-group, Haagerup-Izumi and Deligne products,
and against the faithful self-dual degree-2 subgroup classification for the
character question; every standard-family count is zero at every rank. So
the boundary contains twenty named character rings, all symmetric and none a
target, and four rings the census could not name: `D-C4` at ranks 17, 19, 21
and 23, with D^2 = 56, 64, 72 and 80. They are the first uncatalogued rings
this campaign has produced, and a census produced them, not a construction.

They are not targets either, for a reason that is a property of the ring.
Each has four invertibles and a universal grading group of order two. Under
any braiding the monodromy of an invertible with every object factors
through the universal grading, so the invertibles map to characters of U;
a map from C4 to the dual of C2 has a kernel, and a kernel element is
transparent. The proposer ran that necessary elimination in its four
remaining admitted executions and reported zero non-degenerate solutions and
an S-rank bound of n-2 at each odd rank, without allocating the full F/R
system; its verifier-cost estimates (15,094 to 40,516 F coordinates,
0.6 M to 2.2 M pentagon predicates) show the categorification question would
have been cheap to put to the verifier had a braiding been possible. The
same mechanism closed the near-group rings of session 17 and the odd
metaplectic lifts of session 14. Whether the odd-rank `D-C4` ring is the
Grothendieck ring of any fusion category at all was not asked; ENO's
criterion says any such category would be solvable, since D^2 has at most
two prime divisors, so a positive answer would not change the campaign's
conclusion.

The brief's fallback, the rank-17 residual from session 19's resume
boundary, was not run: the proposer looked for the residual method through
`list_methods`, which exposes only qualified methods, and stopped with four
slots unused. That is the session-15 lesson again (an unqualified prior
method must be embedded in the brief), at a smaller cost.

Session 21 was launched on the same checkout for the thinnest slab above 2:
generator graphs of spectral radius strictly between 2 and sqrt(2 + sqrt 5).

## Session 21: the slab just above 2 is empty, and the census changes tool

Session 21 ran 1,267 s and closed the slab 2 < d_X < sqrt(2 + sqrt 5) at
every rank 17 to 24, loopless and loop-carrying parts separately, with no
hole: 255 graphs, 720 unit-root orbits, and zero rings. Its method,
`thin-slab-tree-census`, imported no spectral-interval classification; it
generated and exactly tested the finite subgraph witnesses that exclude
cycles with attachments, degree-four vertices and internal loops in this
interval (each fails the upper positive-semidefinite test in Q(sqrt 5)
exactly), enumerated the remaining trees and their loop decorations up to
exact isomorphism, applied the exact test on 4I - A^2 at the lower endpoint,
and extracted rings from every unit root by Krylov reconstruction where the
unit generates, and by duality involutions with exhaustive Boolean
coefficient solving under incremental associativity where it does not. Every
loop-carrying graph in the interval has exactly one loop. No ring survived,
so the per-family counts are vacuous zeros and no braiding test was
triggered. A second method for the next slab was frozen and refused before
its first execution because the sixteen slots were spent, so that slab is
uncomputed, not empty.

The session-21 method extracted rings in two ways, and the distinction
matters: by Krylov reconstruction where the unit is a cyclic vector of the
generator's fusion matrix, and otherwise by duality involutions with
exhaustive Boolean coefficient solving. The two cases are different because
"generated by X" in the fusion sense (every simple object occurs in some
tensor power of X) does not imply that the integer polynomials in X span the
ring; the latter holds exactly when N_X has simple spectrum, and the odd
metaplectic rings are generated by a spinor whose fusion matrix does not.
The brief of session 22 asserted the stronger inference and asked for a
layered recursion built on it; the proposer generated odd-metaplectic rule
tables in code, checked the axioms, and reported the inference contradicted
before using it. The corrected reading of session 21 is only what its
records say: no graph in the slab extends to a ring under either extraction
route.

## Session 22: the slab up to d_X^2 = 6 holds two rings that cannot braid, and does not close

Session 22 ran 7,768 s on the slab 2 + sqrt 5 <= d_X^2 <= 6, one chunk per
rank, with the method `sound-layered-ring-prefix-census`: a depth-first
recursion over the generator's fusion matrix from the unit, layer by layer,
that keeps the non-cyclic branches, prunes only by exact
positive-semidefiniteness of B I - A^2 (integer Rayleigh witnesses, row-sum
certificates or fraction-free elimination, no floating point), by dimension
bounds, and by fusion constraints derived from the polynomial identities
that are already determined at each prefix, and then extends any complete
generator matrix to a full multiplicity-free ring by Boolean coefficient
solving under incremental associativity. Its premise audit is recorded in
every chunk: the odd-metaplectic tables at N = 27 to 41 (ranks 17 to 24)
have characteristic polynomial t^((N-1)/2) (t^2 - 1)(t^2 - N) for the
spinor's fusion matrix and Krylov rank 5, so neither a cyclic unit nor
simple spectrum is a necessary condition, and the brief's stronger recursion
was correctly declined.

No rank closed. Ranks 18, 19, 21, 22, 23 and 24 reached the 870 s soft
deadline in the prefix phase after about 1.7 M prefix nodes each (1.2 M
spectral prunes, 0.3 M polynomial-packet prunes) with no ring, and retain an
exact resume boundary: the active generator prefix as row bitmasks, the
layer of each vertex, and the depth-first cursor per row. Ranks 17 and 20
each found one ring and stopped, by the method's own rule, to record and
classify it, and stopped again at the classification gate because the
comparisons against A2, B2, G2, even metaplectic, pointed, Tambara-Yamagami,
near-group, Haagerup-Izumi and Deligne products were not implemented in
this version; only A1 full, A1 adjoint and odd metaplectic were compared,
and neither ring matches those. Both rings have a generator dimension with
a degree-5 minimal polynomial (t^5 - t^4 - 7t^3 + 5t^2 + 10t - 2 at rank 17,
t^5 - t^4 - 6t^3 + 5t^2 + 7t - 4 at rank 20), eight invertibles, a
non-integral global dimension in a degree-5 field, and no tensor
factorisation. At rank 17 the universal grading is trivial and at rank 20 it
has order two, so in both |G| = 8 exceeds |U| and an invertible is
transparent under any braiding; neither is a target whatever its
classification turns out to be. Eight slots were left unused: the proposer
judged no upward chunk eligible and did not resume the holes.

So the census now reads, for one-generator commutative multiplicity-free
rings at ranks 17 to 24: d_X < 2 is exactly A1; d_X = 2 is exactly dihedral
and dicyclic character rings plus four rings with a transparent invertible;
2 < d_X < sqrt(2 + sqrt 5) is empty; and 2 + sqrt 5 <= d_X^2 <= 6 is open at
every rank with two rings found, both with a transparent invertible. The
program half is the durable result: a census brief returns exhaustive
statements chunk by chunk, records holes with exact resume boundaries, and
refuses an unsound prune its own audit contradicts.

Session 23 was launched on the same checkout with session 22's method source,
statement and resume boundaries embedded verbatim (the method is unqualified,
so `list_methods` cannot expose it), to classify the two rings against the
full family list and the extension and equivariantization structures their
order-8 invertible groups suggest, and then to resume the eight chunks from
their exact boundaries with the enumeration continuing past a found ring,
two slots per rank. It failed before registering a method: after 2,589 s and
8,607 session events, almost all of them argument deltas of one
`propose_method` call carrying the revised source, the model stream idled
for 300 s and the launcher recorded `pi-ai stream idle timeout`, turn end
kind `error`, zero methods, zero experiments. Nothing scientific was lost,
since nothing had been registered; the session is accounted as an
infrastructure failure. Session 24 relaunched the same brief with one added
rule, to register a compact source (under 24 KB) in small revisions rather
than one long call. Its outcome is not yet recorded.

## Sessions 25 and 27: the non-commutative census, and why it is empty at d_X <= 2

On the user's instruction to try the non-abelian side, session 25 asked for
the same one-generator census with commutativity dropped: a fusion category
that is not braided has a non-commutative Grothendieck ring in general and
still defines a Turaev-Viro TQFT, so an uncatalogued non-commutative ring is
a target of this project with pentagons in place of pentagons and hexagons.
The verification layer already validates a complete scalar fusion N/F
presentation (`validate_complete_fusion`, and the verifier and identity
kernels take a fusion-only mode), but the method-development candidate
profile is braided-only, so such a ring would be recorded with its F
solution rather than written as a candidate; wiring a fusion-only profile
through the program is a separate change.

Session 25 stopped itself after 249 s, correctly. The brief wrote the third
term of Frobenius reciprocity as N_{c a*}^{b*}; the proposer showed in three
lines that this forces every simple to be self-dual and the ring to be
commutative, which contradicts the odd-rank C4 control the brief demanded,
refused to change the contract silently, and asked. The standard cyclic
form is N_ab^c = N_{b c*}^{a*} = N_{c* a}^{b*}. Session 27 relaunched the
brief with that relation and closed the slice d_X <= 2 at every rank 17 to
24 in 1,134 s with no hole: 56 graphs, 48 unit-root orbits, 40 commutative
extensions reproducing the earlier census exactly (two rings below 2, three
at 2, per rank), and zero non-commutative extensions. Commutativity was
derived, not assumed: the fusion algebra of a based ring is semisimple with
a positive trace, a non-commutative matrix block of size k contributes each
eigenvalue of the generator's action with multiplicity at least k >= 2 in
the regular representation, and the exact characteristic polynomials of
every unit-eligible graph in the slice have simple spectrum or a single
repeated eigenvalue 0 of multiplicity at most three, which a block of size
at least two cannot supply. So at d_X <= 2 the one-generator rings are
commutative for a spectral reason, and the non-abelian route has to start
above spectral radius 2. A continuation method for the slab just above 2
was registered and refused for lack of slots; it is unexecuted, not empty.

## Session 26: six physical construction programs, eight verified controls, and where each cannot escape

On the user's steer that the key is to guide the proposer toward physical
ways of generating topological order -- gauging, SymTFT sandwiches -- rather
than enumeration, session 26 asked for construction principles stated as
physics states them, each turned into an exact program with the theorem
that bounds its output class and an explicit escape assessment. It ran
1,783 s, used all sixteen slots across six programs, registered every
source under 24 KB, and wrote eight candidates that all validated end to end
with verified identities (six distinct, two duplicates), in 9 to 77 s each.
Every one is a control the proposer labelled itself.

- `finite-defect-gauging` (withdrawn): a crossed extension followed by
  equivariantization, with the H^3 and H^4 obstruction classes declared.
  Gauging the metric Z3 by inversion gives the rank-5 odd metaplectic ring,
  which is A1 at level 4; untwisted gauging of Vec by A4 gives the rank-14
  ring of D(A4) with a multiplicity 2, integral with two prime divisors, a
  solvable control. Gauging preserves weak group-theoreticity, which is the
  theorem that keeps these seeds inside the classified list.
- `topological-slab-transgression` (qualified): the SymTFT sandwich. A
  Dijkgraaf-Witten Z2 bulk between two full-group topological boundaries
  retains the ratio of their 3-cocycles and gives Z(Vec_G^alpha), here the
  toric code; a Crane-Yetter semion bulk with uncoupled opposite surfaces
  gives semion times its reverse. Both verified. A finite-gauge slab is
  group-theoretical; only a non-group-theoretical Crane-Yetter surface seed
  or a nontrivial 4-cocycle could carry the construction out, and neither
  was implemented.
- `isotropic-algebra-lattice` (qualified): condensation of an isotropic
  subgroup in the two-layer toric metric group and a split un-condensation,
  giving a rank-4 toric category (a duplicate of the slab output) and the
  rank-16 two-layer category, both verified and both pointed. Etale
  condensation preserves the Witt class; non-invertible algebras in
  non-pointed seeds are the unimplemented route.
- `centralizer-and-center`: the centralizer of the invertible subcategory in
  every full A1 category at levels 0 to 23, reported in one record with the
  complete fusion rule and dimension formula: odd levels give A1 adjoint,
  even levels have the invertible transparent and fail non-degeneracy; the
  centre of Vec_Z3 verified as the pointed rank-9 control. Levels 21 to 23
  exceed the 100,000 F-coordinate working ceiling.
- `nonabelian-layer-sewing`: the canonical diagonal algebra in Fibonacci
  times its reverse condenses to Vec (verified, Lagrangian), and a swap
  extension of two reverse-Fibonacci layers through the A1 level-8 ring is
  an A1 control with a C4 dimension-field Galois group.
- `oriented-junction-exclusion`, the principle the proposer invented: two
  oriented charges join in determinant-neutral three-prong junctions with a
  finite occupancy exclusion, and the triality-neutral sector is kept. Its
  exact form is the ring Z[x,y]/(h_(k+1), h_(k+2)) with a Schur basis
  restricted to a+2b = 0 mod 3, computed by Groebner reduction, which the
  proposer identified as the SU(3) level-k web construction at
  q = exp(i pi/(k+3)) with the triality-neutral centralizer modular when 3
  does not divide k. Levels 1 and 2 verified as Vec and reverse Fibonacci;
  levels 4, 5, 7 and 10 (ranks 5, 7, 12, 22) leave every family on the
  brief's list by exact invariants -- only the unit invertible or
  transparent, irrational dimensions, every non-unit simple generating the
  ring, abelian dimension-field Galois groups -- and every one has fusion
  multiplicity 2 to 4, so none reaches the scalar profile. They are A2
  quantum-group categories, which session 18's list excluded and this
  brief's did not.

The session also exposed a program defect. Three qualification requests
were refused with "has no typed class" because the qualification rule knew
candidates, resource limits and implementation failures but not
`derived_obstruction`, so a version that verified one input and derived an
obstruction on another could not qualify. Fixed in commit `58fecc3c`: a
derivation is a typed in-domain outcome and the qualification record lists
it as a limitation. The proposer kept its records rather than delete
experiments to obtain qualification, which is the right behaviour.

The result of the physical-program session is the same boundary seen from
the other side. Every principle the proposer could implement exactly stays
inside the classified list by a theorem it named (weak group-theoreticity
under gauging, group-theoreticity of finite-gauge slabs, Witt preservation
under condensation, A1 closure of A1 centralizers), and the one principle
that leaves the list by exact invariants does so only with fusion
multiplicity, which the scalar verifier cannot take. No new TQFT.

## Session 28: the first classification-and-organization suite, and a report-export gap

The goal changed on 2026-09-20. The category search was closed -- no
category outside the classified families is reachable by the multiplicity-free
scalar verifier (GitHub issue #55 requests the matrix-valued extension) --
and the new goal is to use gpt-6-astra to build methods and programs, new
mathematical or physical ways, to find, classify, and organize topological
orders. Session 28 is the first under that goal, and it composes with session
26: it reused session 26's two qualified construction methods through
`apply_method` to generate corpus members, then built the structures that
organize them.

It ran 1,911 s, registered one method `exact-organization-suite` (revised to
version 2, which the worker qualified), emitted 14 controls that all reached
`verifier_positive_identity_terminal`, and implemented six analysis programs:

- **Modular data and Galois action:** exact S, T and multiplicative central
  charge from metric-group balancing and Kac-Peterson formulas, organized by
  conjugate-data classes modulo simultaneous permutation, with the cyclotomic
  Galois action and per-input stabilizers. It correctly states the limit: this
  does not decide braided equivalence, and Galois conjugates need not be
  positive unitary data.
- **Witt class:** central charge mod 8 and a maximal-isotropic reduction that
  partitions the pointed corpus into Witt classes, with Vec, the toric code,
  double semion, toric-squared and Z(Vec_Z3) in the trivial (gapped-boundary)
  class, and cyclic-5-one exhibited as central charge 0 but not Witt-trivial.
- **Condensation graph:** the directed acyclic graph of pointed local-module
  arrows H-perp/H with explicit isometries and the dimension law
  FPdim(C_A^0) = |A|/|H|^2, a phase-diagram organization of the corpus.
- **ENO hierarchy:** exact placement in pointed / group-theoretical / weakly
  group-theoretical / solvable, correcting the brief's nesting (group-
  theoretical and solvable are not nested) and confirming that three prime
  divisors are necessary but not sufficient to leave solvability at integral
  global dimension.
- **Rank atlas:** finite abelian fusion rings indexed by element-order
  histograms and refined by metric isometry and modular data, with the A1
  truncated Clebsch-Gordan fusion tensor at every rank 2 to 24.
- **Invented principle -- the isotropic-incidence deck:** organize phases by
  their landscape of condensable algebras and boundary overlaps rather than by
  bulk modular data alone. For isotropic subgroups H, K it forms the
  intersection Gram matrix G_{HK} = |H cap K| = (M M^T)_{HK}, its integer
  characteristic polynomial, and its restriction to Lagrangian subgroups (the
  boundary annulus). Worked invariants: the toric code gives
  det(xI - G) = (x-1)(x^2-4x+1); two toric layers give
  x^6 (x-4)^4 (x-1)^4 (x^2-23x+31). The ingredients are standard; laying the
  space of phases out by this incidence structure is the new organizing move.

The session also exposed a program gap that blocks the new goal directly. A
classification method's deliverable is the exact structure it computes -- a
modular datum, a Galois orbit, a Witt partition, a condensation graph -- but
the confined executor cannot surface it. Writing a report file is denied
(`PermissionError: Operation not permitted: 'organization-report.json'`,
which failed two Witt executions as `implementation_failure`), and the only
channel that survives, stdout, is bound into the candidate digest rather than
returned, so the harness exposes a validation receipt ("a control verified")
but not the computed structure. The proposer was correct to record the run
`unresolved` and to refuse to transcribe reports it could not export. The
suite's controls verify; its organizing outputs are trapped. This is filed as
its own capability request (GitHub issue #56).

## Session 29: the organization is returned and deepened, over the record channel

Session 28's organizing outputs were trapped (issue #56): a confined method
cannot write a file and its stdout is folded into the candidate digest.
Session 29 applied the fix that works today -- emit every structure through
the `derived_obstruction` record, whose `statement` and `equations` the
harness relays verbatim (the pattern session 26 used) -- and deepened the
suite on the points session 28 left open. It registered three methods
(`record-modular-atlas`, `record-witt-order-eno`, `record-isotropic-graded-deck`),
ran 14 organizing records and 2 controls over a 39-member corpus, and its
structures came back exact despite the final-report message hitting the same
300 s model-stream idle timeout that ended session 23 (state `failed`; the
science is in the retained records, not the final message).

What returned, exactly:

- **Witt organization.** Central charge c mod 8 as exact rationals for all 39
  members (e.g. A1_2 at 3/2, A1_3 at 9/5), the multiplicative central charge
  xi = e(c/8), and a corpus partition into Witt classes with the obstruction
  xi != 1 for every non-Lagrangian class. Crucially it resolves three
  equal-charge false positives by exact anisotropic representatives, showing
  central charge alone conflates distinct classes: F and M5 both have c = 4
  but anisotropic ranks 4 vs 5; SS and A4 both c = 2 but ranks 4 vs 3; A10
  and SI both c = 5/2 but ranks 3 vs 6. The Lagrangian (gapped-boundary)
  class is {Vec, toric, double-semion, toric^2, ...}.
- **Modular data and a corpus-wide Galois partition.** Exact S and T for
  every member of rank at most six (pointed, A1, odd metaplectic) with
  cyclotomic-coordinate dictionaries, merged into one corpus-wide
  modular-data-equivalence and Galois-orbit partition with field and action
  generators -- the merge session 28 had left per-input.
- **Condensation order.** The complete non-identity isotropic-subgroup edge
  list for the pointed corpus with exact algebras and the dimension law, plus
  non-pointed bosonic, simple-current, exceptional and diagonal arrows and
  the metaplectic inversion gauging.
- **ENO hierarchy.** One exact row per member across 39 members, with the
  integral global dimensions' prime factorizations and a named criterion per
  row.
- **Rank atlas.** All 39 ranks with the metaplectic Verlinde fusion tensors
  session 28 had omitted, computed exactly from Verlinde with no stored table.
- **Invented isotropic-incidence deck, extended.** The intersection Gram
  matrix, its characteristic polynomial, the Lagrangian-annulus restriction,
  and a new twist-graded invertible-centralizer column.

Two program lessons. First, the record channel is the right home for a
classification method's output until issue #56 is resolved; it returns exact
structure reliably. Second, the long final-report message is now the second
run (with session 23) to die on the 300 s stream idle timeout while
reproducing large content; the fix is to instruct the proposer to keep the
final message short and point to the records rather than re-emit them, since
the records already carry the science.

## Nonclaims

Retained identities are distinct within the scanned runs only. The generated
methods are research material inside their run roots; a qualified version is
an operational availability record for its declared domain. The post-hoc tools
decide nothing: non-degeneracy is a floating-point diagnostic, and a catalogue
match or miss is a reading of a cached external page, not an exact
equivalence, a novelty statement or an external-error claim. The open-cell
mining is the same kind of reading: a blank catalogue field is an absence of a
record, never a theorem that no braided categorification exists, and never a
statement that one would be new to the literature. No category new to the
mathematical literature has been found by this campaign.
