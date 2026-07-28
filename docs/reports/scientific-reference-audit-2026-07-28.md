# Scientific-reference audit — 2026-07-28

**Audience:** theory developers, scientific reviewers, and Stage-I release
reviewers
**Status:** active audit; first high-risk backfill landed, legacy closure open
**Purpose:** identify paper-derived dependencies on the theory mainline, correct
misattributions, and order the remaining reference work by scientific authority

## 1. Conclusion

The repository already had several strong theorem-binding examples, but it had
no project-wide reference policy or index and its citation quality was uneven.
One terminal cheap obstruction was attributed to the wrong paper family, while
several formula and theorem-application sites used only surnames or theorem
nicknames. This pass establishes the policy and structural gate, corrects the
known wrong attribution, and backfills the current A1, multiplicity, and
categorical-refinement mainline.

This is **not** a declaration that every legacy scientific dependency has been
found. The remaining claim-bearing paths below are an explicit Stage-I
assurance obligation. The checker proves only that declared bindings are
well-formed and resolvable.

## 2. Corrected scientific attribution

`prototype/obstructions.py`, `categorify.py`, `completeness.py`, and the
prototype guide attributed the statement “`FPdim(C)` is a d-number” to
Etingof--Nikshych--Ostrik. The precise result is Victor Ostrik,
[*On formal codegrees of fusion categories*](https://arxiv.org/abs/0810.3242),
arXiv:0810.3242v2, Theorem 1.2 and Corollary 1.3. The implementation's
quotient-of-conjugates test is the equivalent criterion in Section 2.3,
Lemma 2.7. The attribution, trust-basis string, docstring, and user-facing
messages now name that source and locator.
<!-- scientific-ref: Ostrik_FPdim_d_number@arxiv_0810_3242v2 -->

This was not a cosmetic bibliography change: the theorem is what gives a
failed exact criterion non-categorifiability force. The review also removed an
unneeded “totally positive” qualifier from the criterion description; the
lemma is stated for an algebraic integer.

## 3. Mainline bindings completed in this pass

| Surface | Dependency and locator | What the citation is allowed to do |
|---|---|---|
| Exact A1 WZW `N/F/R` construction and independent replay | Bonderson thesis, Section 5.4, pages 81--82 | Fix the explicit half-spin `SU(2)_k` q-`6j`/`R` convention. The code records the doubled-spin and `q` translation; independent exact pentagon and both-hexagon replay provide authority. |
| Kac--Peterson determination station | Kac--Peterson, Sections 4.4--4.5; Verlinde, equations (3.11)--(3.13) | Identify the modular-`S` and fusion formula origins. The station remains validation-only: Verlinde's original general-RCFT identification is presented conjecturally, so theorem-level promotion requires an applicable later proof and checked hypotheses. |
| Multiplicity D3.4 common-source artifact | Davidovich--Hagge--Wang Section 4.1; Hagge--Titsworth Theorem 1.5; ENO Theorem 2.28 | Bind stabilizer, geometric quotient, and finite-support results while preserving the artifact's explicit statement that it does not verify every hypothesis or compute the quotient. |
| `Rep(A4)` classification mini-trial | EGO Corollary 7.4 (`n=3`); ENO Proposition 8.23; Bartlett Section 4; Ng--Schauenburg Section 5 | Bind the ring-specific upper bound, canonical pivotal structure, exact indicator reconstruction, and indicator invariance. The certificate still reconstructs the hypotheses and lower bound independently. |
| Pivotal/balanced/unitary/ribbon proposal predicates | Bartlett Section 4 and Theorem 5.4; EGNO equation (8.30); Yamagami Section 4; Galindo Remark 2.2(ii), Theorem 3.2, Proposition 3.4, Theorem 3.5 | Fix pairing, Drinfeld, metric, braiding, and ribbon theorem conventions. Each positive remains relative to complete exact supplied parent data; rejecting one metric is not an existential obstruction. |

The full bibliographic identities, pins, roles, and applicability notes are in
the [scientific reference index](../SCIENTIFIC_REFERENCES.md).

## 4. Good pre-existing pattern retained

The matrix-fusion-scheme artifact and `Rep(A4)` mini-trial already embedded
source URL, arXiv version, locator, role, and authority limitations in their
generated artifacts, with independent Python/Julia agreement and mutation
tests. The new index does not replace those self-contained records. It gives
code and reviewers a stable dependency identity and checks that the embedded
ids remain resolvable.

## 5. Open legacy inventory, in scientific-risk order

### A. Terminal theorem applications

These paths can turn exact computation into `PROVED`, `EMPTY`, a distinct-point
count, or an exhaustive result. They must be reviewed before their claims are
used in Stage-I product activation:

1. `prototype/jl/src/SparsePoly.jl` and `Witness.jl`: Buchberger criterion,
   product criterion, standard-monomial quotient dimension, and the
   characteristic-zero trace-form theorem identifying rank with the number of
   geometric points;
2. `prototype/jl/src/Toric.jl`, `Solve.jl`, and `Witness.jl`: Smith-normal-form
   and Laurent-character arguments that close complete localized branches;
3. `prototype/verify_modular.py` and `numberfield.py`: number-field torsion
   exponent, cyclotomic recognition, tower-law divisibility, and primitive-
   element claims; and
4. `prototype/jl/src/Enumerate.jl`, `L0Exhaustion.jl`, and the Python L0
   enumerator/replayers: any external classification or canonical-generation
   theorem used to turn pruning and quotienting into finite-window exhaustion.

For each path the review must distinguish a theorem implemented and checked
locally from a library operation or literature theorem that supplies terminal
force. A textbook name in a comment is not enough.

### B. Scientific constructors and interpretation layers

1. `prototype/symmetry_a1_s0.py` and Kac-derived central-charge/twist logic need
   a primary affine-WZW theorem bridge beyond the current explicit convention
   source before theorem-level family claims expand;
2. recognition, characterization, modular-data, and group-representation
   shortcuts must cite every classification or representation theorem used to
   admit an object, while direct exact matrix/character identities can remain
   identified as local proofs; and
3. future symmetry families must bind their semisimplification, global-form,
   level, `F/R`, and ribbon sources independently rather than inheriting the A1
   citation.

### C. Historical and explanatory prose

Reports, ADRs, and design documents contain many theorem names and paper-derived
claims. Backfill them after the claim-bearing implementation sites, preserving
historical wording where needed but adding exact source/version/locator and
clearly marking superseded authority. Numerical-side scientific references are
audited under their own evidence profiles; the theory audit does not silently
claim to cover them.

## 6. Enforcement boundary

`scripts/scientific_reference_check.py` and its mutation test are in the shared
pre-push gate. The checker detects dangling ids, duplicate registry entries,
missing required fields, invalid text, and unused speculative entries. It does
not decide:

- whether a code statement needs a scientific reference;
- whether a source is primary or has been read correctly;
- whether the cited locator proves the implemented statement; or
- whether all theorem hypotheses and convention translations have been
  checked.

Those are scientific-review obligations. The audit closes only after every
claim-bearing legacy surface has been dispositioned and all release-relevant
dependencies have passed that semantic review.
