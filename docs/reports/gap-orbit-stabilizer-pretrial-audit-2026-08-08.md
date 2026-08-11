# GAP orbit/stabilizer representative pretrial audit

Date: 2026-08-08

Status: the fixture, action convention, negative control, portable GAP export,
independent finite replay, and repository Julia differential have passed at
proposal-trial scope.  No category, general orbit-completeness, equivalence,
release, writer, product, runtime, or backend-source authority follows.

## Selected control

Use the existing pointed `V4` scalar `F/R` fixture rather than the smaller
`Z3` control.  With labels `[1,x,y,z] = F_2^2`, all nonunit `F` coordinates are
one and

\[
R^{ab}_{a+b}=(-1)^{a_1 b_1}.
\]

The based-ring automorphism group is `GL(2,2) ~= S3`, of order six.  The exact
joint `F/R` orbit has three points and the stabilizer of the selected start has
order two, so

\[
6=3\cdot 2.
\]

This fixture is the smallest current control whose noncommuting generators
mechanically expose a left/right action error.  A cyclic order-two control can
allow inverse and composition mistakes to pass accidentally.

## Frozen finite data

Use point labels `1,x,y,z` represented as `1,2,3,4` and generators

\[
g=(x\;y),\qquad h=(y\;z).
\]

Their image tuples are `[1,3,2,4]` and `[1,2,4,3]`.  The complete canonical
element set is

```text
[1,2,3,4]
[1,2,4,3]
[1,3,2,4]
[1,3,4,2]
[1,4,2,3]
[1,4,3,2]
```

For the fixed R-key order

```text
(x,x,1) (x,y,z) (x,z,y)
(y,x,z) (y,y,1) (y,z,x)
(z,x,y) (z,y,x) (z,z,1)
```

the three orbit vectors are

```text
X_x = [+1,+1,+1,+1,-1,-1,+1,-1,-1]
X_y = [-1,+1,-1,+1,+1,+1,-1,+1,-1]  # start
X_z = [-1,-1,+1,-1,-1,+1,+1,+1,+1]
```

The start stabilizer is exactly the identity `[1,2,3,4]` and `(x z)`
`[1,4,3,2]`.  The three points are not identified by scalar joint gauge: the
self-braiding diagonal signs have zero gauge exponent and therefore remain
distinct.

## GAP right-action bridge

Let `f_g(a)=a^g` denote GAP's point map.  GAP permutation multiplication has

\[
f_{gh}=f_h\circ f_g.
\]

The repository primitive is pullback `P_sigma(X)=X circ sigma`, which gives a
left action `lambda(g,X)=P_{f_g}X`.  GAP's group-action APIs require a right
action.  The custom bridge must therefore be

\[
\mu(X,g)=P_{f_{g^{-1}}}X.
\]

Then `mu(mu(X,g),h)=mu(X,gh)`.  GAP's
[group-action documentation](https://gap-system.github.io/gap/doc/ref/chap41_mj.html)
states that a caller-supplied action law is assumed rather than checked, so the
trial must exhaustively preflight it before calling `OrbitStabilizer`.

The deliberately invalid action omits the inverse:

\[
\mathrm{Bad}(X,g)=P_{f_g}X.
\]

For the start `X_y`, `g=(x y)` and `h=(y z)`, it yields

\[
\mathrm{Bad}(\mathrm{Bad}(X_y,g),h)=X_x
\ne X_z=\mathrm{Bad}(X_y,gh).
\]

This exact witness must fail the project's action-law preflight.  The test must
not rely on GAP to notice it.

## Portable GAP output

GAP may compute the orbit and stabilizer once, but its default element and
orbit order is not a contract; see also the
[collection conversion documentation](https://gap-system.github.io/gap/doc/ref/chap30_mj.html).
The trial exports only canonical path-free data:

- fixed label and F/R key orders;
- generator image tuples;
- every element's image tuple and the inverse-pullback tuple actually used;
- the full six-element set and complete `6 x 6` multiplication table;
- complete start F/R data;
- the canonical three-point orbit and two-element stabilizer;
- the complete `3 x 6` action table; and
- GAP core/package/method observations.

It must not export a GAP display string, object address, workspace, default
iteration order, or private stabilizer-chain identity.

## Independent replay

An implementation that does not call GAP must:

1. reconstruct products and inverses from image tuples;
2. prove all six elements fix the unit and preserve every `N_ab^c`;
3. recompute all 27 nonunit F and nine R coordinates under repository
   pullback;
4. check identity and all `3 * 6 * 6 = 108` right-action equations;
5. prove the orbit equals the complete element-image set and is closed under
   every element;
6. check, element by element, that stabilizer membership is equivalent to
   fixing the start;
7. prove `|G|=|orbit| |stabilizer| = 6`;
8. compare every element and class with the existing exact
   `ring_automorphisms`, relabelling, braided-orbit, and stabilizer routines;
   and
9. pass all three complete F/R orbit points through the ordinary exact
   category/braided verifier.

The complete six-element and multiplication-table export is preferable to a
backend-specific stabilizer chain at this scale.  Resource measurements remain
diagnostics rather than thresholds, and any GAP miss or unavailable backend is
nonterminal.

## Executed proposal trial

The candidate implementation is
`prototype/gap_orbit_stabilizer_trial_candidate.py`, with focused adversarial
test `prototype/gap_orbit_stabilizer_trial_candidate_test.py` and repository
Julia differential
`prototype/jl/gap_orbit_stabilizer_repo_differential.jl`.  GAP 4.16.0 is
launched with `-A -q -b -r`, so a user initialization file cannot alter the
fixed trial.  The GAP result remains an untrusted proposal: Python reconstructs
the entire finite group and action without calling GAP, and the Julia process
then checks the resulting points and 18 action edges through the current
repository `GaugeClasses` and `Verify` paths.

The final focused execution proved, for this fixed finite proposition only:

- all six `Aut(N)` elements, the complete `6 x 6` multiplication table, all
  inverse tuples, all 27 F coordinates, and all nine R coordinates;
- all `3 x 6 x 6 = 108` right-action equations, the complete three-point orbit,
  the two-element stabilizer, its pointwise-fixing characterization, and the
  orbit-stabilizer equality `6 = 3 * 2`;
- exact agreement with the repository's exhaustive Python `Aut(N)` oracle on
  every element and all 384 dense N coordinates;
- exact fusion and braided verification of all three complete F/R points in
  Python; and
- repository Julia replay of all three points and all 18 action edges.

The deliberately wrong direct pullback violates exactly 54 action equations
and retains the frozen noncommuting witness `X_x != X_z`.  Two candidate builds
are canonical-byte identical.  Recorded portable digests are:

- GAP program SHA-256
  `19d5ecc84ee1fde7027f0dcce2785b6cc04e19a798217ed96e37b5b45a8afc97`;
- GAP export SHA-256
  `ddb6de99bff06fc944b685dc49de1a56c192e19caadd5da9440a0cd8f80c7625`;
  and
- canonical trial-document SHA-256
  `53541fe9addc3f968fb6d788d71e9bd4a6e9c9ed5b70ef1ca86f9f5b7a986854`.

One final-code execution took about 10.1 seconds with approximately 1.4 GB
observed maximum RSS and zero observed swap.  This includes the Julia
repository differential and is a diagnostic observation, not an admission,
timeout, or memory threshold.

The following boundaries are material.  The Julia driver is a cross-language
repository differential run after Python validation, not a standalone
independent validator of the raw GAP artifact.  Its result is not yet
content-bound inside the trial document.  The running executable is gated by
its observed `GAPInfo.Version`, but is not mechanically bound to the recorded
official source-archive digest.  The Python and Julia implementations and their
dependency closure are likewise not authenticated by this artifact.  Finally,
the Julia replay is independent of the GAP/Python action implementation but
uses the repository verifier itself.  These limitations are compatible with a
proposal-only differential and block every stronger release or production
claim.
