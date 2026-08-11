# GAP/HAP degree-three cocycle pretrial audit

Date: 2026-08-08

Status: official API/source semantics audited; implementation is blocked on
six explicit human convention/claim decisions.  No HAP bridge, cocycle class,
category, equivalence, release, writer, or product authority follows.

## HAP API semantics

HAP 1.75 `StandardCocycle(R,f,n,q)` takes an integer cochain on a free
`ZG` resolution and returns an inhomogeneous function on `G^n` with values in
the additive group `Z/q` with trivial `G` action.  `q=0` denotes integer
coefficients.  The current implementation supports degrees two and three.
The relevant package source is `lib/Homology/syzygy.gi`; the public interface
is documented in HAP's
[standard cocycle API](https://gap-packages.github.io/hap/doc/chap19_mj.html).

For degree three and trivial action, the additive equation is

\[
c(h,k,l)-c(gh,k,l)+c(g,hk,l)-c(g,h,kl)+c(g,h,k)=0\pmod q.
\]

Under the embedding

\[
\phi(a)=\zeta_q^a=\exp(2\pi i a/q),
\]

the multiplicative equation is

\[
\omega(h,k,l)\,
\omega(gh,k,l)^{-1}\,
\omega(g,hk,l)\,
\omega(g,h,kl)^{-1}\,
\omega(g,h,k)=1.
\]

This parameter order and sign pattern agree with the repository's
left-associated-to-right-associated pointed associator when the project
chooses direct `F=omega`.  HAP itself does not choose the embedding sign or
the repository's `F` orientation; `a -> zeta_q^{-a}` is also a valid embedding
and produces the inverse/conjugate class.

For an additive two-cochain `b`, the audited coboundary convention is

\[
(\delta b)(g,h,k)=b(h,k)-b(gh,k)+b(g,hk)-b(g,h).
\]

A proposed bridge may choose `c' = c + delta b`, but the direction relating
that equality to the repository's scalar gauge witness must be fixed and
replayed rather than inferred from the HAP function name.

## “Standard” does not mean normalized

`StandardCocycle` denotes transfer to the standard bar/nerve model.  It does
not promise

\[
c(e,h,k)=c(g,e,k)=c(g,h,e)=0.
\]

The first trial must independently test every unit row.  It must never set
those rows to zero silently.  A nonnormalized result is either a typed
unsupported/nonterminal outcome, or is normalized only by a separately
declared deterministic transformation that exports and independently replays
the complete two-cochain witness.

## Current tutorial/runtime discrepancy

The current public tutorial presents one `S3` mod-six construction whose
displayed nullspace rows lead to `f = [3,3,-1,-1]` and gives a displayed tuple
value of three.  Repeating the commands under the version-pinned GAP 4.16.0 and
HAP 1.75 runtime produces a different third mod-two nullspace row and therefore
`f = [3,3,2,-1]`.  In that runtime, the latter vector does not satisfy the
resolution cocycle equation mod six, while the tutorial's explicit
`[3,3,-1,-1]` does.  The resulting standard-cocycle table also differs at the
displayed tuple.

This observation is not an external-error claim.  A standard table can depend
on the resolution and contracting-homotopy implementation, and the discrepancy
must be reproduced from a freshly verified official archive and, if needed,
reported upstream before any such claim.  It does establish that “reproduce
the documented S3 example” is not a sufficiently precise trial requirement.
Raw resolution expressions may be nonzero integer multiples of `q`; the
independent checker must reduce the alternating sum mod `q`, not require raw
integer zero.

## Required portable controls

### `S3`

Freeze path-free labels, identity, inverses, the complete 36-entry
multiplication table, `q=6`, trivial action, convention IDs, exact resolution
input `f`, HAP core/package/method provenance, and the complete 216-entry
residue table including unit rows.  Never use GAP element-print strings or
default `Elements` ordering as identity.

An implementation not calling HAP must replay group axioms, range,
normalization, and all 1,296 degree-three equations.  It then applies the
selected exact root embedding, constructs the complete pointed `N,F` data, and
runs the ordinary category verifier.  Cocycle validity alone does not prove a
specific cohomology class, order, or generator; those claims require an
independent bar-complex/SNF computation or an explicit class witness.

The repository's legacy image-tuple convention and GAP permutation product
use opposite composition presentations.  Their bridge must consume the full
multiplication table and a declared label map rather than infer direction from
printed permutations.

### Trivial transport control

Use the same `S3`, `q=6`, and transport route with all 216 residues zero.  Do
not replace it with a `q=1` shortcut.  Replay the same exhaustive equations and
the `F=1` pointed category.

### Coboundary-related pair

Export one complete normalized base cocycle, a complete normalized 36-entry
two-cochain with at least one non-two-torsion value, and the complete target
`c'`.  Independently check all 216 coboundary equalities, normalization and
cocycle equations on both tables, their multiplicative relation, both category
verifications, and the exact scalar gauge witness.  Hash or invariant equality
alone is not category equivalence evidence.

### `V4`

Two distinct repository controls are available:

1. the pulled-back `(1,0,0)` class
   `(-1)^(a_0 b_0 c_0)`; and
2. the `Z3`-invariant `(1,1,1)` class with an explicit coboundary witness,
   order-three action, normalization, full equation, invariance, and
   nontrivial-restriction controls.

The selected control needs a complete `V4` multiplication table, all 64
residues with `q=2`, all 256 cocycle equations, and the pointed category
verifier.  HAP-to-repository comparison requires exact table equality or an
explicit two-cochain coboundary witness, optionally after a completely
enumerated and replayed `Aut(V4)` relabelling.  Necessary invariants are not
enough.

## Human decisions before implementation

H1. Select `Z/q -> U(1)` root sign and direct `F=omega` versus inverse.  The
repository's positive-root/direct pointed controls support `+` and direct, but
HAP does not decide it.

H2. Define the S3 tutorial goal: historical byte/table reproduction, a valid
current-runtime cocycle, or reproduction of a fixed cohomology class.  The
science-first recommendation is class-level reproduction only when a fixed
independent class reference exists; otherwise claim only a valid
current-runtime cocycle.

H3. Require raw HAP output to be normalized, or permit a separately witnessed
normalization algorithm.  The minimum first trial should require normalization
and return nonterminal on a nonnormalized table.

H4. Fix `c' = c + delta b` and its repository gauge direction with a
non-two-torsion control.

H5. Select one `V4` class, or explicitly require both; decide whether exact
labels are fixed or complete `Aut(V4)` relabelling is admitted.

H6. Limit the first claim to cocycle validity/property, or require a specific
`H^3` class, order, or generator.  The latter requires the stronger independent
class evidence described above.

Until H1--H6 are decided, the HAP bridge must not be implemented by guessing
defaults.  GAP/HAP remains an untrusted proposer, and every eventual table and
claim is replayed by autoTQFT's ordinary exact category path.
