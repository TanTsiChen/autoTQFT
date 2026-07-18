"""Export an AnyonWiki category spec to JSON for the Julia/Oscar verifier (Phase 0 bridge).
Each F/R value is emitted either as an exact rational {"rat":[p,q]} or as an algebraic number
{"coeffs":[ascending int minpoly], "re":.., "im":..} -- Julia rebuilds it exactly via Exact.qqbar_from
(roots of the minpoly, nearest the numeric value). Recognition/minpoly stays in Python (untrusted
propose); the exact verify happens in Julia."""
import json, os, glob, sys, sympy
import db_anyonwiki as AW, db_numeric_categories as DNC, verify_fusion_category as FC
X = sympy.Symbol('X')

def val_to_json(vstr):
    v = sympy.sympify(FC._val(vstr))
    if v.is_rational:
        r = sympy.Rational(v); return {"rat": [int(r.p), int(r.q)]}
    mp = sympy.Poly(sympy.minimal_polynomial(v, X), X)
    coeffs = [int(c) for c in reversed(mp.all_coeffs())]      # ascending
    z = complex(sympy.N(v, 40))
    return {"coeffs": coeffs, "re": z.real, "im": z.imag}

def export(ring_id, out):
    root = AW.corpus_dir(); ncdir = os.path.join(root,'data','NumericCategories',ring_id)
    cdir = sorted(glob.glob(os.path.join(ncdir,'cat_*')))[0]
    spec,_ = DNC.parse_category(ncdir, cdir)
    N = [[d['a'],d['b'],d['c'],int(d['n'])] for d in spec['fusion_coefficients']]
    F = {k: val_to_json(v) for k,v in spec['f_symbols'].items()}
    o = {"ring":ring_id,"labels":spec['basis_labels'],"unit":spec['unit_label'],"N":N,"F":F}
    json.dump(o, open(out,'w'))
    nalg = sum(1 for x in F.values() if 'coeffs' in x)
    print("exported %s -> %s | %d F-symbols (%d algebraic)" % (ring_id, out, len(F), nalg))

if __name__ == "__main__":
    export(sys.argv[1], sys.argv[2])
