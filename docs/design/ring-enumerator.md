# The L0 ring enumerator — owning the catalogue's first quantifier

Status: design (S1 of the science-goal audit; task #46). ADR 0016 fixes what an entry is; this
fixes where the RING LIST comes from: today "all fusion rings of rank r" is inherited from
AnyonWiki — the last external link in the completeness claim. The enumerator replaces it with our
own certified enumeration; the corpus then demotes to a validation-annex oracle here too.

## Object

Multiplicity-free based rings of rank n: basis `{1 = x_1, ..., x_n}`, an involution `*` on the
basis fixing the unit, structure constants `N ∈ {0,1}^{n^3}` satisfying unit rows/columns,
simple-unit pairing `N(a,b,1) = δ_{b,a*}`, associativity, and the duality compatibilities
(anti-multiplicativity, Frobenius reciprocity — checked even where derivable: the enumerator's
output must pass the rung-0 checker verbatim). Commutativity is NOT assumed (Vec_{S3}).

## Method: canonical-form backtracking (isomorph-free by construction)

1. **Duality first.** Enumerate involutions `*` on `{x_2..x_n}` up to conjugation by S_{n-1}
   (i.e., the number of self-dual elements; pairs are interchangeable) — a tiny outer loop that
   fixes the symmetry group for stage 2 to the stabilizer `Stab(*) ≤ S_{n-1}`.
2. **Cell order.** Fill `N(a,b,c)` (non-unit triples, quotiented by the duality symmetries
   `N(a,b,c) = N(b*,a*,c*) = N(a*,c,b)` — one representative per Frobenius orbit) in a fixed
   canonical cell order (lex on orbit representatives).
3. **Propagation + pruning at every assignment:** partial associativity residues (any fully
   determined instance of `Σ_e N(a,b,e)N(e,c,d) = Σ_e N(b,c,e)N(a,e,d)` must already hold;
   any instance whose remaining cells cannot fix a violated bound prunes), pairing totals
   (each `a` has exactly one dual — built in), and the row-growth bound from
   Frobenius–Perron positivity (the partial fusion matrix `N_a` must admit a positive
   eigenvector — cheap necessary integer bounds applied incrementally).
4. **Canonicity test (McKay-style canonical augmentation):** a completed (or extended) partial
   table is kept only if it is the lexicographic minimum of its `Stab(*)`-orbit. Output is
   therefore one representative per ring-isomorphism class, with `Aut(N)` obtained for free as
   the stabilizer computed during the final canonicity check.
5. **Layer-0 propose/verify:** every emitted ring is passed through `Verify.verify_based_ring`
   before it exists downstream — the enumerator is an untrusted proposer like everything else.

## The completeness certificate (honest grading)

- **v1 grade — deterministic exhaustion:** the search is a pure function of (n, cell order,
  pruning rules); the certificate is the REPLAYABLE RUN: rule-set version, node/prune/accept
  counters per depth, and the content hash of the emitted list. Same program, same tree.
- **Upgrade path (same program as A1's witnesses):** an independent second implementation
  (different language or different cell order — the tree differs, the LIST must not) turns
  common-mode exhaustion into a cross-checked one; the Lean lane's eventual target is the
  pruning rules' soundness lemmas (a prune may never remove a completable table).
- **Validation annex:** exact reconciliation against AnyonWiki's 353 (ranks 1–9), one rank at a
  time — any diff is a finding on one side or the other (either our prune is unsound or the
  corpus list has a gap; both are results).

## Staging + integration

Ranks 1–5 first (counts small, walls known), then 6–7, then 8–9 (the corpus's own frontier).
Julia, exact integers, in the exact-core env; parallelism (if needed at ranks 8–9) = the GENERAL
rules instantiated over disjoint duality-type subtrees (rule 1: subtree independence; rule 4:
partition of the involution classes; rule 7: output canonical, order-independent).
Output contract: `rings@v1` (list of canonical N + duality + |Aut| + certificate block), consumed
by ring_pipeline production mode as the search producer — closing the autonomy loop's front end.
