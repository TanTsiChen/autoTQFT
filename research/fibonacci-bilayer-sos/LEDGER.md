# fibonacci-bilayer-sos: ledger

Append entries; never rewrite a past conclusion to match a summary. Change only
the `status`, `superseded-by`, and `updated` fields of an old entry.

Allowed statuses: PROVED-REVIEWED, PROVED, CONDITIONAL, NUMERICAL, CONJECTURE, OPEN, REFUTED, SUPERSEDED, ABANDONED.

Entry format (the checker parses entries outside code fences):

```text
### C1 — short name
- kind: claim | lemma | route | counterexample | construction | comparison | literature
- status: OPEN
- statement: exact statement with quantifiers and costs
- scope: assumptions, parameter range, access model
- evidence: journal/2026-01-01-derivation.md
- review: reviews/C1-verdict.md (or none)
- reopen-if: for REFUTED/ABANDONED routes, what new input would avoid the obstruction
- updated: 2026-11-14
Optional fields: version (hash of the checked file), packets (review packets built but
not yet answered), superseded-by, source (paper, version, theorem for kind literature).
```

### C1 — Unrestricted 3x3 strip bound
- kind: claim
- status: PROVED
- statement: At lambda=1 the five-weight six-rung-strip and full-layer SOS gives a total ground energy lower bound of -282547947206446099933798589/9233786610993070080000000 in J_ref units.
- scope: Full 8^9 Hilbert space on the identity-periodic 3x3 torus. Both complete layer spin contents and every longitudinal strip momentum.
- evidence: journal/proof.md
- review: none
- updated: 2026-11-14

### C2 — Five-weight relaxation ceiling
- kind: lemma
- status: PROVED
- statement: Six triples of rational Rayleigh witnesses with an exact positive slope-cancelling mixture give an upper bound of -30.55530953853 (outward-rounded) on the supremum over all five real weights.
- scope: Five-weight translated-strip relaxation in C1 only.
- evidence: journal/proof.md
- review: none
- updated: 2026-11-14

### C3 — Matched ED comparison
- kind: comparison
- status: NUMERICAL
- statement: Inquiry 0020 reports -29.449753241745466 and a Hamiltonian residual of 9.3146534380855954e-9 for the lowest M0_k00 ray. The covered momentum stars exhaust the physical ground-energy search by SU(2) and C4.
- scope: Same total Hamiltonian, coupling, boundaries, local spaces and J_ref convention as C1.
- evidence: input/ed_0020.tsv
- review: none
- updated: 2026-11-14

### C4 — Rotation-averaged strip SOS
- kind: claim
- status: PROVED
- statement: E0/J_ref is at least -279780785035677825582101189/9233786610993070080000000. The rotated-strip Hamiltonian recomposes the same global operator by averaging four rotations and nine translations.
- scope: Full identity-periodic 3x3 spin-(3/2,1/2) bilayer at lambda=1, no physical charge restrictions. All 21 Gram blocks are retained for the two layers and strip.
- evidence: journal/proof.md
- review: none
- packets: reviews/C4-packet.md
- updated: 2026-11-14

### C5 — Eight-weight relaxation ceiling
- kind: lemma
- status: PROVED
- statement: Every choice of five intralayer fractions and three axial differences gives a relaxation value below -30.27711222308 (upper display rounded outward). Nine independently retained triples of integer Rayleigh vectors yield a positive rational mixture with all eight slopes exactly zero.
- scope: The eight-parameter rotation-averaged strip family. Comparing to the matching retained ED value gives a minimum difference greater than 0.8273589813.
- evidence: journal/proof.md
- review: none
- packets: reviews/C5-packet.md
- updated: 2026-11-14

### C6 — SOS with adjacent parallel strip marginals
- kind: claim
- status: PROVED
- statement: The global lower bound is -838433623224101068719604697/27701359832979210240000000. The row multiplier telescopes in the exact decomposition. All three strip characters and both complete layer decompositions passed PSD replay. It raises C4 by 0.0328045947351125485 and also exceeds the ceiling C5 on the previous family.
- scope: The same unrestricted 3x3 model, physical rung space, lambda, boundaries and energy units as C4. Eight scalar row-chirality multipliers select one dual witness for the complete overlap equality.
- evidence: journal/row-proof.md
- receipt: ${RUNS}/fibonacci-overlap-20261114/lower/receipt.json
- review: none
- packets: reviews/C6-C7-contract.md
- updated: 2026-11-14

### C7 — Full shared-row relaxation excludes the ED accuracy target
- kind: claim
- status: PROVED
- statement: For every choice of the eight real redistribution weights and every Hermitian row multiplier, the best possible SOS objective is at most -29.640123026717138 (rounded upward). Every entry of the marginal difference vanishes for nine feasible local triples. A positive rational mixture cancels the eight affine slopes exactly. Relative to the stored numerical ED reference C3, the unavoidable difference exceeds 0.19036978497167.
- scope: Adjacent parallel two-row strips in both lattice directions, complete 512-dimensional common row, two independent whole-layer PSD components with the inherited eight scalar constraints. No larger support or additional whole-layer/strip marginal conditions.
- evidence: journal/row-proof.md
- receipt: ${RUNS}/fibonacci-overlap-20261114/cover-cuts/receipt.json
- review: none
- packets: reviews/C6-C7-contract.md
- updated: 2026-11-14

### C8 — Lower witness with complete layer and row marginal equalities
- kind: claim
- status: PROVED
- statement: E0/J_ref is at least -46362607191197044547183873/1538964435165511680000000. The two new equality multipliers transfer their strip action exactly into the corresponding whole layer. Every one of the 21 Gram blocks was separately replayed. The total-energy difference to C3 is 0.676093809561385669.
- scope: Full periodic 3x3 bilayer at lambda=1. Both complete same-species six-spin reductions and the existing full adjacent row equalities in both orientations. The lower witness uses 29 linearly independent scalar operator directions.
- evidence: journal/layer-proof.md
- receipt: ${RUNS}/fibonacci-layer-marginals-20261114/quartic/receipt.json
- packets: reviews/C8-C10-contract.md
- review: none
- updated: 2026-11-14

### C9 — Ceiling on the retained scalar directions
- kind: lemma
- status: PROVED
- statement: The supremum using C8's 29 independent scalar directions is at most -29.641093804086830, rounded up. Thirty positive rationally weighted trial triples cancel all independent coefficients. Comparing to C3 leaves at least 0.19134056234136 of total energy.
- scope: The span of the 38 input coefficients in the implemented dual search. This witness covers no larger Hermitian multiplier space.
- evidence: journal/layer-proof.md
- receipt: ${RUNS}/fibonacci-layer-marginals-20261114/scalar-bundle/receipt.json
- packets: reviews/C8-C10-contract.md
- review: none
- updated: 2026-11-14

### C10 — Physical trial feasible for the full strengthened relaxation
- kind: lemma
- status: PROVED
- statement: An integral bipartite physical trial has Rayleigh energy -960484857969938601877166249687366619917106028277441/32640583703120504850589645012967209154265109543440. Its true local partial traces satisfy every overlap equality. Its rational energy upper-bounds the physical energy and the full relaxation.
- scope: Same full finite model as C8 including all layer-strip and all adjacent shared-row identities. This upper endpoint is about 0.023660047275 above C3. Attainability of 1e-6 for arbitrary Hermitian multipliers remains unresolved.
- evidence: journal/layer-proof.md
- receipt: ${RUNS}/fibonacci-layer-marginals-20261114/physical-parent/receipt.json
- packets: reviews/C8-C10-contract.md
- review: none
- updated: 2026-11-14

### C11 — Complete Hermitian relaxation ceiling from a corrected strip transition
- kind: lemma
- status: PROVED
- statement: The full layer-and-shared-row relaxation optimum is at most −29.44976159412107221643018882456524, rounded up. Its minimal total-energy deficit from the numerical C3 comparator is at least 8.352375606216e-6. The 1e-6 target is excluded.
- scope: All Hermitian entries on the 512-dimensional row and both six-spin species factors (4096, 64), six strip supports, both axes, all preceding scalar transfers, the exact unrestricted 3x3 finite Hamiltonian at lambda=1.
- evidence: journal/full-hermitian-proof.md
- receipt: ${RUNS}/fibonacci-full-hermitian-20261114/full-ceiling/receipt.json
- packets: reviews/C11-full-contract.md
- review: none
- updated: 2026-11-14

### C12 — Full matrix lower-side numerical search
- kind: comparison
- status: NUMERICAL
- statement: The best of 17 full-support matrix evaluations was −30.097246605991245. Its PSD lower certification was not performed. C8 remains the separately certified lower endpoint.
- scope: The matrix variables use exact model symmetries to span the invariant multipliers. The scalar C8 decomposition is the starting point. A finite number of bundle cuts does not establish optimality.
- evidence: matrix_dual.py
- data: ${RUNS}/fibonacci-full-hermitian-20261114/bundle.log
- review: none
- updated: 2026-11-14

### C13 — Stronger full local ceiling at the 1e-4 target
- kind: lemma
- status: PROVED
- statement: The optimum of the complete shared-row and both layer/strip Hermitian relaxation is at most −29.45013730815144, rounded up. Its total difference from the C3 numerical comparator is at least 0.00038406640597596.
- scope: The same finite 3x3 physical model and the same untruncated local equalities as C11. The exact padding Rayleigh energy and stabilizer normalization strengthen the ceiling.
- evidence: journal/global-spectral-proof.md
- receipt: ${RUNS}/fibonacci-accuracy-20261114/local-ceiling.json
- packets: reviews/C13-C14-contract.md
- review: none
- updated: 2026-11-14

### C14 — Full system SOS lower energy and physical interval
- kind: claim
- status: PROVED
- statement: The complete finite algebra has global lower shift −3681219157097/125000000000. The exact physical Rayleigh upper endpoint gives interval width below 1.5040e-8. The certified lower shift lies 1.5030534e-8 below the C3 numerical comparator.
- scope: Full three-by-three periodic bilayer at lambda=1 in units of total J_ref energy, all physical weights and all momenta. The positive whole-system density enforces all earlier marginal identities. The square is global and has no bounded strip-support guarantee.
- evidence: journal/global-spectral-proof.md
- receipt: ${RUNS}/fibonacci-accuracy-20261114/global-receipt.json
- packets: reviews/C13-C14-contract.md
- review: none
- updated: 2026-11-14

### C15 — Energy intervals on the two larger periodic tori
- kind: claim
- status: PROVED
- statement: The 3x4 total ground energy lies between −52.993011925 and −45.842265259. The 4x4 total ground energy lies between −73.013704758 and −61.526274019. All printed endpoints round outwards.
- scope: The pinned physical spin-(3/2,1/2) bilayer at lambda=1 with only its shape changed. The lower witnesses cover all spin sectors. The variational upper witnesses use exact rational energy contractions. Accuracy at 1e-4 and the actual differences from ED remain open.
- evidence: RESULTS.md
- receipts: ${RUNS}/fibonacci-larger-tori-20261114/short-circumference/3x4/receipt.json and ${RUNS}/fibonacci-larger-tori-20261114/4x4/receipt.json
- packets: reviews/C15-C16-contract.md
- review: none
- updated: 2026-11-14

### C16 — Exact symmetry dimensions for larger-size reference spectra
- kind: lemma
- status: PROVED
- statement: Nine interlayer modes survive on each torus. The largest spin-3/2 layer block after resolving total spin and translations has dimension 21,554 on 3x4 and 3,165,696 on 4x4. A complete complex128 eigenvector matrix in that block requires 6.92 GiB and 145.83 TiB respectively.
- scope: Translation traces count the product states fixed on each cycle in each magnetic weight. The difference of adjacent magnetic multiplicities gives the independent total-spin copies per momentum. The sum weighted by the representation dimensions exhausts the full space. The dense storage estimate covers one layer block only.
- evidence: rectangular_tori.py
- packets: reviews/C15-C16-contract.md
- review: none
- updated: 2026-11-14

### C17 — Four-strip lower bound with a positive interlayer remainder and coupled upper trial
- kind: claim
- status: PROVED
- statement: On 3x4 the physical total energy lies in [−49.759742802, −47.873550116] with both endpoints rounded outwards. The width of the rational endpoints is 1.886192684675 rounded up. The strengthened reference lower bound is −50.033528495 and the interlayer remainder contributes at least 0.27378569389.
- scope: Same exact periodic spin-(3/2,1/2) Hamiltonian and physical scope as C15. The four-strip spectral Gram includes all translation and total-spin sectors. The full B reference energy is included. Two adjacent interlayer squares are audited in every effective-spin sector. The interacting variational upper state uses exact moment contractions and directed arithmetic. The 1e-4 target remains open.
- evidence: RESULTS.md
- receipts: ${RUNS}/fibonacci-3x4-full-layers-20261114/interlayer-pairs/receipt.json and ${RUNS}/fibonacci-3x4-full-layers-20261114/cubic-upper/receipt.json
- packets: reviews/C17-C18-contract.md
- review: none
- updated: 2026-11-15

### C18 — Upper certificate for the split reference-plus-remainder method
- kind: lemma
- status: PROVED
- statement: At α = 3/176, the sum of the separately minimized reference H₀ and positive remainder D on the 3x4 physical space is at most −49.144599386, rounded upward.
- scope: The ceiling uses two feasible variational states, one for each separate minimization. It applies to this weight and this split and makes no exclusion of a coupled certificate or of the physical accuracy target.
- evidence: four_row_cap.py
- receipt: ${RUNS}/fibonacci-3x4-full-layers-20261114/separate-cap/receipt.json
- packets: reviews/C17-C18-contract.md
- review: none
- updated: 2026-11-15

### C19 — Coupled physical SOS comparison on the periodic 3x4 torus
- kind: claim
- status: PROVED
- statement: On the identity-periodic lambda=1 Fibonacci spin bilayer with 12 rungs, the total energy obeys −47.902143790 ≤ E₀/J_ref ≤ −47.8753812883. With rational endpoints the width is at most 0.026762501674. The requested 1e-4 physical interval remains open.
- scope: All physical spins and lattice momenta. The shorted square comparison is at the complete finite operator-algebra level. The entire ground eigenspace has total spin zero and zero momentum, since every other sector is at least −47.78995093. No externally supplied ED number or presumed singlet sector is used.
- evidence: journal/rectangular-coupled-proof.md
- receipts: ${RUNS}/fibonacci-3x4-coupled-20261115/final-norm/full-B/receipt.json and ${RUNS}/fibonacci-3x4-coupled-20261115/transfer/receipt.json
- packets: reviews/C19-contract.md
- review: none
- updated: 2026-11-15

### C20 — Independent finite-MPS variational survey
- kind: comparison
- status: NUMERICAL
- statement: In the full physical central weight, the finite-MPS survey with the layer-contiguous snake order gives −47.52984092, −47.74796334 and −47.83317835 at bond dimensions 192, 320 and 512. A second seed constructed from the full bare layers reproduces their independently certified product energy −47.85317678508 in the physical MPO and gives −47.78934315 after truncation and optimization at bond 384.
- scope: Numerical Rayleigh values. They have no independent interval bound on arithmetic and do not replace either endpoint of C19.
- evidence: bilayer_dmrg.py
- receipts: ${RUNS}/fibonacci-3x4-coupled-20261115/layered-mps/survey.json and ${RUNS}/fibonacci-3x4-coupled-20261115/seeded-normal/survey.json
- review: none
- updated: 2026-11-15

### C21 — 3x4 physical singlet residual and full-system SOS

- status: PROVED
- claim: At lambda=1 on the identity-periodic 3x4 spin-(3/2,1/2) bilayer, the total ground energy divided by J_ref lies in [−47.8768838752, −47.8768270899]. The rational width 0.0000567853 meets the 1e-4 target.
- scope: Full finite Hamiltonian on twelve rungs. C19 certifies all competing sectors. Counting within its zero-momentum total singlet and a separately replayed Rayleigh trial give the two endpoints. The SOS uses full-system operators.
- mechanism: Index one below −47.676527265 and an interacting trial with a verified physical variance at most 0.000010720008. The trace on each two-dimensional trial plane supplies complementary coercivity. Completing the square gives the lower bound.
- checks: Cartesian eight-spin recoupling, direct twelve-site transfer actions on each species, exact character inversion, two contraction orders, complete B multiplets, upward-rounded residual and downward-rounded lower endpoints.
- evidence: journal/rectangular-singlet-residual.md, singlet_residual_certificate.py, singlet_ritz.py, singlet_coordinates.py
- receipts: ${RUNS}/fibonacci-3x4-singlet-accuracy-20261115/certificate.json and ${RUNS}/fibonacci-3x4-singlet-accuracy-20261115/replay.json
- packet: reviews/C21-contract.md
- review: independent specialist review pending
- updated: 2026-11-15

### C22 — Physical 3x4 total energy at 1e-8 accuracy

- status: PROVED
- claim: At lambda=1 on the identity-periodic 3x4 Fibonacci bilayer, the full physical ground energy divided by J_ref is between −47.8768295235574 and −47.8768295221328. Its rational width is 7123/5000000000000, or 1.4246e-9.
- scope: Full twelve-rung Hamiltonian and total energy. The independent sector exclusion and in-sector level count are inherited from C19 and C21. The square may act on every rung.
- mechanism: Four block-Krylov corrections from the C21 trial. Independently contract the full residual and the centered Rayleigh numerator, weighting the latter's arithmetic errors by the ket and bra block norms. C21's physical gap turns the certified variance into a complementary-square lower bound.
- checks: Complete outgoing spin and momentum, including layer spin six. Both contractions use the pinned physical kernel. Controlled small-spin replay, direct Cartesian and orbital checks, exact two-dimensional-spectrum test and regression suite pass.
- evidence: journal/rectangular-singlet-precision.md, singlet_refinement.py, singlet_precision.py, singlet_tight_certificate.py, singlet_precision_check.py
- receipts: ${RUNS}/fibonacci-3x4-singlet-1e8-20261115/certificate.json and ${RUNS}/fibonacci-3x4-singlet-1e8-20261115/replay.json
- packet: reviews/C22-contract.md
- review: independent specialist review pending
- updated: 2026-11-15

### V1 — Publication replay and collaborator review preparation
- kind: comparison
- status: NUMERICAL
- statement: Fresh replay reproduces the C14 global lower endpoint and the complete C22 precision receipt. The 33 regression tests, two precision tests and three coordinate/operator comparisons pass. The final 3x4 replay reuses the original all-sector and second-level certificates.
- scope: Existing finite 3x3 and 3x4 physical intervals. This execution check does not constitute independent specialist proof review, a new energy bound or a phase claim.
- evidence: journal/publication-check-20261116.md
- packet: reviews/C14-C22-publication-contract.md
- review: none
- updated: 2026-11-16
