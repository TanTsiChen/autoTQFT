# Topological quantum computation

[autoTQFT](../../README.md) · [Contents](../README.md) · [Category research](../FUSION_CATEGORIES.md)

Which quantum operations can be approximated by exchanging anyons? The answer depends on the fusion space, the braid action on it and the encoding chosen for a register. autoTQFT accepts different inputs for these questions.

| Starting point | Calculation |
| --- | --- |
| Complete *N*, *F*, *R* | [Determine a fusion basis and derive its braid generators](#which-states-encode-a-qudit) |
| Matrices for a braid representation | [Test the action in the supplied space](#which-gates-can-braiding-approximate) |
| An encoding and a proposed proof | [Check which operations extend to a register](#when-is-an-encoding-universal) |

<a id="from-fusion-trees-to-gates"></a>

## Which states encode a qudit?

Fix three identical anyons of type *a* and a total fusion outcome *c*. A basis state specifies the outcome *x* of the first pair and a channel at each of the two vertices. The dimension of this [fusion space](anyon-theory.md#fusion-spaces) is

<p align="center">dim <i>V</i><sub>aaa</sub><sup>c</sup> = ∑<sub>x</sub> <i>N</i><sub>aa</sub><sup>x</sup> <i>N</i><sub>xa</sub><sup>c</sup>.</p>

A space of dimension *d* can encode one *d*-level system. [`FusionData.paths`](../../prototype/autotqft/verification/fusion_braid_paths.py) enumerates the paths for an ordered list of input labels and a fixed total. For a complete category, the following commands derive both bases and the braid action together.

### Derive an action from a category

Use the [exact calculation environment](../INSTALL_AND_OPERATE.md#exact-category-calculations) at the repository root. The [Fibonacci input](../../prototype/fixtures/braid_capability/fibonacci.json) has two simple objects and the rule τ ⊗ τ ≅ 1 ⊕ τ. Select the three-anyon sector with total charge τ.

```sh
out=$(mktemp -d "$AUTOTQFT_WORK/braids.XXXXXXXX")
f=prototype/fixtures/braid_capability/fibonacci.json
echo '{"sectors":[{"anyon":"tau","total":"tau"}],"max_conductor":48}' > "$out/request.json"
"$AUTOTQFT_PYTHON" -m autotqft.search.category_braid \
  "$f" "$out/request.json" > "$out/search.json"
```

In `derivation.sectors[0]`, `basis` is `[["1",0,0],["tau",0,0]]`. Each vertex has channel index zero because all nonzero multiplicities are one. The intermediate labels distinguish the two logical states. `right_basis` lists the paths when the last two anyons fuse first. `max_conductor` bounds the search for a cyclotomic representation of the entries.

## How do exchanges act?

An exchange of the first two anyons acts by the corresponding *R* block for each intermediate outcome. To exchange the second and third, change to the right fusion tree, apply its exchange and change back.

<p align="center">
  <a href="../assets/associator.png"><img src="../assets/associator.png" width="480" alt="The associator relates the trees fusing the last pair first and the first pair first."></a>
</p>

The diagram uses general labels *a*, *b*, *c* and total *d*. For the identical triple set all three inputs to *a* and fix the chosen total. In the [`FusionData.triple` convention](../../prototype/autotqft/verification/fusion_braid_paths.py), *F* has left-tree rows and right-tree columns. The two generators on column vectors are *R*<sub>left</sub> and *F R*<sub>right</sub> *F*⁻¹. For longer strings, `FusionData.act` applies an adjacent exchange to specified state columns.

## Which gates can braiding approximate?

A braid representation gives matrices for the elementary exchanges. A **projectively dense** image can approximate every unitary on the selected space up to an overall phase. A finite projective image has only finitely many possible operations up to phase. Either conclusion refers to the chosen representation.

With the search output above, run the representation check separately. The search tries to find a certificate and the verifier checks it for the supplied generators and inner product.

```sh
"$AUTOTQFT_PYTHON" - "$out/search.json" <<'PYTHON'
import json, sys
from autotqft.search.braid_capability import explore
from autotqft.verification.braid_capability import verify

data = json.load(open(sys.argv[1]))
sector = data["derivation"]["sectors"][0]
rep = sector["representation"]
proposal = explore(rep)
if proposal["certificate"] is not None:
    result = verify(rep, proposal["certificate"]).document
    print(sector["dimension"], result["status"], result["claim"])
else:
    print(proposal["assessment"])
PYTHON
```

The example prints `2 proved local_projective_density`. For an existing representation, provide `conductor`, `generators` and the appropriate positive Hermitian `gram` directly to [`explore`](../../prototype/autotqft/search/braid_capability.py). [`verify`](../../prototype/autotqft/verification/braid_capability.py) checks the proposed certificate with exact arithmetic. A bounded search can leave the question unresolved.

<a id="what-universality-requires"></a>

## When is an encoding universal?

A register requires a choice of logical subspace for each group of anyons. Exchanges across groups can mix logical states with other fusion channels. A universality proof must account for this **leakage** and show how to approximate entangling operations as well as the required single-qudit gates.

### Check the complete category

In the same shell, pass the proposed certificate and the original category and request to the independent verifier.

```sh
"$AUTOTQFT_PYTHON" -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["certificate"]))' \
  < "$out/search.json" > "$out/proof.json"
"$AUTOTQFT_PYTHON" -m autotqft.verification.category_braid \
  "$f" "$out/request.json" "$out/proof.json" > "$out/result.json"
"$AUTOTQFT_PYTHON" - "$out/result.json" <<'PYTHON'
import json, sys
with open(sys.argv[1]) as stream:
    report = json.load(stream)
print(report["status"], report["claim"], report["encoding"])
PYTHON
```

The result is `proved` for `arbitrary_register_braid_universality`. The [complete-category verifier](../../prototype/autotqft/verification/category_braid.py) checks the Fibonacci subcategory and applies the [Freedman–Larsen–Wang density result](https://arxiv.org/abs/math/0103200). Its register encoding uses **four anyons of total vacuum per qubit**. The two-dimensional triple calculation above establishes a separate local result. The register proof gives arbitrary accuracy without supplying a finite gate sequence.

### Check a specified encoding

For a proposed encoding, use the [encoded braid verifier](../../prototype/autotqft/verification/encoded_braid.py) with the required *N*, *F*, *R* blocks and a certificate describing the code sectors and control witnesses. The supported rule reconstructs two groups of three anyons and their boundary exchange. The [joint control calculation](../../prototype/autotqft/verification/joint_control.py) tests simultaneous action across sectors, including multiplicity spaces.

- [Encoded input format and command](../design/exact-braid-capability.md#calling-the-tools) — The result assumes the supplied blocks belong to a common unitary braided category.
- [Centre verification](../design/exact-braid-capability.md#global-centre-admission) — `centre_braid.verify` can discharge that assumption by checking the parent data, centre construction and the correspondence of the blocks.
- [Operations and readout](../design/exact-braid-capability.md#joined-fermionic-interpretation-and-physical-readout) — Physical use also depends on how states can be prepared and measured and which fermion parities are accessible.

[Research example — A qutrit encoding in the topological orders obtained from a rank-six fusion category](../RESEARCH_HIGHLIGHTS.md#topological-orders-and-quantum-computation-by-braiding)
