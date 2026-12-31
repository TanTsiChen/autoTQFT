# Category verifier

[autoTQFT](../../README.md) · [Contents](../README.md) · [Category research](../FUSION_CATEGORIES.md)

The verifier checks a complete presentation in exact arithmetic independently of how it was constructed. Use `NF` for a fusion category or `NFR` to check a specified braiding as well.

[Run a verification](../reference/categories.md#verify-a-presentation) · [Example with a wrong sign](#worked-example-with-one-wrong-sign) · [Read the outcome](#reading-a-result) · [Fusion tree conventions](anyon-theory.md#associativity-and-changes-of-basis)

## Channels and matrix entries

The fusion rules fix the required channels and matrix dimensions. The verifier checks the fusion rules, unit and rigidity conditions, completeness of the supplied entries and invertibility of the matrices. When a fusion multiplicity exceeds one, the channel indices distinguish independent basis vectors with the same labels.

## Pentagon equations

<p align="center">
  <a href="../assets/pentagon.png"><img src="../assets/pentagon.png" width="340" alt="Two sequences of associativity moves between fusion trees for four inputs."></a>
</p>

For four inputs, the two paths around the pentagon change the order of fusion in different steps. The products of *F*-matrices along the two paths must agree for every outcome. [Read the pentagon diagram](anyon-theory.md#the-pentagon-equation).

## Hexagon equations

<p align="center">
  <a href="../assets/hexagon.png"><img src="../assets/hexagon.png" width="339" alt="Reassociation and exchange moves around a braiding hexagon."></a>
</p>

Exchanging one particle with a fused pair must agree with exchanging it with each member of the pair, with the required changes of basis. The verifier checks [both directions of exchange](anyon-theory.md#the-hexagon-equations) for the supplied *F* and *R*.

## Reading a result

The result describes a specific input and scope. With `NF`, the verifier checks fusion data. With `NFR`, it also checks the supplied braiding.

| Outcome | What to do next |
| --- | --- |
| `PROVED` | Use the verified data. For a braiding, the [TQFT interpreter](interpreter.md) can check the additional physical conditions. |
| `DISPROVED` | Trace the violation to the submitted entries. Other solutions for the same fusion rules may exist. |
| `INPUT_INCOMPLETE` | Identify the missing channels and supply their matrix elements. |
| `INPUT_INVALID` | Check the format, coefficient representation and scope. |
| `UNSUPPORTED` | Check which representations the selected operation accepts. |
| `UNRESOLVED` | Inspect the reported reason. An unfinished computation leaves the question open. |

[Verify the semion example](../../examples/semion/README.md) · [Verification commands](../guides/categories.md#verify-a-complete-presentation) · [Reopen a proof](../guides/category-records.md)

## Worked example with one wrong sign

The [Fibonacci data](../../prototype/fixtures/braid_capability/fibonacci.json) have two simple objects, 1 and τ, with τ ⊗ τ = 1 ⊕ τ. In the fusion space of three τ anyons with total charge τ, the first pair fuses to 1 or τ. In that order the two diagonal entries of *F* are 1/φ and −1/φ, and both off-diagonal entries are 1/√φ, where φ = (1 + √5)/2.

From the repository root, run the following in the [exact calculation environment](../INSTALL_AND_OPERATE.md#exact-category-calculations). The Python example verifies the original input, changes the last sign, deletes that entry, then restores it and changes one exchange phase. All changes stay in memory.

```python
import json
from pathlib import Path
from autotqft.verification.category import verify

path = Path("prototype/fixtures/braid_capability/fibonacci.json")
data = json.loads(path.read_bytes())
key = "tau|tau|tau|tau|tau|tau"

def check():
    result = verify(json.dumps(data).encode(), braided=True)
    last = result.checks[-1]
    print(result.outcome, last["stage"], last["detail"])

check()
original = data["F"][key]
data["F"][key] = data["F"]["tau|tau|tau|tau|1|1"]
check()
del data["F"][key]
check()
data["F"][key] = original
data["R"]["tau|tau|1"] = {"rat": [1, 1]}
check()
```

The last stage reached in each calculation gives the following output.

```text
PROVED braiding both hexagon equations hold
DISPROVED fusion pentagon (tau,tau,tau,tau,1,1 | tau,tau,tau)
INPUT_INCOMPLETE intake presentation does not materialize its complete N/F/R universe (F 4/5, R 2/2)
DISPROVED braiding hexR (tau,tau,tau,1,tau,tau)
```

### Why the sign matters

The first violation comes from the [pentagon equation](anyon-theory.md#the-pentagon-equation) for four τ anyons. In the [verifier convention](../../prototype/jl/src/Verify.jl), the first four labels are the input anyons, the fifth is the total charge and the sixth is the fusion outcome of the first pair. Here both the total charge and the first pair’s outcome are 1, while the last pair fuses to τ. One path through the pentagon would therefore require 1 ⊗ τ → 1. This is forbidden, so the matrix element vanishes. The other path has two contributions. Consistency requires

<p align="center">0 = <i>F</i><sub>11</sub><i>F</i><sub>1τ</sub> + <i>F</i><sub>1τ</sub><i>F</i><sub>ττ</sub>.</p>

Since *F*<sub>1τ</sub> is nonzero, the two diagonal entries must have opposite signs and equal magnitude. Changing the last sign makes the terms add instead of cancelling.

### What the other two outcomes mean

Deleting the entry leaves only four of the five required *F* entries in this input. The verifier reports the missing information before testing the pentagon. Restoring the entry and changing the exchange phase lets the fusion checks pass. The failure now occurs at a **hexagon**, which tests whether the exchange is compatible with reassociation.

## External reference data

The [AnyonWiki audit](../../STATUS.md#anyonwiki-validation) applies the same checks to the multiplicity-free data of ranks one through seven in AnyonWiki, an independent public catalogue. The catalogue contained 989 links. Some point to the same input, leaving **619 distinct data sets**. Twelve distinct inputs, reached through 24 links, violated a pentagon or hexagon equation. An independent interval calculation on the original decimal data confirmed the violations.

[Verification data and scripts](https://github.com/TanTsiChen/autoTQFT/blob/manuscript-materials-v1/data/manuscript-materials/anyonwiki-verification.md)

[Audit and scope](../reports/anyonwiki-current-complete-data-audit-2026-11-05.md) · [TQFT interpreter](interpreter.md)
