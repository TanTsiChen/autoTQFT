# Z14 range-quotient structure diagnostic

Date: 2026-09-05

## Outcome

PRES11F returns a positive implementation-feasibility result and no category
or integration result. An external source-side diagnostic reproduced the exact
PRES11E Cuntz word reduction for all 28 Z14 rho image-adjoint products without
constructing a coefficient field or a field-valued result dictionary. It
accounted for every one of 499,408 matching contributions and the same final
247,156 output words.

The representation has enough repeated coefficient structure to justify one
compact quotient-aware exact evaluator. The 499,408 contributions use 31,052
unique operand pairs and only 6,493 unique coefficient signatures. Thus one
field value per output word is unnecessary: signature evaluation can reduce
the value count by 97.37 percent while retaining every word and contribution
in the exact quotient check.

This result does not retain code or prove the range relation. It only permits
a separately preregistered implementation differential. Ordinary `QQBar`, rho
orthogonality, covariance, an artifact bridge, F compilation, category
verification, identity, proposal, novelty, writer, product, and release
authority remain unchanged and closed.

## Exact structural profile

The diagnostic consumed the unchanged 7,032-byte exact-invariant artifact. Its
source reconstruction produced 28 rho images: the first fourteen contained
784 terms each and the last fourteen contained 588 terms each. Source-side rho
construction took 46.353797458 seconds.

The range contribution pass reproduced every PRES11E boundary:

- products 1--14 each had 21,952 matching contributions;
- products 15--28 each had 13,720 matching contributions;
- combined support reached 235,984 words after product 14 and 247,156 after
  product 15, then remained fixed through product 28;
- the full contribution pass took 1.752501625 seconds.

The global coefficient structure was:

- 406 distinct source operand coefficients;
- 31,052 unique ordered coefficient pairs, a 93.78-percent reduction from the
  499,408 raw matching contributions;
- 6,493 unique coefficient signatures for 247,156 output words, or about
  38.06 words per signature;
- signature sizes concentrated at fourteen terms: 5,253 signatures had size
  fourteen and 1,177 had size one; the only larger sizes were 21, 86, and 129;
- degrees -1, 0, and 1 contained 79,576, 88,004, and 79,576 words;
- direct expansion to the existing scalar-check depths would visit 153,664,
  537,824, and 153,664 word occurrences in those degrees, or 845,152 total.

The exact length distribution was:

- `(1,1)`: 196;
- `(1,2)` and `(2,1)`: 2,744 each;
- `(2,2)`: 10,976;
- `(2,3)`, `(3,2)`, and `(3,3)`: 76,832 each.

The target left lengths used by the current quotient expansion are two for
degree -1 and three for degrees 0 and 1.

## Why formal collapse alone is rejected

A coefficient-blind bottom-up application of
`sum_i S_i S_i^* = 1` collapsed only 588 complete sibling families. Because
each parent was already present, this removed 16,464 keys, or 6.66 percent,
and left 230,692 keys with the same 6,493 formal signatures. Its remaining
implicit expansion still contains 828,688 occurrences.

Therefore the next method cannot assume that syntactically identical
coefficient-pair multisets alone prove the range relation. Algebraically
different signatures must first be evaluated exactly; only equal evaluated
field values may share an integer label or collapse as Cuntz siblings. All
nonzero degrees must disappear exactly and the reduced degree-zero form must
be precisely the scalar identity. A deliberately altered contribution must
fail this check.

This is also why the already completed 784 rho-orthogonality equations are not
being treated as an automatic proof of range completeness. The rho images are
not represented here as one finite square homogeneous matrix, and the
repository continues to check the distinct Cuntz range relation explicitly.

## Controls, resources, and evidence

Before Z14 profiling, a small independent exact control compared global
coefficient-pair materialization with the ordinary sum of two Cuntz products.
The ten output terms agreed exactly. Incrementing one recorded pair
multiplicity changed the exact result and was detected.

The complete diagnostic took 251.73 seconds, used 1,808,777,216 bytes maximum
RSS and 1,464,993,904 bytes peak memory footprint, performed zero swaps, and
exited zero. Structural classification took 1.214377667 seconds and the formal
collapse audit took 0.583573042 seconds. No repository file changed.

Fixed evidence:

- repository checkpoint:
  `8d91431c4555516e9d742009fef5f1323ea0ecd3`
- exact input SHA-256:
  `6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`
- external work key: `pres11f-z14-structure.oQvGMs`
- external probe SHA-256:
  `e133b2b6313bd13ba2852db6c51f4d3980197af1e8f1f24f4387d25606616d84`
- run wrapper SHA-256:
  `595f139b87ceb298fe3ebdd0c254b99737876b6989fb879a189420c1df1ed35c`
- frozen manifest SHA-256:
  `90719d236ba669e7c0adf8cb24a61d272698d7d82a7c205fc0fcdd90767d4d33`
- terminal log SHA-256:
  `afe392de535c9aeef17b699d6717ee6033fec255fa0ce48223b8a85be774d9da`
- terminal-status SHA-256:
  `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`
- user/system time: 249.84/2.16 seconds

The diagnostic ran from one clean detached safe worktree in one visible
`tmux` session with one worker and one watcher. Both processes and the safe
worktree were removed after evidence capture; the external evidence remains.

The run also separated two previously conflated costs. Exact artifact decoding
took about 3.5 minutes before source rho construction began; it was neither
coefficient-field construction nor range work. The diagnostic printed an
unconditional start and return for source rho construction and every range
product. A successor must likewise emit terminal summaries unconditionally
and dynamically throttle only repeated interior progress.

## Next boundary

PRES11G may implement one compact, quotient-aware coefficient-image range
check through the existing grouped-evaluation owner. It may evaluate each of
the 31,052 unique coefficient pairs and 6,493 signatures once, intern equal
exact field values, and associate output words only with compact value IDs.
After contribution/signature state is released, it may reduce complete
equal-valued Cuntz sibling families bottom-up, adding any existing parent
coefficient exactly. Acceptance requires the reduced map to be exactly the
scalar identity, with all 499,408 contributions, all 247,156 words, all three
degrees, and one counted `RHO_RANGE_SUM` still accounted.

The materialized implementation remains the oracle on fixed small exact and
low-rank category controls. A perturbed signature/value must fail. Canonical Z3
specification hashes and the ordinary path must remain unchanged. Only after
the focused controls and complete development gate pass may one frozen Z14 run
start from zero under the unchanged 1,317.651463700-second core,
9,703,620,608-byte RSS, zero-swap, and zero-exit gates. Failure restores source
before any further method; success permits only a separate covariance and
full-context proposition.
