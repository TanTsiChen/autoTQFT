# The semion category

[autoTQFT](../../README.md) · [Contents](../../docs/README.md) · [Getting started](../../docs/INSTALL_AND_OPERATE.md)

The [semion input](../../prototype/fixtures/braid_capability/a1-level-1.json) labels the vacuum `0` and the semion `1`. Two semions fuse to the vacuum. For three semions, changing the fusion order contributes a phase of −1. Exchanging two semions contributes *i*.

<p align="center">
  <a href="../../docs/assets/fusion-braiding.png"><img src="../../docs/assets/fusion-braiding.png" width="595" alt="The single-channel semion example assigns a scalar to each allowed change of basis and exchange."></a>
</p>

## Verify and interpret the data

Use the [Python and Julia environments](../../docs/guides/environments.md#theory-environment-setup) and run the following commands from the repository root. The first creates a proof from the supplied data. The second reopens that proof. The third evaluates the physical interpretation of the given braiding.

```sh
example=$(mktemp -d "$AUTOTQFT_WORK/category-example.XXXXXXXX")
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category verify \
  prototype/fixtures/braid_capability/a1-level-1.json "$example/category" --scope NFR
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category reopen "$example/category"
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.tqft "$example/category"
```

## Read the output

Both category commands return `verification_outcome` equal to `PROVED`.
In the last report, `status` is `evaluated`, which describes completion of
the calculation. The physical decision is `physical.status = interpreted`,
with `physical.type = bosonic_unitary_modular`. For other inputs, check
the decision and the accompanying reason.

The semion has topological spin *i*. In vacuum-first order the normalized modular matrix and the diagonal matrix of twists are

<p align="center">
  <a href="../../docs/assets/semion-data.png"><img src="../../docs/assets/semion-data.png" width="383" alt="S equals the two by two Hadamard matrix. The diagonal entries of T are 1 and i."></a>
</p>

There are two ground states on the torus. Reversing the braiding conjugates the semion twist while leaving the fusion rules and *S* unchanged.

[Category verifier](../../docs/category/verifier.md) · [TQFT interpreter](../../docs/category/interpreter.md) · [TQFT Python API](../../docs/reference/interpretation.md)
