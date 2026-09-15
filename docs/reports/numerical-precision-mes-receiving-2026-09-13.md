# Receiving numerical precision and MES corrections

The full-chain checkout receives the numerical owner's changes after
`ae4ad02e` through `acbcd0a5`. All 27 selected numerical source, test, skill,
design and result-report files match the delivery exactly. Existing integration
status, roadmap and task events retain their owners. This is a scoped receiving
increment, not a merge of the numerical session's experimental solver branch.

The changes preserve already resolved low-energy prefix precision during
adaptive refinement, keep precision polishing within the existing per-call
allocation, and establish real arithmetic for exactly Hermitian actions whose
complex factors occur only in diagonal products. Complete dense prefixes now
assess state precision when requested, rather than treating complete spectral
coverage as sufficient state precision. Historical policies retain their
original unassessed semantics.

MES basis assembly compares apparent linear independence with the measured
local direction uncertainty. Nearly identical shallow minima no longer become
a basis merely because their approximate coefficient vectors have full rank.
The uncertainty remains a local gradient/curvature estimate, not a certified
global optimization or direction bound. The complete combination denominator
and rejected combinations remain explicit.

Receiving validation passes 301 affected tests in 72.220 seconds, including
adaptive coverage/precision, real and complex actions, explicit numerical
execution, dense and partial studies, MES and full-chain consumers. The original
numerical reports retain the independent accuracy controls and adverse outcomes;
these receiving tests do not turn their finite qualifications into a phase
identification. Evidence uses work key `fullchain-release-implementation-672os02u`,
`numerical-receiving-tests.log` and the exact received patch.

The later real-symmetric ARPACK candidate at `f80901c9` is excluded from this
increment. Its independently confirmed missed degenerate ground multiplet and
broader adaptive qualification remain numerical-owner work. Neither the default
solver nor C's scope changes here. The assembled actual-agent release check and
scientifically useful full-chain finite-size study remain separate milestones.
