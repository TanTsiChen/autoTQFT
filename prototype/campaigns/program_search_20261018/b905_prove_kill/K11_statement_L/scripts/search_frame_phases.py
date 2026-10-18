"""Exhaust normalized root phases on the eight residual BW neighbour images.

This includes arbitrary original toral phases. A torus conjugation makes the
phases on every root signs, even if -1 is absent from the image. Squares on
the Construction-A glue give binary equations. The rank of the resulting
mixed-anomaly functionals bounds every possible toral kernel.
"""
from pathlib import Path
import hashlib
import json
import sys
import sympy as sp
from lattice_exact import (binary_basis,binary_kernel,binary_span,bits,bw32_basis,
                           integral,mask,matrix_json,solve_binary)

ROOT = Path(__file__).resolve().parents[1]


def rank_until(vectors, target):
    piv = {}
    for x in vectors:
        while x:
            p = x.bit_length()-1
            if p not in piv:
                piv[p] = x
                break
            x ^= piv[p]
        if len(piv)>=target:
            return len(piv)
    return len(piv)


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    data = json.loads((ROOT/"results/expanded_search.json").read_text())
    records = []
    allword = (1<<32)-1
    for index in data["neighbours_not_excluded"]:
        d = data["neighbour_records"][index]
        assert d["seed"] == "BW32"
        G,T = sp.Matrix(d["gram"]),sp.Matrix(d["basis"])
        U = 4*(bw32_basis()*T).inv()
        assert integral(U) and U.T*G*U == 2*sp.eye(32)
        Ui = U.inv()
        assert integral(2*Ui)
        C = binary_basis(mask(2*Ui[:,j]) for j in range(32))
        assert len(C)==16 and all(w.bit_count()%4==0 for w in binary_span(C))
        assert all((x&y).bit_count()%2==0 for x in C for y in C)
        assert len(binary_basis([allword,*C])) == 16
        words = []
        for Srows in d["generators"]:
            D = Ui*sp.Matrix(Srows)*U
            assert D == sp.diag(*D.diagonal()) and all(x in [-1,1] for x in D.diagonal())
            words.append(sum(int(D[j,j]==-1)<<j for j in range(32)))
        b = len(words)
        assert len(binary_basis(words)) == b
        roots_mod2 = binary_basis(mask(U[:,j]) for j in range(32))
        assert len(roots_mod2)==16
        assert len(binary_basis(list(roots_mod2)+d["fixed_basis"])) == d["fixed_dimension"]
        equations = []
        for i,w in enumerate(words):
            equations.extend((((p&~w)&allword)<<(32*i),(p&w).bit_count()%2) for p in C)
            for j,v in enumerate(words[:i]):
                equations.extend((((p&v)<<(32*i))^((p&w)<<(32*j)),0) for p in C)
        theta = next((i for i,w in enumerate(words) if w==allword),None)
        gauges = []
        for j in range(32):
            chosen = theta if theta is not None else next((i for i,w in enumerate(words) if w>>j&1),None)
            if chosen is not None:
                equations.append((1<<(32*chosen+j),0))
                gauges.append([j,chosen])
        particular = solve_binary(equations,32*b)
        null = binary_kernel([row for row,_ in equations],32*b)
        assert len(null)==b
        target = b-1
        count = 0
        digest = hashlib.sha256()
        for v in binary_span(null):
            assignment = particular^v
            a = [assignment>>(32*i)&allword for i in range(b)]
            def z_generators():
                yield allword
                for w,x in zip(words,a):
                    yield (allword^w)&(allword^x)
                for i in range(b):
                    for j in range(i):
                        yield (words[i]&a[j])^(words[j]&a[i])
            rank = rank_until(z_generators(),target)
            assert rank>=target, (index,assignment,rank,"unexcluded root-phase map")
            digest.update(assignment.to_bytes(4*b,'little'))
            count += 1
        upper = b+d["fixed_dimension"]-target
        assert upper<=20
        rec = {"neighbour_record":index,"image_rank":b,"fixed_dimension":d["fixed_dimension"],
            "root_basis":matrix_json(U),"glue_code_basis":list(C),"image_sign_words":words,
            "root_phase_variables":32*b,"root_phase_equations":[[r,s] for r,s in equations],
            "phase_gauges":gauges,"particular_solution":particular,"homogeneous_basis":null,
            "phase_affine_dimension":len(null),"phase_maps_exhausted":count,
            "certified_minimum_Z_rank":target,"upper_anomaly_free_rank":upper,
            "phase_enumeration_sha256":digest.hexdigest()}
        records.append(rec)
        print("neighbour",index,"b",b,"root phases",count,"rank(Z) >=",target,
              "r <=",upper,flush=True)
    assert len(records)==8
    result = {"python":sys.executable,"status":"all residual images excluded for rank >=21",
        "scope":"all normalized root-phase maps for eight specified images on one A1^32 neighbour; arbitrary original phase denominators allowed",
        "images":len(records),"phase_maps_exhausted":sum(x["phase_maps_exhausted"] for x in records),
        "maximum_upper_rank":max(x["upper_anomaly_free_rank"] for x in records),
        "records":records,"not_excluded":0}
    (ROOT/"results/frame_phase_search.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="records"},indent=2),flush=True)


if __name__ == "__main__":
    main()
