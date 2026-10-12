# Numerical receiving of repeated local physical conditions

This receives the contract at `6435b09c3` (PR #262) and prepares the finite
kagome ring-exchange benchmark in issue #257. The benchmark input and tests
add no production solver, projector, state protocol or constraint language.

## Scientific input

`harness/benchmarks/numerical/set-2/case-014` implements Eq. (3) of Zhu, Gong
and Sheng, J. Stat. Mech. (2014) P08012: one four-spin ring exchange on each
bow tie, with total Sz zero separately on every elementary hexagon. Energy is
in units of the ring amplitude. There is no added RK term, finite penalty or
substitution by the paper's distinct two-body Hamiltonian. The default finite
instance has 2 by 2 kagome cells, three spin-1/2 factors per cell.

The evaluator-only `kagome_ring_input.py` writes the ordinary model and
physical-condition files. Research receives their neutral joint transport,
without model identity or expected phase. The local conditions define the
question; they are not optional symmetry hints. Periodic aliases and omitted
open-boundary domain occurrences retain the contract's explicit semantics.

## Numerical qualification

The 43 existing lattice-condition, numerical-input and numerical-consumer
tests pass without skips. Four additional controls use the actual benchmark:

- An independent padded kagome graph recovers hexagons and bow ties by squared
  distances. Integer bit actions form the reference on the original physical
  product space. At 12 and 18 sites, independently selected supports and
  matrix-free restricted actions agree. The reference checks that H has no
  transitions out of the selected space.
- The complete 12-site restricted spectrum agrees with independent full-space
  projection. A standard native six-state solve agrees with that complete
  reference. This tests lowest-k values, not a proposed ground multiplicity.
- Saving and loading the retained vectors preserves physical indices. Local
  matrix elements, physical-site entropies and returned MES candidate Renyi-2
  entropies agree with independent full-vector contractions. The constrained
  many-body space is never reinterpreted as a new site tensor product.
- A globally conserved but locally violating exchange is refused. Replacing
  the local conditions by global Sz=0 produces a different, larger support.

Separate fresh-process construction observations, using the same operation:

| Sites | Hexagon equations | Allowed dimension | Sector construction seconds | Process peak RSS, MB |
| --- | --- | --- | --- | --- |
| 12 | 4 | 88 | 0.0042 | 123.1 |
| 18 | 6 | 464 | 0.0566 | 130.0 |
| 24 | 8 | 3,040 | 1.6181 | 430.1 |

RSS includes the Python/native runtime, Hamiltonian and basis-construction
temporaries; it is not the storage of the returned states. These measurements
qualify this finite input and a nontrivial overlapping-constraint count. They
are not a scalability bound for the 36--60-site literature calculations.
In particular, the current simultaneous-charge basis constructor retains
reachable suffix charge sets; many local constraints can grow those sets well
beyond the final selected dimension. Review that cost before a larger research
request rather than inferring it from the final vector size.

## Receiving boundary

The numerical owner accepts PR #262's contract and existing consumer boundary.
The independent numerical operations need no adaptation to consume this
finite diagonal case. Full-chain may receive the contract independently of a
larger scientific campaign. This report does not establish intrinsic order,
TEE, modular matrices, scalable constrained MPS or full release acceptance.
Issue #257 retains its generic-agent input-use qualification; the benchmark
catalog's prepared status is an input fact, not a phase result.

Raw qualification outputs remain outside the repository with the work unit.
Small regression controls and the actual physical inputs are retained here;
no large state archive or private execution configuration is published.
