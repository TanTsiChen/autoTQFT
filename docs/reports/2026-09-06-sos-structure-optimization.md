# SOS structure and preparation optimization, 2026-09-06

This report concerns the finite total-energy SOS comparison pilot. The target
is absolute difference at most `1e-4` from the retained numerical reference;
the latter does not supply a certified upper bracket. These implementation
controls do not establish a new target-model precision result.

## Selected implementations and complete accounting

Commit `457b76bc` composes complete adjoint SU(2) multiplicity spaces with all
lattice characters for the global Heisenberg proposal, then injects the Gram
proposal into the original number-sector problem for full exact repair and
replay. The nine-site connected-plaquette basis has 2,215 words and 45
Hermitian cones; the largest complex cone has dimension 25. The original
problem contains 91,702 coefficient equations. No spin sector or momentum
is selected by a guessed ground state.

Commit `472bb5b1` streams all congruence contributions directly into original
coefficient equations. A common denominator and separate integer rational
and radical components give exact cancellation before float conversion.
The complete original Gram-coordinate transformation is not materialized.
On the periodic six-site connected-triple control, all 2,048 by 1,164 matrix
entries agree exactly with the old assembly (422,673 nonzeros): preparation
fell from 62.716 to 2.775 seconds. Three/four-site controls also compare every
entry, reconstruct generic complex Grams, solve the full/reduced problems,
and replay certificates including original-sector injection and observer
failure. Timings are local measurements, not a complexity or accuracy claim.

Exact signed equation orbits further use proper signed spin-axis permutations
and lattice translations, under the qualified global multiplier-free joint
Gram representation. Every original row is assigned. A negative stabilizer or
an absent row in the complete original expansion proves an orbit identically
zero; other orbits average all signed rows with an exact cardinality divisor.
Exact right-hand sides and lower-bound coefficients are checked. In the
six-site control, 2,048 rows reduce to 39 and 422,673 nonzeros to 14,745; all
original transformed rows reconstruct exactly, including 1,024 proved-zero
rows. This reduces equivalent numerical equations while the original problem
and final exact certificate retain the complete coefficient identity.

Commit `bf284a52` adds the hard-core local hopping optimality profile. It keeps
the shared density D matrix and adds the complete 19-word neutral nonidentity
operator span on every connected hopping triple. Two-local H makes each D
entry at most four-local, within the full weight-two ordinary Gram-product
span. Twelve-site honeycomb has 631 ordinary words, 221 D blocks, 4,192 D
probes and 132 stationarity probes. The old ordinary/D proof injects by zero
extension. CAR and higher-support Hamiltonians are outside this profile.
A nested bare-hopping level retains the same 220 triples with nine probes
per triple (three densities and six directed hoppings), plus the global
density block: 1,992 D probes total. It provides the first target-model
attempt to limit preparation cost; the 19-probe level remains a separately
declared enhancement. Small complete controls verify both levels' exact
certificates, their basis inclusion and the numerical ordering.

## Exact algebra controls

Single-probe commutators are reused separately by compilation and by the
coefficient-table-free Gram replay. On the four-site algebraic honeycomb
control, the complete serialized problem remains 5,435,361 bytes with SHA256
`267fd8b00807f1868a8f55fe4ec6de087920d1a656fda762ef570207ff9c343f`.
Compilation changed from 69.374 to 28.950 seconds; full D expansion changed
from 43.094 to 17.919 seconds, with identical coefficients on all 127 terms.

Commit `9d6ef607` short-circuits identical field objects in equality checks;
the same workload took 25.711 seconds. Commit `98be2998` avoids multiplying
exactly absent radical factors, reducing it to 9.235 seconds with the same
complete bytes. Independent polynomial reduction in
`Q[u,v]/(u^2-5,v^2-10-2u)`, existing exact-field controls, and the complete exact
SDP suite pass. Local hopping controls check the complete triple spans,
number preservation, local support, full certificate replay, injected solver
failure, and continued boson/CAR density behavior.

## External proposal review

Task-authorized tools-disabled Claude/Fable calls reviewed the SU(2) source,
local hopping construction and integer assembly. These responses are
untrusted proposal diagnostics. One response incorrectly proposed applying
Hilbert-Schmidt word-norm scaling to SOS coefficient columns. The exact
counterexample `ZZ + 2(+-) + 2(-+) = XX + YY + ZZ` and independent rotation
controls reject that change; a subsequent response conceded the error.
The local hopping direction was endorsed without a finite-level accuracy
guarantee. The integer-assembly review found no sign, index, denominator or
zero-cancellation defect. One earlier high-effort request exceeded the
provider output limit and returned no usable mathematical review.

Raw collaboration prompts, responses and logs were not durably archived;
automatic approval review rejected that archival action on project privacy
grounds. This report retains reviewed findings and independently executed
local controls, without raw conversation, private paths or provider settings.
