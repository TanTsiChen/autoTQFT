# Rank-26 bosonic and associated fermionic braid-computation certificate

This certificate joins the physical conclusions to the original category
construction. It extends the [category-bound braid proof](exact-braid-capability-2026-11-09.md)
with nondegeneracy, the full fermion centralizer, parity-respecting encoding,
fusion-charge readout and the exact probabilities of a short braid protocol.
The [replay receipt](evidence/rank26-physics-2026-11-10/receipt.json) records the
completed checks and the portable package's input and source bindings.

The [complete reproduction package](evidence/rank26-physics-2026-11-10/rank26-bosonic-fermionic-physics-certificate-20261111.zip)
and its [SHA-256 checksum](evidence/rank26-physics-2026-11-10/rank26-bosonic-fermionic-physics-certificate-20261111.zip.sha256)
are included with this report. Extract the package and follow its README to
recheck the original mathematical inputs; the saved verdict is not a premise.

The original-data joined replay completed successfully in 2079.1 seconds,
returning `proved` for both the bosonic and specified even-parity fermionic
encoding. It rechecks all 26 central objects, 676 tensor decompositions,
225 computational F blocks and four R blocks. All 12 pair-charge sectors
give the required joint rank 1689. The new finite physical checks agree on
two repetitions. Twelve adverse controls, one transported-gauge control,
two extra-odd-channel controls and 72 distinct focused tests pass, as does
the common development gate. This is a human-guided continuation of the
category research, not external peer review.

## Precise physical statement

The admitted rank-26 unitary braided category is nondegenerate and hence gives
a bosonic anyon theory $\mathcal B$. Its object $h$ has $h^2=1$ and
$c_{h,h}=-1$. Its full centralizer $\mathcal F=\langle h\rangle'\subset\mathcal B$
has rank 16 and transparent subcategory exactly $\langle h\rangle\simeq\mathrm{sVec}$.
It is a unitary super-modular category, with $\mathcal B$ as the specified
minimal modular extension. The pair specifies the fermionic interpretation;
this certificate does not replace it with an ordinary rank-eight UMTC.

The computational species $a$ generates precisely $\mathcal F$ under fusion.
Three $a$ anyons with total charge $c$ have three multiplicity-one fusion paths,
giving a qutrit. For an even number $k$ of blocks, write

$$
\mathcal Q_k=(V^{aaa}_c)^{\otimes k}\otimes V^{c^k}_1.
$$

For every finite qutrit circuit $U$ and every $\epsilon>0$, a finite braid
approximates $U\otimes I$ on this code, uniformly in the external fusion state
and up to one common phase. Worst-case final leakage probability is below
$\epsilon^2$. Intermediate leakage is allowed. An odd number of logical
qutrits can be padded with one unused block. The existing encoded proof checks
every pair-charge sector together, rather than inferring register universality
from single-qutrit density or separate sectorwise tests.

The same code and braid maps are inherited by the fermionic interpretation in
its total-even-parity space. Its fusion-readout outcomes remain distinct after
local-fermion attachment. The finite gates use braiding only; no intermediate
measurement, postselection or control conditioned on external fusion charge
enters the gate theorem.

**Operational assumptions.** Vacuum-pair creation of $c$, selected even
splitting morphisms in the specified charge representatives, and final
fusion-charge readout are assumed available. The preparation selects these
even maps; fixed total parity alone would not select every intermediate
representative or prepare a state. No laboratory control mechanism, arbitrary
parity-superposition operation, efficient compiler, useful braid-length bound
or fault-tolerance threshold is certified.

An additional finite [parity check](evidence/rank26-physics-2026-11-10/check_local_parity.py)
counts the odd channels directly from the same fusion table. With the chosen
representatives, $V^{aaa}_c$ has dimension $3|0$: its odd partner
$V^{aaa}_{h\otimes c}$ is zero. The selected pair-creation/splitting vertices
and the three first-pair readout channels each have dimension $1|0$.
These facts remove extra local odd fusion states from this encoding; they do
not supply physical control over particle creation and splitting.

## Finite checks and proof dependencies

The joined entry is `autotqft.verification.centre_braid` with a `--physics`
request. Original parent N/F, positive vertex forms, all 26 central objects,
every ordered tensor decomposition and the computational N/F/R window are
rechecked before the physical conclusions are accepted. An old success flag,
supplied S/T table or textual certificate cannot discharge these premises.

1. **Bosonic nondegeneracy.** The supplied ambient generator is checked to
   generate all 26 objects under the actual fusion rules. Double braiding with
   this generator is evaluated on every relevant parent restriction block.
   Only the vacuum centralizes it. Naturality and the verified braiding
   coherence extend the test to every tensor product and simple summand.
2. **Fermion and full centralizer.** Exact self-fusion and self-exchange identify
   $h$. Double braiding with $h$ determines all and only its 16 centralizing
   objects. Their fusion closure and their generating object are checked.
   Transparency inside this subcategory gives exactly the vacuum and $h$.
   The double-centralizer dimension theorem gives
   $\operatorname{FPdim}(\mathcal B)=2\operatorname{FPdim}(\mathcal F)$;
   this ratio is not inferred from the ranks 26 and 16.
3. **Non-splitting.** Attaching $h$ gives eight free two-element orbits. A
   bosonic factor in a splitting $\mathcal F\simeq\mathcal D\boxtimes\mathrm{sVec}$
   must select the vacuum and one object from each other orbit, and be fusion
   closed. All $2^7=128$ possible selections have an explicitly checked
   nonclosed fusion product. Thus no such factor exists. This does not imply
   the absence of condensation to a different topological order.
4. **Encoding and parity.** Every tensor power of $a$ remains inside the
   fusion-closed $\mathcal F$. The complete fusion bases, self-duality of $c$,
   vacuum-pair channel and multiplicity-one splitting paths are checked.
   All associators and braid maps used by the register theorem are inherited
   from the same admitted category, including intermediate leakage paths.
5. **Readout.** The code's positive invariant metric is checked along with
   irreducibility. It therefore agrees up to scale with the physical metric
   inherited from the unitary parent. Charge projectors are orthogonal for
   this metric. Probabilities are reconstructed from the actual F/R matrices,
   for all three initial outcomes, all three final outcomes and zero through
   24 exchanges: 225 exact probabilities.

The forgetful functor from the centre to its parent is faithful, so the
double-braiding checks are morphism identities, including multiplicity indices.
No scalar monodromy assumption or approximate S-matrix comparison is used.
If a quadratic-coordinate residual could vanish at one embedding, it is not
accepted as a nontransparency witness. The verifier abstains unless a nonzero
algebraic norm or an equivalent exact witness settles the test.

The categorical interpretation uses the unitary-centre equivalence, the
centralizer theorem and the fermionic construction described in
[Bruillard et al., Sections 2.1, 2.3--2.5 and 3.1](https://arxiv.org/abs/1603.09294v3).
The finite premises are mechanically checked. These general mathematical
implications, and the register-control argument in the
[design](../design/exact-braid-capability.md), are not fully formalized in a
proof-assistant kernel. No model or semantic text classifier participates in
verification.

## Why the fermionic interpretation preserves the code

Condensation identifies attachment of $h$ with attachment of a local physical
fermion. For chosen representatives, the even and odd morphism spaces can be
written as

$$
\operatorname{Hom}_{\rm even}(X,Y)=\operatorname{Hom}_{\mathcal F}(X,Y),
\qquad
\operatorname{Hom}_{\rm odd}(X,Y)=\operatorname{Hom}_{\mathcal F}(X,h\otimes Y).
$$

This is a supercategory interpretation, not an ordinary braided quotient that
sets a fermion equal to a bosonic vacuum. The certified code uses even
preparation morphisms, even braid maps and total charge 1 before the
identification. Its inclusion and Hilbert-space evolution are therefore
unchanged. There is no coherent superposition with the total-$h$ sector.
The quotient morphism space is the one in Bruillard et al., Definition 2.2;
the grading and transparent-fermion interpretation follow
[Aasen, Lake and Walker, Sections 4.1.2 and 8](https://arxiv.org/html/1709.01941v2).

In retained coordinate labels, $a=5$, $c=22$, $h=30$ and the vacuum is 7.
The three first-pair readout outcomes 21, 22 and 45 belong to different orbits
$\{21,46\}$, $\{22,49\}$ and $\{20,45\}$. Measurement need not distinguish
the two representatives within an orbit. Free pairing also excludes a
self-paired simple object in this sector.

## A short physical prediction

Prepare the first pair with fusion outcome 21, wind the second and third
anyons around each other once, and read out the first pair. This is the
two-exchange word $\sigma_2^2$, with probabilities

| First-pair outcome | Exact probability | Approximate display |
| --- | --- | --- |
| 21 | $15/2-5\sqrt2+4\sqrt3-3\sqrt6$ | 0.0086661900604996 |
| 22 | $-8+6\sqrt2-4\sqrt3+3\sqrt6$ | 0.9055473723125954 |
| 45 | $3/2-\sqrt2$ | 0.0857864376269050 |

The power-basis coefficients of these numbers, rather than rounded decimals,
are the checked claims. Each protocol begins with fresh preparation and ends
with one readout. These probabilities apply to both interpretations with the
preparation assumptions above. A short mixing protocol alone is not the proof
of universality.

## Reproduction and evidence boundary

The portable certificate contains original mathematical inputs, the frozen
receiving implementation, exact output, qualification results and input/source
manifests. Its README gives the complete receiving command. The request writer
and actual-data adverse controls are retained under
[`evidence/rank26-physics-2026-11-10/`](evidence/rank26-physics-2026-11-10/).

The qualification repeats the new finite physical checks, rejects corrupted
fermion/sector/preparation/parity/readout claims, and verifies invariance under
a nonorthonormal vertex-basis change with the transported metric. The joined
run independently rechecks the full original category admission and the
register theorem. Repeating the same verifier is reproducibility evidence,
not an independent algorithm or external peer review.

The original [cold replay](evidence/rank26-physics-2026-11-10/cold-replay.json) verifies
all 837 packaged file digests, including the 789 frozen-source and 33 input
bindings. It reproduces the finite physical results and local parity counts
exactly and passes all 21 focused tests from the review supplement. The full
category/register computation is the original 2079.1-second replay, not a
second cold run. The package retains the report version at packaging time.

The 2026-11-11 package corrects the Julia setup instructions identified in
[PR #692](https://github.com/TanTsiChen/autoTQFT/pull/692) and tracked in
[#693](https://github.com/TanTsiChen/autoTQFT/issues/693). Both `JULIA_BIN` and
`JULIA_VERIFY_PROJECT` are required, even with Julia on PATH. The README now
sets them explicitly and uses the selected executable for installation and
verification. The [revision receipt](evidence/rank26-physics-2026-11-10/instructions-revision-20261111.json)
binds the new archive to the preserved original: only `README.md` and its
manifest entry change; all 836 other members, including mathematical inputs,
results and frozen source, are byte-identical. All 837 member digests and the
source/input bindings were rechecked. Starting without either Julia variable,
the extracted README setup and full original rank-six parent admission pass
in 65.9 seconds. This is a setup and parent-category check, not another replay
of the entire rank-26 register theorem. The original archive, replay receipt
and cold-replay record remain unchanged.

The instruction revision is reproducible with the existing package writer:

```sh
cd docs/reports/evidence/rank26-physics-2026-11-10
python package_certificate.py \
  --revise-instructions rank26-bosonic-fermionic-physics-certificate-20261110.zip \
  --archive revised-certificate.zip --receipt revised-instructions.json
```

This certificate adds no priority or novelty assertion. Primeness, chirality
and the relation to previously proposed modular data retain their original
separate proofs; they are not inferred from computational universality.
