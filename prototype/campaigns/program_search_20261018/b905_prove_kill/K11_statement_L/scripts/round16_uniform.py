"""Uniform no-two-block-glue theorem and exact elementary phase checks."""
from itertools import product
from pathlib import Path
import json
import sys

from lattice_exact import binary_basis, binary_kernel, binary_span
from round9_phase import phase_equations, phase_span

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round16"


def partitions(n, minimum=1):
    if n == 0:
        yield []
    for first in range(minimum, n+1):
        for tail in partitions(n-first, first):
            yield [first]+tail


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    models = []
    sources = [(6, "results/round13/elementary_d6_realization.json"),
               (7, "results/round16/elementary_d7_realization.json"),
               (8, "results/round10/cube_d4.json")]
    for h, source in sources:
        data = json.loads((ROOT/source).read_text())
        if h == 8:
            # Reconstruct the archived cube graph in standard (a_i,b_i) coordinates.
            adjacency = [sum(1 << j for j in range(8) if (i ^ j).bit_count() == 1) for i in range(8)]
            H = [sum(((adjacency[i] >> j & 1) | (2 if i == j else 0)) << (2*j) for j in range(8)) for i in range(8)]
        else:
            H = data["glue_basis"]
        width = 2*h
        words = binary_span(H)
        support = [sum(bool(w >> (2*i) & 3) for i in range(h)) for w in words if w]
        assert len(binary_basis(H)) == h and min(support) >= 3
        B = [1 << j for j in range(h)]
        masks = [3 << (2*j) for j in range(h)]
        ann = binary_kernel(H, width)
        eq = phase_equations(B, ann, masks, 0, width)
        assert all(not rhs for _, rhs in eq)
        kernel = binary_kernel([row for row, _ in eq], width*h)
        assert len(kernel) == 2*h
        for v in kernel:
            phases = [(v >> (width*j)) & ((1 << width)-1) for j in range(h)]
            assert phase_span(B, phases, masks, 0) == ()
        models.append({"d": h, "b": h, "source": source, "glue_basis": H,
                       "minimum_glue_block_support": min(support),
                       "equations": len(eq), "coefficient_rank": width*h-len(kernel),
                       "phase_kernel_basis": kernel, "all_radical_phase_spans_zero": True})
    cases = []
    for m in partitions(8):
        odd = sum(x % 2 for x in m)
        heavy = sum(x > 1 for x in m)
        even = len(m)-odd
        hyperbolic = sum(2*x-2 if x % 2 else 2*x-1 for x in m)
        assert hyperbolic == 16-2*odd-even and odd % 2 == 0
        bound = heavy+even+hyperbolic+5*odd//2
        assert bound == 16+heavy+odd//2 <= 20
        cases.append({"character_ranks": [4*x for x in m], "d_if_length_two": len(m),
                      "odd_quarters": odd, "heavy_sign_hyperplanes": heavy,
                      "hyperbolic_absorption_cost": hyperbolic, "unused_radical_cost": even,
                      "triply_even_code_length": 8*odd, "Liu_rank_bound": 5*odd//2,
                      "total_rank_bound": bound})
    assert len(cases) == 22
    anisotropic = []
    for e, x, y, r in product((0, 1), repeat=4):
        word = (15 if e else 0) ^ (51 if x else 0) ^ (85 if y else 0) ^ (255 if r else 0)
        f = (e+(1+e)*(x+y+x*y)) % 2
        assert word.bit_count() % 4 == 0 and word.bit_count()//4 % 2 == f
        anisotropic.append({"coordinates": [e, x, y, r], "codeword": word, "anomaly": f})
    result = {"scope": "all positive even unimodular lattices with independent character signs, each character discriminant alternating of dimension two, and no nonzero glue word supported on at most two character blocks",
              "universal_bound": "r <= 5c/8", "all_glue_ranks_in_this_branch": True,
              "proof_dependencies": ["elementary phase normalization and radical equations", "positive Gauss sum of the square-compatible shift space", "hyperbolic absorption", "Liu triply-even code bound"],
              "proof_steps": ["pair equations supported on two blocks vanish; after normalizing negation all phases on 2J* vanish",
                  "toral translations in J/2L make section restrictions on J trivial; any two normalized sections differ by fixed toral translations",
                  "the maximal group is B plus J/2L; its anomaly is sum_i [e_i*m_i+(1+e_i)Q_i], independent of d radical bits",
                  "Q_i has dimension 4m_i-2 and Arf invariant m_i mod 2",
                  "impose e_i=0 for m_i>1, absorb hyperbolic summands, and apply Liu to the odd-m_i anisotropic triples plus one radical bit apiece",
                  "r <= c/2 + number(m_i>1) + number(odd m_i)/2 <= 5c/8, since 2*[m_i>1]+[m_i odd]<=m_i"],
              "rank32_partitions": cases, "phase_models": models, "H8_anomaly_embedding": anisotropic,
              "elementary_d6_new_closed_branch": "all alternating dimension-two blocks, independent signs, no two-block glue; both rank partitions, every lattice and gluing",
              "higher_elementary_applications": [7, 8],
              "unrestricted_uniform_bound_proved": False, "rank32_settled": False, "KILL": False}
    (OUT/"uniform_alternating_branch.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"rank32_partitions": len(cases), "phase_models": len(models),
                      "uniform_branch_rank_bound": "5c/8", "unrestricted_closure": False}), flush=True)


if __name__ == "__main__":
    main()
