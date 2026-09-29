"""W-test: rule out a violating fusion subcategory whose maximum sits at N_YY^Y = m (Y self-dual).

In a violating subcategory S with max M=m>=3 at Y (fact (2)), <Y> violates too, and
  slack(<Y>) > E_Y + 2 - m,  E_Y = sum_{Z in <Y>, Z != Y} (d_Z^2 - 1).
Write Y (x) Y = sum_{g in G_Y} g + m Y + sum_{Z noninvertible, Z != Y} N^Z Z, G_Y = invertibles fixing Y.
  W := d_Y^2 - |G_Y| - m d_Y = sum N^Z d_Z,  N^Z <= m,  d_Z >= sqrt2 so d_Z^2-1 >= d_Z/sqrt2.
  => E_Y >= W/(sqrt2 m).  Violation needs E_Y < m-2, hence  W < sqrt2 m (m-2).
Certified (no violation at Y with multiplicity m) if  d_Y^2 - m d_Y - g_max >= sqrt2 m (m-2)
(or if d_Y <= m, impossible since d_Y > m).  Exact decision: compare using rational bounds and
sqrt2 < 99/70 (so sqrt2 m(m-2) < (99/70) m (m-2)).
"""
import os, pickle
from fractions import Fraction as Fr
from post_camod import dimbounds_for
from objtest import atom_dim_bounds

HERE = os.path.dirname(os.path.abspath(__file__))
SQ2_HI = Fr(99, 70)


def certify_Y(dlo, dhi, m_range, g_max):
    """d_Y in [dlo,dhi]; return list of m for which violation is NOT excluded."""
    bad = []
    for m in m_range:
        if dhi <= m:
            continue  # d_Y > m impossible
        # f(d) = d^2 - m d - g_max increasing for d >= m/2; minimize at d = max(dlo, m)
        d0 = max(dlo, Fr(m))
        W_lo = d0 * d0 - m * d0 - g_max
        # W>0 forces a noninvertible Z (d_Z>=sqrt2, d_Z^2-1>=1) in Y(x)Y, so E_Y >= max(1, W/(sqrt2 m))
        if W_lo > 0 and (1 >= m - 2 or W_lo >= SQ2_HI * m * (m - 2)):
            continue
        bad.append(m)
    return bad


def main():
    for fn in sorted(os.listdir(os.path.join(HERE, 'ca_out'))):
        L = pickle.load(open(os.path.join(HERE, 'ca_out', fn), 'rb'))
        if not L or all(r['resolved'] for r in L):
            continue
        rec = pickle.load(open(os.path.join(HERE, 'qg_out', fn), 'rb'))
        db = dimbounds_for(rec)
        for res in L:
            if res['resolved']:
                continue
            T = res['T']
            k = T.shape[0]
            nS = res['n_simple']
            dims = atom_dim_bounds(res, rec, db)
            norms = [1] * nS + res['block_norms']
            blockn = [1] * nS + res['blockn']
            inv_known = [s for s in range(nS) if dims[s][1] < Fr(3, 2)]
            # blocks that may contain invertible components: need d_block >= 1
            for Y in range(k):
                if T[Y][Y][0] == 0:
                    continue  # no component of Y is self-dual... (Y (x) Y contains 1 iff some component self-dual)
                if Y < nS:
                    if [j for j in range(k) if T[Y][j][0] > 0] != [Y]:
                        continue
                    mr = [int(T[Y][Y][Y])] if T[Y][Y][Y] >= 3 else []
                    dlo, dhi = dims[Y]
                else:
                    n = norms[Y]
                    if blockn[Y] > 1:
                        mub = int(T[Y][Y][Y]) // blockn[Y]
                        dlo, dhi = dims[Y][0] / blockn[Y], dims[Y][1] / blockn[Y]
                    else:
                        mub = int(T[Y][Y][Y])
                        dlo, dhi = Fr(1), dims[Y][1]
                    mr = list(range(3, mub + 1))
                if not mr:
                    continue
                g_max = sum(1 for s in inv_known if T[Y][Y][s] > 0)
                for B in range(nS, k):
                    if T[Y][Y][B] > 0:
                        if blockn[B] > 1:
                            # H-orbit block: every component has dim d_B/n exactly; invertible iff that is 1
                            if dims[B][0] / blockn[B] < Fr(3, 2):
                                g_max += min(norms[B], int(T[Y][Y][B]))
                        else:
                            g_max += min(norms[B], int(T[Y][Y][B]))
                bad = certify_Y(dlo, dhi, mr, g_max)
                tag = 'known' if Y < nS else f'block(norm={norms[Y]},sym={blockn[Y]})'
                if bad:
                    print(f"NOT-EXCLUDED {fn[:-4]} {res['algebra'][:44]} {tag} atom={Y} d in[{float(dlo):.4f},{float(dhi):.4f}] m={bad} g_max={g_max}")
                else:
                    print(f"excluded     {fn[:-4]} {res['algebra'][:44]} {tag} atom={Y} m in {mr[0]}..{mr[-1]}")


if __name__ == '__main__':
    main()
