D8 types 1, 4 and 5, rank 26
======================================

Types 1, 4 and 5 are closed at rank 26, including arbitrary compatible
phases and proper images. Every exclusion has independent replay. No
rank-26 action has been found. These statements concern the assigned
nonzero-square covers only; no exact D8 maximum is claimed.

| Type | Assigned tuples | Independently closed | Remaining |
| --- | ---: | ---: | ---: |
| 1 | 57,595 | 57,595 | 0 |
| 5 | 37,859 | 37,859 | 0 |
| 4 | 71,179 | 71,179 | 0 |

The type-4/5 exact union is checked by `scripts/verify_d8_progress.py` and recorded
in `results/d8_progress_verification.json`. The combined terminal
type-4/5 certificate remains `results/d8_endgame_verification.json`, with status
`PASS_D8_TYPES_4_5_CLOSED`. The extended terminal audit is
`results/d8_types_1_4_5_endgame_verification.json`, with status
`PASS_K18_D8_TYPES_1_4_5_CLOSED`.

The independent normal-form reconstruction is
`results/d8_normal_forms_verification.json`. Direct integer neighbor
inclusions, physical signed matrices, and a separate Schreier computation
recover non-root stabilizer Sylow orders 2^24 and 2^26, frame rank 8,
frame-sign ranks 18 and 20, and all 353 and 261 fixed-module contexts.
The separate eleven-model replay verifies the projective root square
forms, determinants, scalar sign kernels, and both Cartan orientations.
The representation argument covering arbitrary radical multiplicities
is retained in `d8_work/round14_d8_root_models.tex`.

The type-5 certified chain is

37,859 tuples / 4,800 physical parameter orbits -> 622 after joint
constraints -> 574 after actual signs -> 0 after signed images.

Its sign replay covers 421,738,736 subspaces and retains 301 candidate
sign spaces. The complete image replay covers the exact weighted mass
4,435,614,027,358,648,964 of ordered image continuations. These are cover
multiplicities, not a count of distinct actions. The final image proof is
`d8_work/results/d8_section_tree_images_5_verification.json`.

The type-4 scalar-top and normalizer replays recover 71,179 tuples in
13,220 physical parameter orbits. Joint replay leaves 940 tuples. The
complete independent actual-sign replay covers 51,719,435,579 subspaces
and retains 3,465 candidate spaces over 856 tuples. Its certificate is
`d8_work/results/round14_d8_residual_sign_paired_4_verification.json`.
The sign normalizer computation and its independent physical replay give
897 representatives, with no boundary exclusions. The weighted image
cover retains all 3,465 original candidate multiplicities.

The complete type-4 certified chain is

71,179 tuples / 13,220 physical parameter orbits -> 940 after joint
constraints -> 856 after actual signs -> 0 after signed images.

The independent signed-image replay covers the exact weighted mass
7,617,898,013,508,884,120. Its final certificate is
`d8_work/results/d8_section_tree_images_4_verification.json`.

Two full-sign type-4 rows also have separate independent exclusions:
representatives 87535 and 87540, of mass one each. Here the sign rank
is the full dimension of the fixed sign module, so the sign space is
unique without using an unfinished sign-cover certificate. When P/S=0,
all pure-root translation generators are determined and can be included
at every section prefix. The separate replay checks all 16,384 and 16
ordered continuations in
`d8_work/results/d8_fixed_root_prefix_verification.json`. This improves
the intermediate certified type-4 total to 70,325 closed and 854
remaining; the complete image replay now closes the rest.

The mathematical bounds and cover arguments are in
`results/d8_reduction.tex`. They retain the exact frame intersection,
apply ordinary and mixed polar forms to physical fixed spaces, and test
all image products when needed. If scalar negation occurs, its lift is
normalized by torus conjugation; square, commutation, and mixed-anomaly
phase equations are then necessary for every original choice of phases.
Images without scalar negation receive phase-independent bounds.
Both implementations retain all root couplings, proper images, scalar
characters, and Cartan orientations. A node or chart limit never closes
a tuple.

Root sign normalization is checked in
`d8_work/results/d8_root_characters_verification.json`: 30 integral
conjugators, 480 oriented translation identities, and 38 projected
non-root sign gauges. They fix the frame torus and preserve the required
root and non-root blocks. Pure-root GL(r,2) graph reductions have their
own physical verification in `d8_root_linear_verification.json`.

The image producer uses high-pivot section fibres and weighted root-graph
subspaces. Independent replays reconstruct coefficient-space nullspaces,
visit opposite charts, traverse groups on signed axes, and calculate
physical Gram matrices and quadratic Gauss sums. The phase replay
independently evaluates canonical cochains along every word. The type-4
image replay also saves completed rows atomically, bound to exact input
and source hashes. The original, checkpointed, and resumed replay agree
on the 3,145,728-image comparison case in
`results/d8_replay_journal_verification.json`.

All calculations write inside K18. K13 inputs remain read-only and are
snapshotted under `d8_work/`, with hashes in `results/d8_snapshot.json`.
`scripts/d8_run.py` enforces a continuous 3 GiB RSS guard. All Python
checks run in the required environment:

```bash
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
python -B scripts/verify_d8_endgame.py
python -B scripts/verify_d8_progress.py
```

The interrupted type-4 computation was resumed without repeating
completed production. The independent replay of 364 recovered rows
closes 933 of the 940 post-joint tuples. Opposite root-graph charts and
coefficient-space section fibres then exclude representatives 87533,
87536, 87537, 87538 and 87539. The exact, hash-checked union in
`scripts/verify_d8_image_seed_union.py` retains all 369 checked rows;
it derives no exclusion from a producer claim. The final independent
replay closes representatives 95177 and 95248 over respectively
450,359,962,737,049,600 and 342,273,571,680,157,696 continuations.

For small root-sign quotients, the graph-first drivers enumerate the
same weighted root graphs before the affine section fibres. The
separate verifier uses opposite graph charts and coefficient nullspaces.
The original interrupted checkpoint is preserved with its exact original
hash; the completed producer checkpoint has a separate filename.

The complete reproduction chain is `scripts/replay_d8.sh`, including
the full type-4 graph-first replay. That fresh replay uses
`d8_section_tree_images_4_full_verification.json` and its own checkpoint,
separate from the completed replay that reused certified rows.
E7 exact maxima and the closed base
maximum are outside this assignment. The
conditional all-involution KILL verification was not needed because
no rank-26 action survived.

The completed type-1 chain is

226,209 refined tuples -> 57,595 scalar-top tuples / 9,269 physical
parameter orbits -> 1,861 after joint constraints -> 1,421 after the
exact contraction/top/earlier-image union -> 0 after signed images.

K18 froze K13's inputs under `d8_type1_work/`; the original `d8_work/`
chain remains intact. The local physical replay recovers Sylow order
2^31, frame rank 7, sign rank 23, and all 17,211 fixed-module contexts
in `results/d8_type1_normal_forms_verification.json`. The local exact-set
union rebuild agrees with the frozen K13 certificate. The complete sign
replay covers 13,670,806,427 subspaces and retains 1,542 candidates over
479 parameter orbits. All candidates are included in the image replay.

The independent graph-first replay excludes 473 image rows. The separate
interleaved replay excludes representatives 103994, 194819, 194841,
194863, 194864 and 194874. The exact row union in
`d8_type1_work/results/k18_type1_images_verification.json` covers all
479 rows, with weighted ordered-image mass
649,451,692,584,730,514,533,217,176 and no survivors. Every reused row
matches its producer row exactly and has a completed independent proof.
The imported checkpoint is retained with its exact original hash.

The terminal type-1 audit checks 488 dependency files and 1,682 hash
edges, matches every physical parameter component, and joins the
zero-square and extension-exchange certificates. Thus type 1 has full
group rank upper bound 25; no exact maximum is asserted. Every one of
the 1,298 tuples reported at the start of this assignment is closed.
The replay commands are in `scripts/replay_d8_type1.sh`; its final check is

```bash
source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev
python -B scripts/verify_d8_type1_endgame.py
```

Type 2 remains separate. Its recorded union has 4,267 tuples before
signs and 3,968 after the complete sign replay. K13 has a completed
image producer and is independently replaying it. K18 has begun a
separate physical-normal-form check without duplicating that replay.
