"""Independent rational-polynomial replay of one retained algebraic splitting.

No Julia, number-field solve, spectral fitting or original-proof rewrite.
The central-square spectral argument supplies the categorical meaning; these
checks bind the supplied binary coordinates to the exact original matrix.
"""

import argparse
import json
import resource
import signal
import time
from pathlib import Path

from flint import fmpq, fmpq_mpoly_ctx


def replay(parent, solution_path, pair_path, event):
    from autotqft.evidence import category as CATEGORY
    assert CATEGORY.reopen_receipt_archive(parent).receipt["body"]["outcome"] == "PROVED"
    home = json.loads((parent/"9746ca0cee632f45f9bb41c13d72c80a53aa3e2aa21b93a01a96f0dda0dd0b64.bin").read_bytes())
    source = json.loads((parent/"00f832ac9c3c73b2f3a624b9cd26d23af0def509fcd9d86aff7ac0e998754294.bin").read_bytes())["body"]
    solution = json.loads(solution_path.read_bytes())
    pair = json.loads(pair_path.read_bytes())
    assert home["fields"] == solution["coefficient_fields"] == pair["coefficient_fields"]
    assert source["order"] == source["multiplicity"] == 17 and source["pairing_parameter"] == 1
    assert pair["status"] == "exact_paired_binary_split"
    group = pair["group_support"][0]
    assert 1 <= group <= 8 and pair["group_support"] == [group,17-group]
    assert pair["row_convention"] == "input-row/output-column; inclusion*projection=1"
    assert pair["group_maps"] == "identity on each of the two one-dimensional group channels"
    ctx = fmpq_mpoly_ctx.get(("t","d","z"), ordering="lex")
    t,d,zbase = ctx.gens()
    one,zero = ctx.constant(1),ctx.constant(0)

    def decode(row, level):
        if level == 0:
            return ctx.constant(fmpq(row))
        result = zero
        for coefficient in reversed(row):
            result = result*(zbase,d,t)[level-1]+decode(coefficient,level-1)
        return result

    relations = [decode(field["polynomial"],i+1) for i,field in enumerate(home["fields"])]
    assert [r.monoms()[0] for r in relations] == [(0,0,64),(0,2,0),(2,0,0)]
    assert all(r.leading_coefficient() == 1 for r in relations)

    def reduced(value):
        for relation in reversed(relations):
            value %= relation
        return value

    def mul(a,b):
        return reduced(a*b)

    key = lambda raw: json.dumps(raw,sort_keys=True,separators=(",",":"))
    values = {key(raw): coordinates for raw,coordinates in home["values"]}
    a = decode(values[key(source["a"][1])],3)
    z = one
    for _ in range(15):
        z = mul(z,a)
    zp = [one]
    for _ in range(17):
        zp.append(mul(zp[-1],z))
    assert zp[17] == one and z != one
    c = decode(values[key(source["c"])],3)
    eigenvalue = mul(c,zp[8*group*group % 17])
    assert reduced(decode(pair["eigenvalue"],3)) == eigenvalue
    x = [decode(v,3) for v in solution["x"]]
    row = [decode(v,3) for v in pair["rho_inclusion_row"]]
    column = [decode(v,3) for v in pair["rho_projection_column"]]
    assert len(x) == len(row) == len(column) == 17
    matrix = [[mul(x[j],zp[(8+9*i*i-(i+1)*j) % 17]) for j in range(17)] for i in range(17)]
    event("original_coordinates_loaded", field_degree=256,dimension=17)

    def residuals(inclusion, projection):
        right = [sum((mul(matrix[i][j],projection[j]) for j in range(17)),zero)
                 -mul(eigenvalue,projection[i]) for i in range(17)]
        left = [sum((mul(inclusion[i],matrix[i][j]) for i in range(17)),zero)
                -mul(eigenvalue,inclusion[j]) for j in range(17)]
        pairing = sum((mul(inclusion[i],projection[i]) for i in range(17)),zero)-one
        return {"right":sum(map(bool,right)),"left":sum(map(bool,left)),"pairing":int(bool(pairing))}

    correct = residuals(row,column)
    assert not any(correct.values())
    event("exact_original_residuals", equations=35,failures=correct)
    changed = list(row)
    changed[0] += one
    wrong_coordinate = residuals(changed,column)
    assert wrong_coordinate["left"] > 0
    wrong_scale = residuals(row,[-v for v in column])
    assert wrong_scale == {"right":0,"left":0,"pairing":1}
    event("adverse_controls", wrong_coordinate=wrong_coordinate,wrong_scale=wrong_scale)
    # Additional finite-place convention checks, NOT a replacement for the
    # characteristic-zero spectral proof or the independent exact replay above.
    import diagnostic as D
    from flint import nmod_mat
    finite_checks = []
    for start in (1000000,2000000):
        p,gens,sqrt_d,z,c,dim,sn,bars,x = D.constants(home,source,solution,start)
        Z = lambda k: pow(z,k % 17,p)
        M = nmod_mat([[x[j]*Z(8+9*i*i-(i+1)*j) % p for j in range(17)] for i in range(17)],p)
        inclusion = nmod_mat(1,17,[D.evaluate(v,gens,p) for v in pair["rho_inclusion_row"]],p)
        projection = nmod_mat(17,1,[D.evaluate(v,gens,p) for v in pair["rho_projection_column"]],p)
        projector = projection*inclusion
        scalars = [int(g in pair["group_support"]) for g in range(17)]
        F = D.rho_associator(p,z,c,dim,sn,bars,sqrt_d)
        E = D.square_crossing(F,D.rho_endomorphism([c*Z(8*g*g) % p for g in range(17)],M,p))
        T = D.rho_endomorphism(scalars,projector,p)
        assert T*T == T and T*E == E*T
        for g in range(17):
            H = nmod_mat([[c*pow(sn,-1,p)*Z(8*j*j-i*(g+j)) % p
                           for j in range(17)] for i in range(17)],p)
            crossing = D.square_crossing(H,M)
            assert projector*crossing == crossing*projector
        group_entries = D.group_crossings(p,z)
        wrong = D.rho_endomorphism(scalars,projector,p,outer_copy=True)
        assert wrong*E != E*wrong
        finite_checks.append({"prime":p,"rho_test_positions":306**2+17**3,
                              "invertible_test_positions":group_entries,"wrong_copy_rejected":True})
    event("finite_original_intertwiners",checks=finite_checks)
    return {"status":"exact_binary_coordinates_match", "group_support":pair["group_support"],
            "rho_equations":35,"arithmetic":"rational multivariate polynomial remainders",
            "wrong_coordinate":wrong_coordinate,"wrong_scale":wrong_scale,
            "additional_finite_checks":finite_checks,
            "scope":"One original-field algebraic binary split under the retained spectral argument. Not orthonormal coordinates, complete central half-braiding data, F/R or a category proof."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent","solution","pair"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    signal.alarm(120)
    started = time.monotonic()
    def event(phase, **data):
        print(json.dumps({"phase":phase,"elapsed_seconds":time.monotonic()-started,**data}),flush=True)
    result = replay(args.parent,args.solution,args.pair,event)
    print("RESULT",json.dumps({**result,"elapsed_seconds":time.monotonic()-started,
                              "maxrss_platform_units":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}),flush=True)


if __name__ == "__main__":
    main()
