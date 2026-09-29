import sys, io, contextlib
import blocks2, factor
from deep import deep_test


def main(nm, pref, max_structs=200):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        structs = factor.run(nm, pref, max_structs=max_structs)
    out = f.getvalue()
    print('\n'.join(l for l in out.splitlines() if not l.startswith('   block n=') and not l.startswith('    structure')))
    if not structs:
        print('  no structures (or H singular)')
        return
    st = blocks2.analyse.last
    S, dimb = st['S'], st['dimb']
    known = [float((dimb(s)[0] + dimb(s)[1]) / 2) for s in S]
    allbad = []
    for s in structs:
        comps = [float((c[1] + c[2]) / 2) for c in s]
        alld = known + comps
        n_inv = sum(1 for d in alld if abs(d - 1) < 1e-9)
        bads = []
        for i, dY in enumerate(alld):
            if dY > 3:
                bad = deep_test(dY, alld[:i] + alld[i + 1:], n_inv)
                if bad:
                    bads.append((round(dY, 5), bad[:3]))
        print(f"  structure rank={len(alld)} D~{sum(d*d for d in alld):.6f} n_inv={n_inv} comps={[round(c,4) for c in comps]} "
              f"-> {'NOT excluded ' + str(bads) if bads else 'all Y excluded'}")
        allbad += bads
    print('  RESULT:', 'certified (no violating subcategory in any consistent structure)' if not allbad else 'OPEN')


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        nm, pref = arg.split(':', 1)
        main(nm, pref)
