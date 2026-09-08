# Z14 relative-tower propagation differential

Date: 2026-09-05

## Outcome

PRES10 qualifies exact constructive propagation for the fixed complete Z14
rho-orthogonality workload. The candidate constructs the proved degree-48
base from every distinct raw source scalar except `sqrt(delta)`, adjoins
`sqrt(delta)` only as a relative quadratic generator, and never constructs or
enumerates a degree-96 absolute simple field. It then propagates coefficients
through the existing rho formulas and compares every source term exactly with
the ordinary `QQBar` computation.

The terminal run returned all preregistered scientific and resource checks:

- 46 raw source occurrences, 36 distinct values, and 34 non-rational values;
- 35 base values and 33 non-rational base values after removing only
  `sqrt(delta)`;
- absolute base degree 48, relative extension degree 2, and tower absolute
  degree 96;
- exact replay of every raw source coordinate and its required conjugates;
- exact term-map equality for all 28 rho images and all 28 adjoints;
- 38,416 operand occurrences and 406 distinct derived coefficients, each
  replayed exactly through the pinned embedding;
- all 784 grouped tower-field inner products equal to the exact Kronecker
  delta;
- 958.066880125 seconds for the fixed core, below the
  1,317.651463700-second ceiling;
- 9,106,767,872 bytes maximum RSS, below the 9,703,620,608-byte ceiling; and
- zero worker swaps and terminal status 0.

This is a positive fixed-workload arithmetic result. It is not a compiler
backend selection, complete Z14 compilation, category, verifier, identity,
novelty, model, writer, or release result.

## Fixed evidence

- frozen code commit:
  `ad0351efc2767b927883731da00f140d5f051367`
- exact input SHA-256:
  `6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`
- external probe SHA-256:
  `92abdf016a378c9e9e3c7c31807c706bd1359f33eb571359d2a03fb992c34bba`
- run wrapper SHA-256:
  `1fc3e742087b91cc54faf31f89eefd021c99c3c22341e2d29c1535f1ffa8c6c5`
- frozen manifest SHA-256:
  `7cff2851c27c28528a9886f03c3b3793d67c517ea4169d6207b26021c451a6f3`
- terminal raw log SHA-256:
  `0645847207a8690e749974c22052664d350bf4f9006f835a6836b0262eb13642`
- formula-constant preflight SHA-256:
  `175d4e6f729bc3f01b66cbfa9c27c98a05e96027a87ff710637b45e684b2481f`
- runtime: FLINT 3.6.0 and Nemo 0.56.1
- elapsed process time: 1,182.98 seconds
- user/system time: 1,176.11/8.97 seconds
- maximum RSS margin: 596,852,736 bytes

The run began from zero in one visible `tmux` worker with one watcher. No
checkpoint or partial result was reused. The completed session was then
closed, and no worker was left running.

## Internal observations

The base-field constructor returned in 395.796636792 seconds. Its final
degree-48 exact-root enumeration was explicitly observable and took only
0.007385250 seconds. Constructing the relative quadratic layer and accounting
for the preceding base work returned at 408.201339375 seconds. All 36 source
coordinates then replayed exactly.

The earlier implementation attempt performed approximately 11,760 redundant
relative-field inversions inside the rho loops and did not return even its
first image in more than three minutes. The terminal implementation instead
uses exact identities already implied by the source equations,

```text
delta^-1                    = (delta - n) / n
sqrt(delta)^-1              = sqrt(delta) * delta^-1
sqrt(n)^-1                  = sqrt(n) / n
(sqrt(n)sqrt(delta))^-1     = sqrt(n)^-1 * sqrt(delta)^-1
```

checks each resulting product against one in both representations, and
precomputes the image-independent conjugates. Constant preparation took
0.068896083 seconds. The first image returned in 0.644031750 seconds, all 28
images returned in 96.565893209 seconds, and every image exposed a started and
returned event. Exact replay of the 406 derived coordinates took
232.344084916 seconds, bringing propagation to 329.216269042 seconds. The
784-product block returned in 156.704862833 seconds, with row milestones at
1, 7, 14, 21, and 28.

These timings identify repeated symbolic inversion as the rejected
implementation behavior, not a failure of the rho formulas or of relative
tower arithmetic. The periodic coordinate and row milestones also make every
long phase visible without per-operation log noise.

Two earlier attempts do not change the scientific result. Attempt 1 stopped
before construction because its diagnostic expected the wrong degree
histogram; exact classification showed that `sqrt(delta)` has minimal
polynomial `x^4 - 14*x^2 - 14`. Attempt 2 established the positive base and
tower prefix but was operator-stopped after stack inspection localized the
repeated inversions. Neither prefix is category or negative-method evidence;
attempt 3 restarted from zero and alone supplies the terminal result.

## Next boundary

PRES10 admits one separately preregistered minimal integration. The integration
must keep the existing Cuntz word-reduction and grouped coefficient evaluator
as the sole formula owner. It may add only the validated relative-tower
representation and formula-derived constants needed by that owner; it must
not copy the external probe into a second compiler path or introduce a broad
arithmetic framework.

The integration must retain ordinary `QQBar` as an exact differential oracle,
reproduce the complete 28-image/adjoint term maps, 38,416 occurrences, 406
coordinates, and 784 Kronecker checks on a frozen safe copy, and remain under
the same time, RSS, and zero-swap gates. Only that separate terminal may allow
one fresh complete Z14 compile. A returned complete specification would still
have to pass the existing independent verifier, identity, and retention path
before it could count as a category.
