"""Reproducible cyclic near-group experiments, Izumi arXiv:1512.04288.

Arrays b[g,r,s,t,u] are exactly b^{r,s}_{t,u}(g) in (p1)--(p10).
Linear equations are imposed by real nullspaces, orbit by orbit.  The search
then uses analytic-Jacobian Levenberg--Marquardt on (p4),(p5); every (p10)
entry is evaluated independently on each best candidate, not optimized.
No failed local minimization is a nonexistence certificate.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import time
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np
from scipy import linalg, sparse
from scipy.optimize import least_squares


@dataclass(frozen=True)
class Branch:
    n: int
    charges: tuple[int, ...]
    roots: tuple[int, ...]
    pairing: tuple[int, ...]
    signs: tuple[int, ...]
    epsilon: int = 1
    bicharacter: int = 1
    refinement: int = 0
    dimension_sign: int = 1  # -1 is used only by the restricted spherical search.

    @property
    def k(self):
        return len(self.charges)

    @property
    def d(self):
        m = self.n * self.k
        if self.dimension_sign == -1:
            return -2*self.n/(m+math.sqrt(m*m+4*self.n))
        return (m + math.sqrt(m*m + 4*self.n))/2

    def phases(self):
        n = self.n
        g = np.arange(n)
        beta = np.exp(2j*np.pi*self.bicharacter*np.outer(g, g)/n)
        if n % 2:
            a = np.exp(-2j*np.pi*(self.bicharacter*pow(2, -1, n) % n)*g*g/n) if n > 1 else np.ones(1, complex)
        else:
            a = np.exp(-1j*np.pi*self.bicharacter*g*g/n + 1j*np.pi*self.refinement*g)
        chi = np.exp(2j*np.pi*np.outer(g, self.charges)/n)
        gauss = (a[:, None]*chi).sum(axis=0)/np.sqrt(n)
        c = np.exp(-1j*np.angle(gauss)/3 + 2j*np.pi*np.asarray(self.roots)/3)
        assert np.max(np.abs(abs(gauss)-1)) < 1e-10
        assert np.max(abs(c[np.asarray(self.pairing)]-c)) < 1e-10
        return beta, a, chi, c

    def label(self):
        label=f"n{self.n}_k{self.k}_b{self.bicharacter}_a{self.refinement}_e{self.epsilon}_q{''.join(map(str,self.charges))}_c{''.join(map(str,self.roots))}"
        return label+('_dneg' if self.dimension_sign==-1 else '')


def trivial_branch(n, k, root=0, bicharacter=1, refinement=0):
    return Branch(n, (0,)*k, (root,)*k, tuple(range(k)), (1,)*k,
                  bicharacter=bicharacter, refinement=refinement)


def branches(n, k, bicharacter=1, refinement=0, epsilon=1):
    """All unordered sums of the covariant irreducibles in Izumi Lemma clacov.

    Contains duplicate equivalence classes under group automorphisms and changes
    of quadratic refinement; it does not omit the quaternionic (epsilon=-1) case.
    """
    blocks = []
    for q in range(n):
        if q > (-q) % n:
            continue
        for c in range(3):
            if q == (-q) % n and epsilon == 1:
                blocks.append(((q,), (c,)))
            else:
                blocks.append(((q, (-q) % n), (c, c)))

    def rec(start, chosen, size):
        if size == k:
            qs, cs, bars, signs = [], [], [], []
            for q, c in chosen:
                offset = len(qs)
                qs.extend(q)
                cs.extend(c)
                if len(q) == 1:
                    bars.append(offset)
                    signs.append(1)
                else:
                    bars.extend((offset+1, offset))
                    signs.extend((1, epsilon))
            yield Branch(n, tuple(qs), tuple(cs), tuple(bars), tuple(signs),
                         epsilon, bicharacter, refinement)
        for j in range(start, len(blocks)):
            block = blocks[j]
            if size+len(block[0]) <= k:
                yield from rec(j, chosen+[block], size+len(block[0]))
    yield from rec(0, [], 0)


def homogeneous_basis(br):
    """Sparse basis satisfying precisely (p1),(p6)--(p9), over R."""
    n, k = br.n, br.k
    beta, a, chi, c = br.phases()
    bar, eps = br.pairing, br.signs
    unseen = set(itertools.product(range(k), repeat=4))
    rows, cols, vals, colstart = [], [], [], 0
    cache = {}
    while unseen:
        seed = min(unseen)
        orbit, queue = {seed}, [seed]
        while queue:
            r, s, t, u = queue.pop()
            for v in ((s, bar[t], bar[r], u), (t, bar[s], r, bar[u]),
                      (bar[r], u, bar[t], s), (bar[t], bar[u], bar[r], bar[s])):
                if v not in orbit:
                    orbit.add(v)
                    queue.append(v)
        unseen.difference_update(orbit)
        orbit = sorted(orbit)
        ids = {t: i for i, t in enumerate(orbit)}
        size = len(orbit)*n
        normal, anti = [], []
        def eq(terms, conjugate=()):
            row, rowc = np.zeros(size, complex), np.zeros(size, complex)
            for g, t, coef in terms:
                row[g*len(orbit)+ids[t]] += coef
            for g, t, coef in conjugate:
                rowc[g*len(orbit)+ids[t]] += coef
            normal.append(row)
            anti.append(rowc)
        for tup in orbit:
            r, s, t, u = tup
            for g in range(n):
                eq([(h, tup, beta[g,h]/np.sqrt(n)) for h in range(n)] +
                   [(g, (s,bar[t],bar[r],u), -br.epsilon*eps[r]*eps[t]*c[u]*a[g]*chi[g,u])])
                if (br.charges[r]+br.charges[s]-br.charges[t]-br.charges[u]) % n:
                    eq([(g,tup,1)])
                eq([((-g)%n, (t,bar[s],r,bar[u]), -eps[s]*eps[u]*a[g]*chi[g,u])], [(g,tup,1)])
                eq([((-g)%n, (bar[r],u,bar[t],s), -eps[t]*eps[r]*c[r]*c[t].conjugate()*a[g]*chi[g,r])], [(g,tup,1)])
                eq([(g,tup,1), (g,(bar[t],bar[u],bar[r],bar[s]),
                    -eps[r]*eps[s]*eps[t]*eps[u]*c[t]*c[r].conjugate()*(chi[g,r]*chi[g,s]).conjugate())])
        M, C = np.array(normal), np.array(anti)
        mat = np.block([[(M+C).real, -(M-C).imag], [(M+C).imag, (M-C).real]])
        # Many orbits have the identical phase pattern.  A rounded key only
        # reuses a nullspace; the global equations are checked independently.
        key = (mat.shape, np.round(mat, 11).tobytes())
        if key not in cache:
            Z = linalg.null_space(mat, rcond=1e-10)
            cache[key] = Z[:size]+1j*Z[size:]
        Z = cache[key]
        if not Z.shape[1]:
            continue
        assert np.max(abs(M @ Z+C @ Z.conj())) < 2e-9
        for g in range(n):
            for j, tup in enumerate(orbit):
                ix = np.ravel_multi_index((g,)+tup, (n,k,k,k,k))
                for zcol in range(Z.shape[1]):
                    val = Z[g*len(orbit)+j,zcol]
                    if abs(val) > 1e-13:
                        rows.append(ix); cols.append(colstart+zcol); vals.append(val)
        colstart += Z.shape[1]
    return sparse.csr_matrix((vals, (rows, cols)), shape=(n*k**4, colstart))


def affine_basis(br, sparse_basis=False):
    """Add (p2),(p3). Return b0,Z and the trace inconsistency if any."""
    n, k = br.n, br.k
    H = homogeneous_basis(br)
    trace_rows, rhs = [], []
    for s, u in itertools.product(range(k), repeat=2):
        indices = [np.ravel_multi_index((0,r,s,r,u), (n,k,k,k,k)) for r in range(k)]
        trace_rows.append(np.asarray(H[indices].sum(axis=0)).ravel())
        rhs.append(-float(s == u)/br.d)
    for r, t in itertools.product(range(k), repeat=2):
        indices = [np.ravel_multi_index((0,r,s,t,s), (n,k,k,k,k)) for s in range(k)]
        trace_rows.append(np.asarray(H[indices].sum(axis=0)).ravel())
        rhs.append(-float(r == t)/br.d)
    trace = np.asarray(trace_rows)
    A = np.concatenate((trace.real, trace.imag), axis=0)
    y = np.concatenate((rhs, np.zeros(len(rhs))))
    x0 = linalg.lstsq(A, y, cond=1e-10)[0]
    err = float(np.max(abs(A @ x0-y)))
    Z = linalg.null_space(A, rcond=1e-10)
    if sparse_basis:
        return np.asarray(H @ x0).reshape(n,k,k,k,k),(H,Z),err,H.shape[1]
    return (np.asarray(H @ x0).reshape(n,k,k,k,k),
            np.asarray(H @ Z).reshape(n,k,k,k,k,-1), err, H.shape[1])


def linear_residuals(br, b):
    n, k = br.n, br.k
    beta, a, chi, c = br.phases()
    eps, bar = np.array(br.signs), np.array(br.pairing)
    out = {p: np.zeros_like(b) for p in ('p1','p6','p7','p8','p9')}
    ft = np.einsum('gh,hrstu->grstu', beta/np.sqrt(n), b)
    for r,s,t,u in itertools.product(range(k), repeat=4):
        tup = (slice(None),r,s,t,u)
        out['p1'][tup] = ft[tup] - br.epsilon*eps[r]*eps[t]*c[u]*a*chi[:,u]*b[:,s,bar[t],bar[r],u]
        if (br.charges[r]+br.charges[s]-br.charges[t]-br.charges[u]) % n:
            out['p6'][tup] = b[tup]
        rev = (-np.arange(n)) % n
        out['p7'][tup] = b[tup].conj()-eps[s]*eps[u]*a*chi[:,u]*b[rev,t,bar[s],r,bar[u]]
        out['p8'][tup] = b[tup].conj()-eps[t]*eps[r]*c[r]*c[t].conj()*a*chi[:,r]*b[rev,bar[r],u,bar[t],s]
        out['p9'][tup] = b[tup]-eps[r]*eps[s]*eps[t]*eps[u]*c[t]*c[r].conj()*(chi[:,r]*chi[:,s]).conj()*b[:,bar[t],bar[u],bar[r],bar[s]]
    out['p2'] = np.einsum('rsru->su', b[0])+np.eye(k)/br.d
    out['p3'] = np.einsum('rsts->rt', b[0])+np.eye(k)/br.d
    return out


def gram_residuals(br, b):
    n, k = br.n, br.k
    B = b.transpose(0,1,3,2,4).reshape(n,k*k,k*k)
    delta = np.eye(k).ravel()
    target = np.broadcast_to(np.eye(k*k)/n, (n,k*k,k*k)).copy()
    target[0] -= np.outer(delta, delta)/br.d
    return {'p4': B.conj().transpose(0,2,1) @ B-target,
            'p5': B @ B.conj().transpose(0,2,1)-target}


def cubic_block(br, b, h, ell):
    """All k^6 entries of (p10) for a fixed h,ell; order r,u,v,w,p,x."""
    n, k = br.n, br.k
    beta, a, chi, c = br.phases()
    bar, eps = np.array(br.pairing), np.array(br.signs)
    g = np.arange(n)
    shifted = b[(g+h)%n][:,bar,:,:,:][:,:,:,bar,:]
    lhs = np.einsum('gvwqs,gruts,gpxqt,t->ruvwpx', b.conj(), shifted,
                    b[(g+ell)%n], eps*c.conj(), optimize=True)
    lhs *= (c*eps)[:,None,None,None,None,None]
    bh = b[h][:,bar,:,:][:,:,:,bar]  # x,w,y,u
    rhs = np.einsum('pyvr,xwyu->ruvwpx', b[ell], bh, optimize=True)
    factor = (chi[h,:,None]*chi[h,None,:].conj())[:, :, None, None, None, None]
    rhs *= factor*beta[h,ell].conjugate()*eps[None,:,None,None,None,None]*eps[None,None,None,:,None,None]
    correction = np.zeros((k,)*6, complex)
    for r,v,p in itertools.product(range(k), repeat=3):
        correction[r,r,v,bar[v],p,bar[p]] = c[r]*eps[bar[p]]*eps[v]/(br.d*np.sqrt(n))
    return lhs-rhs+correction


def cubic_residuals(br, b):
    return np.asarray([cubic_block(br,b,h,l) for h in range(br.n) for l in range(br.n)])


def stats(arr):
    return {'max_abs': float(np.max(abs(arr), initial=0)),
            'l2': float(linalg.norm(np.asarray(arr).ravel())),
            'rms': float(np.sqrt(np.mean(abs(arr)**2))) if np.size(arr) else 0.0}


def report(br, b, cubic=True):
    result = {key: stats(value) for key,value in
              {**linear_residuals(br,b), **gram_residuals(br,b)}.items()}
    if cubic:
        maxval = total = 0.0
        count = 0
        for h,l in itertools.product(range(br.n), repeat=2):
            r = cubic_block(br,b,h,l)
            maxval = max(maxval, np.max(abs(r)))
            total += float(np.vdot(r,r).real)
            count += r.size
        result['p10'] = {'max_abs': float(maxval), 'l2': math.sqrt(total), 'rms': math.sqrt(total/count)}
    return result


class GramProblem:
    def __init__(self, br, b0, Z, packed=True):
        self.br, self.b0, self.Z = br, b0, Z
        self.packed=packed
        n, k = br.n, br.k
        self.B0 = b0.transpose(0,1,3,2,4).reshape(n,k*k,k*k)
        self.D = Z.transpose(5,0,1,3,2,4).reshape(Z.shape[-1],n,k*k,k*k)
        delta = np.eye(k).ravel()
        self.target = np.broadcast_to(np.eye(k*k)/n,(n,k*k,k*k)).copy()
        self.target[0] -= np.outer(delta,delta)/br.d
        charges = (np.array(br.charges)[:,None]-np.array(br.charges)[None,:]).ravel()%n
        self.ii,self.jj = np.where(np.triu(charges[:,None] == charges[None,:]))
        # p2,p3 imply B delta = B* delta = -delta/d at g=0. Thus
        # ||p4||_F = ||p5||_F even away from a solution. Hermitian packing
        # below preserves the ORIGINAL combined p4,p5 Frobenius norm.
        self.weights = np.where(self.ii == self.jj,np.sqrt(2),2.0)

    def b(self,x):
        return self.b0 + self.Z @ x

    def fun(self,x):
        B = self.B0+np.einsum('p,pnij->nij',x,self.D)
        if self.packed:
            r = ((B.conj().transpose(0,2,1) @ B-self.target)[:,self.ii,self.jj]*self.weights).ravel()
        else:
            r = np.concatenate(((B.conj().transpose(0,2,1) @ B-self.target).ravel(),
                                (B @ B.conj().transpose(0,2,1)-self.target).ravel()))
        return np.concatenate((r.real,r.imag))

    def jac(self,x):
        B = self.B0+np.einsum('p,pnij->nij',x,self.D)
        BH = B.conj().transpose(0,2,1)
        DH = self.D.conj().transpose(0,1,3,2)
        j4 = DH @ B+BH @ self.D
        if self.packed:
            J = (j4[:,:,self.ii,self.jj]*self.weights).reshape(len(x),-1).T
        else:
            j5=self.D @ BH+B @ DH
            J=np.concatenate((j4.reshape(len(x),-1),j5.reshape(len(x),-1)),axis=1).T
        return np.concatenate((J.real,J.imag),axis=0)


def run_branch(br, starts=8, seed=0, max_nfev=200, outdir=Path('results'), cubic=True, packed=True):
    if br.dimension_sign != 1:
        raise ValueError('C* search requires positive dimension; use the spherical experiment for the negative root.')
    begin = time.monotonic()
    b0,Z,err,homdim = affine_basis(br)
    row = {'branch': asdict(br), 'label': br.label(), 'trace_error': err,
           'homogeneous_real_dim': homdim, 'affine_real_dim': Z.shape[-1], 'starts': [],
           'residual_packing':'hermitian_p4_equivalent_norm' if packed else 'redundant_p4_p5'}
    if err > 1e-9:
        row.update(status='linear_inconsistent',seconds=time.monotonic()-begin)
        return row
    problem = GramProblem(br,b0,Z,packed)
    rng = np.random.default_rng(seed)
    best = None
    for start in range(starts):
        x = rng.normal(size=Z.shape[-1])
        # Each branch has total squared norm k^2-k/d if (p4) holds.
        target = max(br.k**2-br.k/br.d-linalg.norm(b0.ravel())**2,0)
        if len(x):
            x *= math.sqrt(target)/(linalg.norm(x) or 1)
            sol = least_squares(problem.fun,x,jac=problem.jac,method='lm',
                                max_nfev=max_nfev,ftol=1e-11,xtol=1e-11,gtol=1e-11)
            x, nfev, optimality, status = sol.x, sol.nfev, sol.optimality, int(sol.status)
        else:
            nfev, optimality, status = 0,0.0,0
        residual = problem.fun(x)
        norm = linalg.norm(residual)
        row['starts'].append({'seed':seed,'start':start,'gram_l2':float(norm),
                              'gram_max':float(np.max(abs(residual))),
                              'nfev':nfev,'optimality':float(optimality),'status':status})
        if best is None or norm < best[0]:
            best = (norm,x.copy())
    b = problem.b(best[1])
    row['best'] = report(br,b,cubic=cubic)
    row['status'] = 'numerical_solution' if max(v['max_abs'] for v in row['best'].values()) < 1e-8 and cubic else 'no_solution_found'
    row['seconds'] = time.monotonic()-begin
    outdir.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(outdir/(br.label()+'.npz'),b=b,x=best[1],branch=json.dumps(asdict(br)))
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--n',type=int,required=True)
    p.add_argument('--k',type=int,required=True)
    p.add_argument('--root',type=int,default=0)
    p.add_argument('--beta',type=int,default=1)
    p.add_argument('--refinement',type=int,default=0)
    p.add_argument('--starts',type=int,default=8)
    p.add_argument('--max-nfev',type=int,default=200)
    p.add_argument('--seed',type=int,default=151204288)
    p.add_argument('--all-branches',action='store_true')
    p.add_argument('--epsilon',type=int,default=1)
    p.add_argument('--no-cubic',action='store_true')
    p.add_argument('--redundant',action='store_true',help='Replay the initial redundant p4,p5 residual packing.')
    p.add_argument('--out',type=Path,default=Path('results'))
    args = p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    bs = branches(args.n,args.k,args.beta,args.refinement,args.epsilon) if args.all_branches else [trivial_branch(args.n,args.k,args.root,args.beta,args.refinement)]
    path = args.out/f'search_n{args.n}_k{args.k}_b{args.beta}_a{args.refinement}_e{args.epsilon}_root{args.root}_all{int(args.all_branches)}.jsonl'
    with path.open('w') as f:
        for j,br in enumerate(bs):
            r = run_branch(br,args.starts,args.seed+j,args.max_nfev,args.out,not args.no_cubic,not args.redundant)
            f.write(json.dumps(r)+'\n'); f.flush()
            print(json.dumps({k:r[k] for k in ('label','status','affine_real_dim','seconds')} |
                             {'gram_l2': min((x['gram_l2'] for x in r['starts']), default=None),
                              'p10_max':r.get('best',{}).get('p10',{}).get('max_abs')}),flush=True)


if __name__ == '__main__':
    main()
