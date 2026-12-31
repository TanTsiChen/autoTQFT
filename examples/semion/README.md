# The semion category

[autoTQFT](../../README.md) · [Contents](../../docs/README.md) · [Getting started](../../docs/INSTALL_AND_OPERATE.md)

The [semion input](../../prototype/fixtures/braid_capability/a1-level-1.json) labels the vacuum `0` and the semion `1`. Two semions fuse to the vacuum. For three semions, changing the fusion order contributes a phase of −1. Exchanging two semions contributes *i*.

<p align="center">
  <a href="../../docs/assets/fusion-braiding.png"><img src="../../docs/assets/fusion-braiding.png" width="595" alt="The single-channel semion example assigns a scalar to each allowed change of basis and exchange."></a>
</p>

## Verify and interpret the data

Use the [Python and Julia environments](../../docs/guides/environments.md#theory-environment-setup) and run the following commands from the repository root. The first creates a proof from the supplied data. The second reopens that proof. The third evaluates the physical interpretation of the given braiding and saves the full report. The last prints the main predictions.

```sh
example=$(mktemp -d "$AUTOTQFT_WORK/category-example.XXXXXXXX")
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category verify \
  prototype/fixtures/braid_capability/a1-level-1.json "$example/category" --scope NFR
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.category reopen "$example/category"
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.tqft "$example/category" \
  > "$example/report.json" 2> "$example/progress.log"
"$AUTOTQFT_PYTHON" - "$example/report.json" <<'PYTHON'
import json, sys

with open(sys.argv[1]) as source:
    report = json.load(source)
physical = report["physical"]
if physical["status"] != "interpreted":
    raise SystemExit(physical)
data = report["interpretations"][physical["branch"]]["data"]
print(physical["status"], physical["type"])
print("topological spins mod 1:", data["topological_spins_mod_1"])
print("torus ground states:", data["closed_surface_dimensions"][1])
print("central charge mod 8:", data["chiral_central_charge_mod_8"])
PYTHON
```

## Read the output

Both category commands return `verification_outcome` equal to `PROVED`.
The last command prints the physical decision and the main predictions.

```text
interpreted bosonic_unitary_modular
topological spins mod 1: [{'rat': [0, 1]}, {'rat': [1, 4]}]
torus ground states: {'rat': [2, 1]}
central charge mod 8: {'rat': [1, 1]}
```

The complete report is in `$example/report.json`. For other inputs, check the
[decision](../../docs/category/interpreter.md#read-the-decision) and the accompanying reason.

The entry `[1, 4]` is *h* = 1/4 modulo 1, so the semion has topological spin θ = exp(2π<i>i</i> <i>h</i>) = *i*. In vacuum-first order the normalized modular matrix and the diagonal matrix of twists are

<p align="center">
  <a href="../../docs/assets/semion-data.png"><img src="../../docs/assets/semion-data.png" width="383" alt="S equals the two by two Hadamard matrix. The diagonal entries of T are 1 and i."></a>
</p>

There are two ground states on the torus. Reversing the braiding conjugates the semion twist while leaving the fusion rules and *S* unchanged. [Compare the semion and anti-semion](../../docs/reference/equivalence.md#scalar-presentations) as fusion categories and as braided categories.

[Category verifier](../../docs/category/verifier.md) · [TQFT interpreter](../../docs/category/interpreter.md) · [TQFT Python API](../../docs/reference/interpretation.md)
