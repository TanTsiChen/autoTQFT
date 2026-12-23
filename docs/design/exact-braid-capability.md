# Exact checks of computational capability

The scientific question is whether the allowed operations on a specified anyon
encoding can approximate arbitrary quantum gates. A positive answer must be
supported by replayable mathematics. A narrative proof, a non-Abelian fusion
rule, an infinite braid image or a numerical gate fit cannot supply that answer
on its own.

This optional tool separates proposal search from exact acceptance. It adds
mathematical functions to the existing category research tools, not another
research host or proof registry. It checks finite braid representations, a
stated tensor gate model and a category-derived encoded-register criterion.
The finite-window criterion is conditional on a globally verified unitary
braided parent with the same coordinates. The joined `centre_braid` entry
checks original compact centre data and discharges that premise before
accepting the declared register claim.
The ordinary `category_braid` entry checks complete N/F/R directly, binds local
calculations and applies its separately stated global sufficient rules.

## Inputs and claims

A computational claim needs an operation model: braiding only, braiding with
fusion measurements, or a specified supplemented gate set. It also needs the
anyon types, total charges, encoding and preparation/readout assumptions.
Bosonic and fermionic theories retain their category and parity premises. These
choices cannot be inferred from a successful matrix calculation.

| Operation | What is checked | What a positive result means |
| --- | --- | --- |
| `triple_from_fusion_data` | All selected fusion/multiplicity paths, exact F and R coordinates, physical Gram matrix, unitarity and braid relation | The two B3 matrices follow from the supplied local data. Global category coherence and original-proof binding remain separate. |
| `local_density` | Exact spectral, irreducibility, infinitude and compact-group criteria in dimension two or three | The supplied local projective braid image is dense in PU(d). |
| `finite_projective_image` | Reachable representative words and closure under every generator and inverse | The supplied fixed representation has the reported finite projective image. |
| `joint_lie_span` | Common control tuples across every declared block and exact rank by a valid finite-field specialization | Their commutator span fills the direct sum of traceless matrix spaces over characteristic zero. |
| `universal_tensor_gate_set` | Local density, a supplied two-site unitary and an exactly entangled product-state witness | The **declared tensor-local circuit model** is approximately universal up to global phase. Availability of its two-site gates by braiding is not proved. |
| `paired_su3_triple_register_v1` | All triple sectors, isolated paired continuous factor, F-derived six-anyon code maps, an actual boundary exchange, braid-selector projectors, all pair-charge/multiplicity blocks and their joint rank | Conditional on the same globally unitary braided parent, the encoded family supports arbitrary-accuracy braiding-only gates on arbitrary finite registers. |
| `fibonacci_subcategory` | Complete parent N/F/R, positive metrics and full two-object N/F/R match up to scalar vertex gauge and reflection | Four vacuum-total anyons per qubit support arbitrary-register approximate braid universality. |
| `pointed_obstruction` | Complete parent N/F/R and a unique multiplicity-one output for every tensor product | No braiding-only qubit exists in any fixed-label, fixed-total fusion space. |

The joined `centre_braid` entry additionally checks complete parent NF,
positive vertex metrics, every centre object and tensor decomposition, and the
exact computational coordinate binding. It alone promotes the
`paired_su3_triple_register_v1` finite-window result to an unconditional
`category_universality: proved_for_declared_encoding_and_operations`.
The ordinary complete-category entry independently discharges its own parent
premises for the two global rules listed above.
Every result names its claim. A rejected certificate is a failed witness, not a theorem of
nonuniversality. A bounded search miss, unsupported rule or unresolved sign also
leaves the mathematical question open. Finite image at one strand count does
not establish finite image at all strand counts or rule out measurement-assisted
computation.

## Exact mathematical rules

`backends.cyclotomic` is a thin FLINT adapter for the selected matrix calculations
over Q(zeta_n), with zeta_n = exp(2 pi i/n). It is not a replacement category
coefficient-field format. Rational power coordinates, matrix relations,
commutants and word evaluations are exact. A supplied full Hermitian Gram
matrix must be positive definite, and every generator must preserve it. The
adapter uses exact Schur complements and certified Arb interval signs at the
physical embedding. An interval containing zero cannot pass an inequality.
Noncyclotomic coefficient fields are outside this initial adapter.

### Local density

The implemented sufficient criterion is restricted to an irreducible unitary
B3 representation of dimension d = 2 or 3. The checker establishes all of the
following from the matrices:

1. Both generators have the same supplied distinct root-of-unity spectrum.
   Exact rank-one spectral projectors sum to the identity. Their determinants
   therefore generate a finite group.
2. The simultaneous commutant has dimension one. Since the physical metric is
   positive, this establishes irreducibility.
3. A supplied word W, power m and cyclotomic automorphism sigma satisfy
   `abs(sigma(trace(W**m)))**2 > d**2`, with a certified strict sign. If W had
   finite projective order, its finite-order determinant would force all its
   eigenvalues to be roots of unity. Every conjugate trace would then have
   absolute value at most d. The checked inequality excludes that case.
4. The generator spectrum contains neither an opposite pair nor, for d = 3,
   a scalar multiple of all cube roots of unity. These exclude nontrivial
   permutations in a monomial representation. If both generators were
   diagonal in the same monomial basis, irreducibility would fail.
5. For d = 3, no eigenvalue lambda satisfies `lambda**3 = determinant(A)`.
   This excludes the normalizer of the irreducible SO(3) subgroup, whose
   spectrum is a scalar multiple of `{1, z, 1/z}`.

Here is the mathematical implication used by the rule. Let K be the compact
closure. Its connected component has determinant one. Decompose the restriction
to K0 into isotypic components. K permutes them transitively by irreducibility.
Prime dimension leaves an irreducible restriction, a monomial action on
one-dimensional components, or a scalar K0.
The scalar case contradicts infinite projective image and finite determinant;
the monomial case is excluded by the spectra. In SU(2), proper connected
subgroups are abelian: under the cross-product description of su(2), there is
no two-dimensional Lie subalgebra. Irreducibility therefore gives SU(2).
For dimension three, the no-cycle and non-geometric spectrum satisfies
[Larsen--Rowell--Wang, Theorem 3.3](https://arxiv.org/html/math/0506025v3):
prime dimension prevents tensor decomposition, and the braid generators form
a generating conjugacy class. The theorem gives the defining SU(3)
representation (or its dual). Finite determinant then makes K0 exactly SU(3).

This implication is an analytically justified, implemented proof rule, **not a
Lean kernel proof**. The program checks its stated premises exactly. It is not
a decision procedure for all dimensions or all spectra. The broader
[Rowell--Tuba analysis](https://arxiv.org/abs/0806.0168) of low-dimensional B3
images is likewise a partial classification; this implementation does not
claim to implement that entire analysis.

### Finite image

Every proposed representative is recomputed from a word. Exact projective
normalization must give distinct elements including the identity, and the set
must close under left or right multiplication as actually checked (currently
right multiplication) by every generator and inverse. Reachability plus
closure identifies the generated finite projective group. The proposal search
uses bounded breadth-first enumeration; the verifier has no search-budget
premise.

### Joint control

One control is a tuple containing a matrix on **every** declared fusion block.
The kernel takes commutators of those common tuples, not independent controls
chosen separately for each block. This distinction prevents the false inference
that surjectivity onto each factor implies surjectivity onto their product.

The prime and primitive cyclotomic root are checked, and every exact denominator
must remain nonzero after specialization. Modular integer kernels have explicit
overflow bounds. Full specialized rank proves that a finite family of the
characteristic-zero commutator words has a nonzero minor. Exactly traceless
seeds give the matching upper bound `sum(d_t**2 - 1)`. A smaller specialized rank
is only a lower bound and does not establish failure of controllability.

Reachability of those controls, the physical real form, exhaustiveness of the
sector list and valid code embeddings are additional premises. This rank rule
does not silently discharge any of them.

### Explicit supplemented gate model

For `operation_model: tensor_local_gates`, the checker proves local density and
checks that an available two-site gate sends a supplied nonzero product vector
to a vector of Schmidt rank greater than one. Both metrics and their tensor
product are checked. This is the imprimitive-gate criterion of
[Brylinski and Brylinski, Theorem 1.3 and the proof of Theorem 9.1](https://arxiv.org/html/quant-ph/0108062v1). Dense local
gates suffice for approximation to arbitrary accuracy. The model assumes that
the declared operations can be applied to chosen sites of arbitrary finite
registers, with product preparation and local readout. A supplied CZ matrix is
not evidence that an anyon theory implements CZ by braiding.

### Category-derived encoded register

`verification.encoded_braid` implements the following **fixed sufficient rule**.
Its finite hypotheses are checked by exact equations, certified inequalities
and finite-field rank. The following argument justifies the rule; no input
prose is read to decide whether an argument is persuasive. This is not a Lean
formalization or a universal decision algorithm.

Let `a` be a simple type and `c` a self-dual type with a three-dimensional
space V(aaa;c). All spaces V(aaa;t) are enumerated from N, with every fusion
multiplicity retained. F and R produce both exchanges on each space. Positive
invariant metrics and the braid relation are checked in every nonempty sector.
The existing local rule must prove SU(3) on c. A different sector c' must be
related by an invertible pairing J satisfying A_c^T J A_c' = J, and likewise
for the second exchange. Here c' labels the dual **representation**, not the
dual anyon type.

The simultaneous compact closure has a simple Lie ideal s mapping onto su(3)
in c. It is unique: different simple ideals commute, so at most one can map
nontrivially onto this simple target. Conjugation by the full closure preserves
this ideal because it preserves the kernel of the projection onto c.
The pairing fixes its action on c' to be contragredient. On other sectors:

- Dimensions one and two have no nontrivial s action.
- A four-dimensional sector is checked irreducible under both exchanges. A
  nontrivial s action could only be 3+1 or conjugate-3+1; its invariant line
  would be preserved by the full closure, contradicting that irreducibility.
- A three-dimensional sector is excluded when its exchange spectrum agrees
  with neither the code spectrum nor its inverse up to a common root-of-unity
  phase. Any shared s factor would be fundamental or contragredient. The two
  exchange actions would then differ only by a scalar, by their common
  conjugation action on s. Since both spectra lie in the declared root set,
  the finite phase comparison is exhaustive.

The small representation alternatives follow from the SU(3) dimension formula
in [Bouchard, Section 5.5.4, Lemma 5.5.3](https://sites.ualberta.ca/~vbouchar/MAPH464/section-representation-sun-tensors.html).
Other dimensions or failed sufficient exclusions remain unsupported/rejected
witnesses. It follows that, for every code-Hermitian traceless X, the
simultaneous infinitesimal action is X on c, -J^-1 X^T J on c', and zero
elsewhere. The supplied seed and its derived partner are checked Hermitian in
their metrics. On the irreducible code/partner spaces these metrics agree up
to positive scale with those of the unitary parent.

The rule next checks an actual B3 word z whose values are omega I on c,
omega^-1 I on c' and I on every other triple sector, where omega is a
nontrivial cube root. On six anyons, write z_L and z_R for this word on the two
triples. These braid words commute. The joint omega/omega eigenspace is the
code, with sector t equal to
V(aaa;c) tensor V(aaa;c) tensor V(cc;t).

For every t with N_cc^t > 0, the program derives inclusion E_t and inverse-tree
projection L_t from two F moves, retaining all ambient fusion paths. It checks
L_t E_t = I, the right-triple intertwining equations, and that E_t L_t is the
complete selector eigenspace projector (after adjoining the first triple).
Under parent unitarity this spectral projector is orthogonal in the physical
metric. No supplied rectangular embedding, discarded ambient channel or
Euclidean-metric assumption is accepted.

Let D be the isolated infinitesimal control above, and g the actual exchange
of the third and fourth anyons, derived on the full six-anyon space. The
following is a local proof, using linearity of the Lie algebra and invariance
under conjugation by the compact closure:

```
Hbar = (1/9) sum_{p,q=0}^2 z_L^p z_R^q g D g^-1 z_R^-q z_L^-p.
```

Thus i Hbar belongs to the reachable Lie algebra and commutes with both
selectors. Its compression to the code equals L_t g D g^-1 E_t, because the
selectors have the same scalar value on the code. The program computes this
matrix by applying g^-1, D and g on **all** ambient rows before projecting.
Compression alone would not prove reachability; the checked finite selector
identities and the preceding averaging argument supply it. This is coherent
unitary control in the closure, not postselection.

The 16 common local sl3 controls and this derived interaction are submitted to
the joint-rank kernel. Their commutators are reachable and traceless in every
code block. Full rank sum_t((9 N_cc^t)^2 - 1), together with the compact real
form inherited from the parent, supplies the full product of special-unitary
groups. See [D'Alessandro, Theorem 2](https://arxiv.org/html/quant-ph/0111133v1)
for the Lie-to-group generation implication. In particular, the **same**
U in SU(9) tensor I on the external multiplicity space is available in every
t, with coherent phases. Surjectivity onto separate factors would not suffice;
the rank is computed on tuples using common controls.

Coherent categorical composition then applies each such gate to two adjacent
triple blocks of a larger register. It acts identically on the external fusion
space, so a change of the surrounding fusion tree does not change the logical
gate. Arbitrary nearest-neighbor SU(9) gates generate the qutrit circuit model.
N_cc^1 = 1 provides a total-vacuum encoding for every positive even number of
blocks; an odd logical register can be padded by one block. Preparation and
readout assume creation of c,c pairs, specified multiplicity-one splittings
and measurement of the three distinct intermediate outcomes. The distinctness
and multiplicity conditions are checked; laboratory operations are not proved.

For any finite circuit with L gates and desired error epsilon, choose each
braid approximation within epsilon/L in the physical operator norm on the
entire direct sum of pair sectors. The telescoping inequality bounds total
error by epsilon, including intermediate leakage; final leakage probability
is at most epsilon^2. Compactness gives approximation by finite braids but no
efficient compilation bound. This proves the stated arbitrary-register
implication, not a conclusion extrapolated from sampled register sizes.

## Grouped anyon encodings

The optional `grouped_qutrit_v1` rule applies after the checks for the three-anyon
encoding above. The `grouped_fibonacci_v1` rule applies after the complete
Fibonacci subcategory check below. Both use the same verified fusion rules
as the gate theorem. For a qutrit, $a$ is the computational charge and $c$
is the triple total. The gate theorem gives connected control on the
logical space with the same action for every external charge and multiplicity.
This uniformity matters when some particles remain outside the computer.

### Selected splitting channels

For each simple source $r$, the unique vacuum channel identifies its dual.
A simple object is invertible precisely when $r\otimes r^\vee$ contains only
the vacuum. For each non-invertible $r$, follow the edges $x\to y$ of weight
$N_{xr}^y>0$ starting at the vacuum. Breadth-first traversal enumerates every
reachable charge. A path of length $k$ to $a$ specifies a left-associated
fusion tree for $r^{\otimes k}\to a$. Every prefix of a shortest path is
shortest, so summing products of edge weights over all shortest paths gives
the full multiplicity at the first possible $k$. This search terminates
after the last new label, with no cutoff on the tensor power.

Prepare the original code and split each $a$ into $k$ copies of $r$ using
the same normalized inclusion $j:a\to r^{\otimes k}$. The path in the result
lists successive total charges starting with $r$. Choose vertex index zero
at every step. Selecting that channel is an explicit operation assumption
when there are multiple choices. Naturality gives

$$
\beta_{r^{\otimes k},r^{\otimes k}}(j_1\otimes j_2)
= (j_2\otimes j_1)\beta_{a,a}.
$$

For $j_1=j_2=j$, each untwisted exchange of the two groups implements the
original exchange. The hexagon identities expand this into crossings of
constituents with the order within each group preserved. The original
first-pair measurement becomes a joint measurement on the first two groups.
The subobject argument also appears in
[Naidu and Rowell, proof of Lemma 2.4](https://arxiv.org/pdf/0903.4157v4#page=3).

### Vacuum pairs and collective charge measurements

A second preparation uses nested vacuum pairs of $r,r^\vee$. The active
particles have type $r$. Keep the partners outside subsequent braids.
Measure the total charge of the active group. Store successful groups and
retry failures with fresh pairs before computing. The number of mobile
particles excludes the partners and failed trials.

The exact-charge rule accepts a single label $b=a$ or $a^\vee$. With the
verified fermion centralizer the rule accepts either label in
$[b]=\{b,h\otimes b\}$. Choose the orientation requiring fewer particles
per group, preferring $a$ on a tie, and keep it fixed across the register.
In the ambient theory finer measurements can be grouped into these orbits.
In the fermionic application only sources in the verified centralizer are
used. Vacuum creation and measurements preserve total even parity including
the partners.

The dual encoding uses the reversed tree. Dualization transposes an
endomorphism in dual bases, reverses products and sends a crossing to a
crossing on the dual objects with reversed order. Thus the set of pure braid
actions on the dual tree includes the transposes of the original controls.
Transposition preserves the set of special unitary gates and sends the
identity on external channels to the identity. The triple total is self-dual.

For a qutrit, measure the first two groups in the original tree or the last two in the dual
tree, then measure all three. Keep total $c$ (or $[c]$). For each possible
triple of hidden labels the verifier enumerates every pair intermediate and
both vertex multiplicities for every accepted total. It requires precisely
three paths, each of multiplicity one, in the predicted total, and zero in
the opposite parity. Attaching $h$ toggles the intermediate according to
the parity of the measured pair and toggles the total according to the
parity of all three. The three readout orbits must be disjoint. This prepares
a known logical level without resolving a vertex index. The same pair
measurement reads the output level.

For the Fibonacci qubit take four groups with charge $a$ and vacuum total.
Here $a$ is self-dual and $a\otimes a=1\oplus a$. The measured charge of
the first pair fixes the charge of the second pair to be the same. Both
paths have multiplicity one. Measure the first pair and the whole block,
retaining vacuum total. The qubit rule uses exact charge readout.

Two observations ensure that the gates work for unknown internal states.

* The pure braid group has finite index. The closure of its image is closed
  and has finite index in the full image closure, since finitely many cosets
  still cover after taking closures. Its complement is a finite union of
  closed cosets, so it is open and contains the identity component.
  All continuous controls used by the register proof therefore remain
  available. Pure braids return each inclusion in the naturality equation
  to its position, acting identically on multiplicity spaces even when they
  are entangled with the unused partners.
* Move attached $h$ lines to the outside of the fusion tree. Each pure braid
  is a product of conjugates of double exchanges. The attachment lines have
  trivial double exchange with all accepted group totals and with one
  another, so the action on the logical lines is unchanged. This argument
  uses transparency inside the checked centralizer only. Individual
  constituents of a bosonic group may lie outside it. The readout projectors
  are transported by the same identification. Uniform control in every
  external sector makes the partners spectators.

### Success probabilities

For the two-pair measurement see
[Bonderson, Fig. 1 and Eq. (49)](https://arxiv.org/pdf/2102.05677v2#page=8).
For $k$ nested pairs, closing the inactive lines evaluates the quantum
trace of the charge projector divided by $d_r^k$. At the first accepted
power, the accepted summands have total multiplicity $m$ and each has
dimension $d_a$. The success probability is $p=m d_a/d_r^k$. Given three
independently accepted groups, the projector for one specified level and
the accepted triple total has one copy of dimension $d_c$ for every hidden
assignment. Its conditional probability is $q=d_c/d_a^3$. A fresh trial
with no stored groups succeeds for this level with probability $p^3q$.
For the four-group qubit the corresponding expressions are $q=1/d_a^4$
and $p^4q$.

The verifier also returns rational lower bounds as numerator-denominator
pairs. Set $(N_x)_{yz}=N_{xy}^z$ and $v=(\sum_x N_x)^2\mathbf 1$.
The unit makes $v$ strictly positive. The positive vector of quantum
dimensions satisfies $N_x d=d_x d$. Comparing $d$ with $v$ at the smallest
and largest ratios $d_y/v_y$ bounds $d_x$ between the minimum and maximum
of $(N_xv)_y/v_y$. Substitution of lower bounds in numerators and upper
bounds in denominators proves positive success without numerical
eigenvectors or a supplied dimension table.

## Calling the tools

Use the project's Python 3.12 environment and pinned requirements. No new
dependency is required. With `PYTHONPATH=prototype`:

```sh
python -m autotqft.search.braid_capability representation.json \
  --max-projective-elements 256 > proposed-certificate.json
python -m autotqft.verification.braid_capability proposed-certificate.json
python -m unittest autotqft.verification.braid_capability_test -v
```

The representation contains `conductor`, `generators` and `gram`. Each matrix
entry is a list of integer or rational-string coefficients in ascending powers
of zeta_n. Zero is `[]`, one is `["1"]`. Floats and expression strings are
rejected. Words are lists of signed one-based generator indices in
**matrix-product order**; for example `[1, -2]` denotes A B^{-1}. The verifier
input contains `representation` and `certificate`. Extra saved assessments have
no proof authority and are not used as premises. JSON input uses the existing
exact decoder, including duplicate-key rejection.

The Python entry `triple_from_fusion_data(data)` accepts sparse `N` rows
`[a,b,c,count]`, distinct `labels`, `anyon`, `total`, and `F` with its two complete
ordered bases plus matrix. Each basis entry is `[intermediate,mu,nu]`, with
zero-based multiplicity indices. F rows index the left fusion tree and columns
the right tree. `R` lists each required outcome's full multiplicity matrix;
`gram` is the left-tree physical metric. It derives A = R_left and
B = F R_right F^{-1}. These selected inputs do not by themselves prove a
complete category.

`joint_lie_span(data, prime=..., root=...)` accepts `conductor`,
`block_dimensions`, `seeds` and `adjoint_actions`. Each seed/action is one list
of matrices in the common block order. Optional progress callbacks are read-only
observers; their failure cannot alter the mathematical result.

The encoded rule accepts a `category` coordinate window and a `certificate`:

```sh
python -m autotqft.verification.encoded_braid encoded-input.json \
  --prime 241 --root 2 --output fresh-result.json
```

The coordinate window has `conductor`, `labels`, `unit`, sparse `N`, and lists
of F and R blocks. F records contain `objects: [a,b,c,d]`, the full ordered
`left_basis`, `right_basis`, and `matrix`. R records contain
`objects: [a,b,c]` and `matrix`. Multiplicity indices are zero-based exact
integers. Missing F/R is unresolved, never implicitly an identity matrix.
The certificate names the anyon, code and contragredient sectors, all triple
metrics, the local-density witness, the finite selector word/power/phase and a
Hermitian seed. The two-triple embeddings, all controls and all external
sectors are computed, not accepted from the certificate. Complete inputs are
copied; retained result views cannot mutate the checked state.

## Global centre admission

`verification.centre_braid` joins the exact encoded criterion to original
compact categorical data. It has no parameter for a saved parent verdict or
an external verifier function. `verification.centre` first invokes the existing
complete NF predicate on the original parent bytes, then checks positive
diagonal vertex metrics in a declared positive-root extension. Every F block
must preserve the induced tensor-product metric. This sufficient metric format
is not a general unitarizability solver.

A compact presentation contains the full half-braiding of each selected object
in a common parent basis, all fusion coefficients, and complete inclusion bases
for every ordered tensor product. The checker establishes:

1. Every half-braiding is invertible, is the identity on the unit, and satisfies
   coherence for every pair of parent simple objects and every outcome.
2. Each selected object is simple and the labels denote pairwise nonisomorphic
   objects. Exact invertible minors bound their Hom spaces above; the identity
   supplies the lower bound for endomorphisms.
3. Every tensor product decomposes completely into these objects. The full
   inclusion matrix is invertible in every parent block. Each inclusion
   intertwines half-braidings on a verified tensor-generating set of the parent.
   Coherence and naturality extend this to all tensor products and summands.
4. The selected collection contains the tensor unit and duals. The unit's
   restriction and half-braiding are checked explicitly. Simplicity, rigidity
   of the ambient centre and the unique vacuum fusion channels establish
   dual closure.
5. Each computational F/R block is reconstructed by composing these checked
   inclusions, the parent associator and the half-braiding, and compared in
   every coordinate and basis index. Schur identities are checked on all
   parent restriction copies. No unproved gauge equivalence is used.

Tensor-pair naturality is evaluated without expanding the dense tensor
half-braiding. With gamma_ab = F1 Gb F2^{-1} Ga F3, the full identity
gamma_ab I_right = I_left gamma_c is multiplied by the invertible
Gb^{-1} F1^{-1} on the left. Both resulting expressions are applied to every
column of every inclusion. This changes the multiplication order, not the
coordinates or equations checked. The original dense calculation and this
factorized calculation both accept the fixed large rank-26 pair (4,4).

These premises give a full braided fusion subcategory of the centre; pentagon
and hexagon coherence for its induced F/R follows by transport. Thus the
checker avoids materializing the unused full F table without omitting a
consistency requirement. This is a fixed construction theorem with exact
premise checks, not a semantic evaluation of a proposed proof. The mathematical
implementation is not itself formalized in a proof assistant.

The coefficient algebra may be K[v]/(v²−delta). Only units are inverted, so
checked identities and invertible minors hold at either complex root, even if
the polynomial splits. A root or irreducibility assertion is not assumed.
The window used by the encoded criterion must descend exactly to the physical
cyclotomic field K.

By the corrected unitary-centre equivalence in
[Galindo, Remark 3.1](https://arxiv.org/pdf/1209.2022v3), the admitted braided
subcategory is unitarizable. The checker does not require its supplied bases
to be orthonormal. Compactness and tensor-compatible inner products needed by
the register argument are transported along that equivalence. The independently
checked irreducible qutrit metric differs from the induced one only by a
positive scalar, which does not affect its special-unitary control algebra.

Only this joined entry may promote the conditional encoded result to `proved`,
with `category_universality: proved_for_declared_encoding_and_operations`.
The standalone finite-window entry remains conditional. Nondegeneracy,
modularity and novelty are not prerequisites for this computing theorem and
are not newly asserted by the joined check.

```sh
python -m autotqft.verification.centre_braid compact-input-directory \
  --prime 241 --root 2 --output fresh-result.json
```

The directory contains original `parent.spec.json.xz`, `metric.json`,
`centre.json.xz`, an `encoded.json` window/certificate, and `pairs/*.json.xz`.
The existing configured Julia runtime checks parent NF. Optional `--workers N`
parallelizes independent tensor-pair checks with fork workers; the default is
one worker and the mathematical denominator is unchanged. Configure numerical
libraries to one thread per worker and plan aggregate resident memory. Every
worker invokes the fixed exact predicate; no executable or saved result is
accepted from the input. The case-specific
`export_centre_rank26.py` extracts only mathematical inputs from the retained
research package; producer checks, timings and success flags are discarded.

### Checking additional sources

Use the current checkout with the extracted certificate inputs. The frozen
source in earlier reproduction packages predates this option.

```sh
python -m autotqft.verification.centre_braid input --physics physics.json \
  --prime 241 --root 2 --grouped-encodings --output fresh-groups.json
```

The same flag works on `encoded_braid` with its conditional statement and on
`category_braid` after a successful `fibonacci_subcategory` proof. These two
commands use exact charge readout. In Python use `grouped_encodings=True`.
The original verdict retains its original scope. A local density check,
a finite-image result or a failed gate proof gives no grouped gate claim.

Inspect `grouped_encodings.ambient` and, with verified fermion data,
`grouped_encodings.fermionic` for coverage under each operation model.
Each row of `sources` records the generator, its dual and the outcomes of
all positive powers. The `fixed_channel` path prepares a specific copy of
$a$. For `vacuum_pairs`, use the zero-based `readout_index` to look up
`vacuum_pairs.readouts`. Group positions are one-based. The mobile count
is per logical block. Probability bounds are exact integer fractions.
An unresolved row leaves that construction open for the indicated source.
The rule makes no claim about a binary vacuum-test-only protocol.

## Ordinary complete category input

`verification.category_braid.verify` takes original `spec@v3` bytes, a request
and a proposed certificate. It calls the maintained complete N/F/R verifier
itself. It then checks every supplied vertex metric, every F/R isometry and
braiding transparency through existing mathematical owners. It does not accept
a serialized positive category receipt instead of these checks. A positive
metric is sufficient, not a decision procedure for unitarizability. An identity
metric is merely the default proposed witness.

The shared matrix-transparency check evaluates every entry of each double
braiding, including off-diagonal entries and all multiplicity indices. If its
bounded local fields cannot represent the coefficients, explicitly allowed
native work uses the existing QQBar codec for exact sums of products. Optional
retained-data and subcategory readers pass `allow_native=False`; unsupported
arithmetic leaves their transparency result uncomputed. These algebraic
calculations do not themselves establish category coherence or unitarity.

The request selects a finite list of `(anyon,total)` three-anyon sectors and an
explicit conductor search bound. For each sector the native adapter reconstructs
both generators from the entire corresponding F block and every R block, with
all multiplicity indices. It also derives the physical Gram matrix from the
vertex metrics. A diagonal spanning-forest basis transformation is computed
exactly from the generators. This removes many radicals caused by orthonormal
normalization without presuming a named category or replacing its actual data.
The existing coefficient-field owner checks every coordinate in its physical
embedding. A failure to find a cyclotomic field within the requested bound is
an explicit nonresult, not a nonuniversality theorem.

For odd `n`, Q(zeta_n) contains roots of unity of order `2n`. The local spectrum
checker now distinguishes the coefficient generator's order from that of the
full roots-of-unity group. New witnesses specify `spectrum_order`; the checker
allows only the supplied generator or the exact full torsion generator
`-zeta_n^((n+1)/2)`. Previously issued witnesses without this field retain their
literal field-generator convention. Galois trace calculations still act in the
original coefficient field.

### Global sufficient rules

The ordinary entry currently has two global rules, with different conclusions.
Neither requires category names or identity labels as evidence.

For `fibonacci_subcategory`, a nonunit simple object x must satisfy exactly
`x*x = 1 + x`, with no other outputs anywhere in the parent fusion table. All
nonunit F/R data of this closed subcategory are checked. In the basis ordered
by intermediate outcomes `1,x`, the nontrivial F matrix must be
`[[p,q],[s,-p]]`, where `p*p+p=1`, `p>0` and `q*s=p`. The other nonunit F
coefficient is one. The two exchange coefficients are exactly
`exp(-4*pi*i/5)` and `exp(3*pi*i/5)`, or their joint complex conjugates.

These equations check full braided equivalence, not just the fusion rules.
Indeed, since `p>0` and `q*s=p`, choose the scalar vertex gauges
`u_xx^1=q/sqrt(p)` and `u_xx^x=1`, with identity unit gauges. They transform
the canonical symmetric Fibonacci F matrix into the actual supplied matrix.
The F coefficient with vacuum total and the two self-exchange coefficients
are unchanged. Thus every nonunit coordinate is bound in one consistent vertex
gauge; there are no additional subcategory coordinates to leave unchecked.

[Freedman--Larsen--Wang, Theorem 6.2](https://arxiv.org/pdf/math/0103200v1),
restricted to genus zero, supplies density on the resulting vacuum fusion spaces.
Four x anyons of total vacuum encode one qubit. Disjoint vacuum-total groups
give a tensor-product logical subspace of the larger vacuum fusion space.
An arbitrary logical unitary extends to a unitary of that full space; density
approximates the extension, including arbitrarily small leakage. Reflection
complex-conjugates all matrices and preserves this conclusion. Preparation and
fusion-charge readout are assumptions. The implemented certificate gives no
explicit gate compiler, uniform complexity guarantee or finite exact
leakage-free entangler. A fully matched subcategory also suffices when embedded
in a larger verified unitary braided category: encoding can stay inside it.

For `pointed_obstruction`, every ordered tensor product in the complete N table
must have a single outcome of multiplicity one. Induction on the number of
leaves then makes every fixed-label, fixed-total fusion space zero- or
one-dimensional. There is no fusion-space qubit on which braiding can implement
universal gates. This is an all-strand obstruction for the declared encoding
and operation model, not an obstruction to supplemented measurements, changes
of surface topology, defects or additional microscopic gates.

Other cases retain scoped local conclusions. A finite B3 image, an unsupported
higher-dimensional density criterion, or a bounded search failure never supplies
a negative arbitrary-register claim. Nondegenerate unitary braided structure is
reported separately from these computational conclusions.

### Calling the ordinary entry

The request is ordinary JSON, for example:

```json
{"sectors":[{"anyon":"tau","total":"tau"}],"max_conductor":32}
```

With the normal Python and Julia environments configured:

```sh
python -m autotqft.search.category_braid category.json request.json \
  --max-projective-elements 32 > proposal.json
python -c 'import json; d=json.load(open("proposal.json")); json.dump(d["certificate"],open("certificate.json","w"))'
python -m autotqft.verification.category_braid category.json request.json certificate.json
```

An optional `gram` maps each nonzero vertex `a|b|c` to an exact square matrix in
the original category's algebraic-literal format. Its full domain is checked.
The proposer has no complete-category validity authority. Receiving recomputes
the complete category checks, metrics and matrices, and replays every supplied
local certificate. The existing compact-centre entry remains the way to verify
the rank-26 register theorem without flattening its enormous full F table.

The Python entry accepts an explicit `environment` and an absolute monotonic
`deadline`. These apply to category admission, metric/recoupling checks and
scalar or matrix transparency, including native coefficient arithmetic and
cached products. `JULIA_BIN` and `JULIA_VERIFY_PROJECT` must both be configured.
Missing configuration, failed native execution and exhausted budgets return
`unresolved`; they do not reject the mathematical certificate. Optional retained
data readers still disable native arithmetic explicitly.

Inside an externally managed foreground job, call the ordinary verifier or
`centre_braid.verify` with `native_new_session=False`. Their Python APIs default
to standalone ownership; their command-line entries and the qualification driver
select foreground ownership explicitly. The choice reaches parent admission,
recoupling, transparency and optional Julia sysimage resolution. Coefficient
construction keeps its original foreground default. Internal deadlines still
clean up the owned native work, while external stop reaches the common job
group. This cooperative convention does not establish containment of arbitrary
programs that deliberately detach; that remains within
[#519](https://github.com/TanTsiChen/autoTQFT/issues/519).

A fermionic physical application must additionally bind the relevant
super-modular sector, parity convention and distinctions available to fusion
readout. Measurement-assisted universality and efficient gate compilation
require separate rules. Finite experimental gate words and error bounds can
be additional products but cannot replace the arbitrary-accuracy argument.

### Joined fermionic interpretation and physical readout

The compact-centre entry accepts an optional `--physics physics.json` request
with `fermionic_structure`, `fermionic_encoding` and `readout` fields. It first
checks complete original category admission, then computes double braiding
directly from its half-braiding morphisms. Exact generation and centralizer
tests establish ambient nondegeneracy, the specified fermion and its full
super-modular centralizer. No supplied S/T data, named category, saved verdict
or semantic assertion is a substitute.

`verification.fermion_encoding` checks free local-fermion pairing, optional
exhaustive nonsplitting, a fusion-closed encoding, vacuum-pair preparation and
distinct readout orbits. Its local functions require the global category
premise; `verification.centre_braid` discharges it and the register-control
premise in the same invocation. The resulting fermionic universality claim
concerns the declared vacuum-total even-parity register and preparation/readout
operations. It is not an assertion about all parity sectors or an ordinary
modular quotient.

`verification.fusion_readout` reconstructs generators and probabilities from
the bound N/F/R window. A unique positive invariant metric, checked by exact
irreducibility and isometry, fixes the physical normalization up to scale.
Predicted probabilities must agree exactly; a Euclidean coordinate norm and
rounded predictions cannot replace this check. The
[physical certificate](../reports/rank26-physical-capability-certificate-2026-11-10.md)
gives the proof of inheritance under the fermionic interpretation, operational
assumptions, finite witnesses and reproduction commands. No hypothesis about
physical preparation is converted into a verified laboratory capability.
