# Z14 direct-coordinate performance rejection

Date: 2026-09-05

## Outcome

PRES8 rejects per-value FLINT `qqbar_express_in_field` as the proposed fast
coordinate route for the complete Z14 rho-orthogonality workload.  The fixed
gate required field construction, all 406 exact coordinates, and all 784
field-backed inner products to take no more than 1,317.6514637 seconds, five
times faster than the 6,588.2573185-second PRES7 field core.  By the exact
128-coordinate checkpoint, construction plus coordinate work had already
taken at least 8,138.201 seconds.  The gate was therefore irreversibly
negative with less than one third of the coordinate denominator complete.

At the user's direction the worker was stopped after it began coordinate 164.
At least 163 coordinates had returned and passed exact QQBar replay; the last
aggregate checkpoint was 128/406.  This is a terminal method-selection result
but an intentionally incomplete execution.  It is not a failed coordinate,
non-membership result, category verdict, or contradiction of PRES7's complete
degree-48 membership and 784/784 exact orthogonality result.

No repository implementation was added.  The retained code boundary remains
the private coefficient-generic grouped evaluator accepted by PRES6.

## Fixed boundary and observed prefix

- frozen code commit:
  `13b1aa1711bc1779870d42dbc485fc2308bb5cf8`
- exact input: 7,032 bytes, SHA-256
  `6bf811bc00b201314a331b328d8f6081974ce66dbd6963e8cd97f5b721d300f0`
- external probe SHA-256:
  `beee76e8b7f2543143f700b4b4baa86bf0140918d699535edc3cc8806858a0b2`
- partial raw log SHA-256:
  `53451982f09f36392f7cd847ed2d65c8e9c06ca38ce291657a84a967c4d1985f`
- operator-stop sidecar SHA-256:
  `651d02842ffb995b65fc3212a0c35c6a12488c825b04095a618b76c9d5a42a8c`
- complete operand denominator: 38,416 occurrences and 406 distinct values
- relative prefix used to construct the home: 58 values
- resulting field degree: 48
- field construction: 338.308157042 seconds
- last complete aggregate coordinate checkpoint: 128/406
- coordinates begun at stop: 164/406
- coordinates known returned with exact replay: at least 163/406
- observed worker duration before stop: approximately 3 hours 9 minutes
- last observed resident set: approximately 3.91 million KiB

At checkpoint 128, 126 coordinates required 65,536-bit relation precision and
two required 32,768 bits.  Direct relation calls took 7,744.532 seconds and
the coordinate loop took 7,799.893 seconds.  Continued log growth, full CPU
use, and advancing coordinate starts distinguish the result from a stuck
worker.  The native relation algorithm was simply too expensive per derived
coefficient.

The first launch reached a successful direct-relation control but used an
external diagnostic polynomial with the wrong parent.  It was excluded before
the fixed science workload.  The corrected rerun changed no repository code
and used the defining polynomial's exact parent.

The interrupt ended the tmux foreground pipeline before its wrapper could
write `terminal.status`.  The raw log was left byte-for-byte unchanged.  A
separate sidecar records the user-requested stop, hashes the partial log, and
marks the execution incomplete without giving the prefix negative scientific
authority.

## Method decision and next boundary

The negative result localizes the mistake: PRES8 first constructed a suitable
degree-48 field, but then independently rediscovered coordinates for 406
coefficients that had already been derived from a much smaller invariant
alphabet.  Increasing relation precision or waiting for the remaining values
cannot repair the fixed performance gate.

The next bounded method experiment must instead construct exact field
coordinates only for the complete source-scalar alphabet needed by the Cuntz
formulas, then propagate paired QQBar/field values through those formulas.
The compressed alphabet has 46 occurrences, 36 distinct values, and 34
non-rational values.  Its naive conjugate closure has 54 distinct values, but
the already validated equations make those extra recognition inputs
unnecessary: pairing entries and `c` conjugate by inversion, `a` is unit
modulus, `conj(b[x]) = a[x] * b[-x]`, and the dimension radicals are real.
The diagnostic must replay these identities exactly before using them.  It
must then require:

1. exact replay of every source coordinate;
2. byte-for-byte term equality between the paired QQBar construction and the
   retained ordinary rho-image construction;
3. a consistent exact field coordinate for all 406 derived values and all
   38,416 occurrences;
4. all 784 field inner products equal to the exact Kronecker delta; and
5. the same fixed time, memory, and zero-swap gates before integration is
   considered.

This successor remains an external fixed-workload diagnostic.  It grants no
second Cuntz owner, general arithmetic framework, cache, resume surface, full
Z14 compile, model allocation, category, verifier, identity, novelty, release,
writer, or product authority.
