Thread B, round 10: envelope mining

Completed bounded search: no qualified flagship. Twelve frozen cards were
audited. B1001 and B1006 survive the completed tests but fail the requested
qualification standard; four cards are refuted, four known/corollaries, and
two rejected at the significance gate. CARDS.md contains statements, proofs,
sources, specialization audits and limits. final_message.md is the explicitly
requested short final message; no additional summary document is generated.

All Python execution and testing MUST use:
  source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
  python scripts/<script>.py

inputs/ is read-only. All 32 input-manifest hashes were verified unchanged.
The continuation reuses the original 89 WZW records, 2,584 other family
records and extended-Haagerup center. It does not regenerate those corpora.
The failed original GAP build produced no completed group records. Its two
API errors were repaired and the missing group corpus was completed.

CORPUS AND CONVENTIONS

results/groups.jsonl has 1,081 Rep and 1,081 Double records: all 1,048 groups
of order <=100 (312 of order <=60), S_n and A_n for 5<=n<=8, PSL(2,q) for
q=7,8,9,11,13,16,17,19, eight AGL(1,q), six extraspecial groups, M11, M22,
and the independently constructed two-coordinate A13 fiber product.
There are 4,836 category presentations overall, not 4,836 inequivalent categories.
results/coverage_manifest.json gives per-family known/unknown invariant counts,
provenance and file hashes. results/smallgroups_expected.json is the independent
GAP NumberSmallGroups vector for all 100 orders; every count matches.

Delta=FPdim(C), b=max simple FPdim, g=number of invertibles, e=exponent of
their fusion group, N=FSexp. For modular categories N is the order of the
unit-normalized twists. linear_T_conductor is the order of the particular
chosen linear T normalization; changing the central-charge lift can change it.
It is not a claim about a canonical minimal conductor. WZW records use the
simply connected affine construction (B/D are Spin type, not all SO forms).
Cyclotomic polynomials use z=exp(2*pi*i/L); real comparisons use 192-bit Arb.
Ordinary radicals use the positive real square root; exceptional cubic data
specify their embedding. Display decimals never certify an inequality.

The family field determines modularity for group records: Double is modular;
Rep is symmetric and outside the modular-card scope. Rep Galois orbits mean
ordinary character-field orbits and are not pooled with modular canonical
Galois orbits. Unknown invariants are null/missing, never zero. Formula-valued
higher central charges and lens invariants are not claimed to be all evaluated.
F/R symbols are not reconstructed: categorical realization is supplied by
the construction or cited existence theorem. Bare rings remain separate.

ORDER OF WORK AND REPRODUCTION

1. Novelty preceded candidate-specific tests. The original gate is
   results/pretest_audit.json, 2026-10-17 08:03:34 UTC. The continuation's
   refreshed network/source audit is results/continuation_novelty_gate.json.
   Query files, responses, paper PDFs/text and timestamps/hashes are saved in
   results/literature/. A successful empty arXiv feed was sometimes labeled
   BLOCKED_OR_STUB by the original heuristic; CARDS.md explains that limitation.
   The withdrawn arXiv:2608.14972 is not used as a theorem.

2. Resume ONLY missing groups if necessary:
   python scripts/run_groups.py --gap <path-to-gap>
   The recovered GAP build reports 4.16dev and uses SmallGrp 1.7.0.
   results/toolchain.json records environment versions and source archive hashes.
   An ordinary full GAP installation may be passed with --gap instead.
   scripts/gap_system.g omits unused PrimitiveGroups/TransitiveGroups startup
   dependencies in the recovered minimal installation. Completed IDs are in
   results/groups_completed.ids. The runner skips them and archives only rows
   from incomplete groups before retrying. The original failure logs are retained.

3. Recompute analysis from the saved corpus, in this order:
   python scripts/mine.py
   python scripts/certify_frontiers.py
   python scripts/finish_gauntlet.py
   python scripts/verify_saved.py
   python scripts/verify_fibers.py
   None of these commands rebuilds category data. Do not run families.py or
   complete_invariants.py just to resume analysis: their old jobs are complete.

RESULT FILES

frontiers.csv: 6,760 displayed min/max frontiers over eleven allowed pairs.
frontier_certificates.json: all 6,760 winners certified using exact fields and
interval separation, with ties counted. No reserved FPdim/rank envelope is mined.
triple_frontiers.json: fixed family/g/exact-integer-b^2 rank maxima.
envelope_tests.json: B1001 passes 1,055 nonpointed modular records; B1006 passes
3,488 weakly integral modular records, with no missing applicable exponents.

product_gauntlet.json: 395 exact (N,e,b^2) signatures, 78,210 unordered pairs
with repetition, no failures. A prime-valuation certificate also proves B1006
for EVERY finite mixed product of these factors and arbitrary powers. B1001
product closure follows from multiplicativity of r/(g*b^2). This is closure
of the tested corpus, not a theorem about all categories.

fiber_gauntlet.json and fiber_derivations.txt: 723 pre-existing exact rows for
three common-quotient/common-complement families, with powers through 1,000
and symbolic inequalities for arbitrary powers. fiber_verification.json
rechecks them, independently recounts A13's eight commuting-triple parity
sectors using the supplied read-only verifier, and checks the explicit GAP
fiber at power two (rank 11,512, g=32, b=100, N=20).

walls.jsonl, condensations.jsonl, c15_wall.json and condensation_gauntlet.json:
6,358 electric walls (including Fun(S6/S5)) and 4,783 magnetic local children;
313 distinct local children. All subgroup conjugacy classes/normal subgroups
are covered for each SmallGroup through order 60. Full wall dimensions and
maxima are checked. Modular cards apply only to local children; all pass or
are excluded by B1001's nonpointed hypothesis.

small_counterexamples.json preserves the original three certificates.
exotic_center.json is the extended-Haagerup certificate. saved_verification.json
checks all 4,836 records and four refutations, including all 4,000 EH dimension
multisets. It also records the smaller SU(2)_3 counterexample to B1012:
central-charge order 40 > 16*2. The original SU(2)_11 example remains valid.

LIMITS

Nonabelian twists, all non-group condensable algebras, and general fusion
lattices/boundary counts are not exhausted. Missing coverage is explicitly
listed in the manifest and CARDS.md. Neither surviving envelope has a certified
ring-only counterexample or an established reduction of a named unresolved
problem. Novelty is RELATED, not proved new. FLAGSHIP.tex is intentionally absent.
