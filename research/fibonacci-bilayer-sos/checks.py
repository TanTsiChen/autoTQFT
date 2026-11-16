"""Independent small operators, group characters, integer residuals and adverse controls."""
from fractions import Fraction as F
from itertools import product
import unittest
import numpy as np
from scipy.linalg import eigvalsh
from bilayer import ROOT, cluster, matrix, physical, site
from gram import characters, approx, load_kernel, verify_factor, propose_factor
from fourier import validate_transfer

KERNEL=None

def orthogonal_operators(d):
    j=(d-1)/2
    plus=np.diag(np.sqrt([(b+1)*(d-1-b) for b in range(d-1)]),1)
    return [(plus+plus.T)/2,(plus-plus.T)/(2j),np.diag([j-b for b in range(d)])]

def dense(dims,terms):
    n=int(np.prod(dims))
    result=np.zeros((n,n),complex)
    axes=[orthogonal_operators(d) for d in dims]
    for k,c in terms.items():
        if len(k)==2:
            pieces=[((i,i),1) for i in range(3)]
        else:
            pieces=[((0,1,2),1),((1,2,0),1),((2,0,1),1),
                    ((0,2,1),-1),((2,1,0),-1),((1,0,2),-1)]
        for indices,sign in pieces:
            factors=[np.eye(d) for d in dims]
            for pos,op in zip(k,indices):
                factors[pos]=axes[pos][op]
            q=np.array([[1.]])
            for term in factors:
                q=np.kron(q,term)
            result+=float(c)*sign*q
    return result

class BoundTests(unittest.TestCase):
    def test_local_cartesian_and_scalar_action(self):
        import json
        data=json.loads((ROOT/'input/model.json').read_bytes())
        for layer,d in enumerate((4,2)):
            local=data['local_spaces']['h'+str(layer)]['operators']
            expr=local['o0']['matrix']
            def val(c):
                if isinstance(c,int): return c
                return np.sqrt(c['sqrt']) if 'sqrt' in c else float(F(*c['rational']))
            plus=np.array([[val(x) for x in row] for row in expr])
            axes=orthogonal_operators(d)
            np.testing.assert_allclose(plus,axes[0]+1j*axes[1],atol=1e-15)
            np.testing.assert_array_equal([[val(x) for x in row] for row in local['o4']['matrix']],axes[2])
            self.assertEqual(local['o1']['expression'],{'adjoint':{'operator':'o0'}})
            sx=local['o2']['expression']['sum']
            sy=local['o3']['expression']['sum']
            self.assertEqual([v['scale'][0] for v in sx],[{'rational':[1,2]}]*2)
            self.assertEqual([v['scale'][0] for v in sy],
                             [{'complex':[0,{'rational':[z,2]}]} for z in (-1,1)])
            for terms in (sx,sy):
                self.assertEqual([v['scale'][1] for v in terms],[{'operator':'o0'},{'operator':'o1'}])
        for dims in ((4,2,4),(2,2,2),(4,4,4),(4,2)):
            terms={(0,1):F(3,7)}
            if len(dims)==3:
                terms[(0,1,2)]=F(-2,9);terms[(1,2)]=F(1,3)
            cart=dense(dims,terms)
            for m2 in range(-sum(x-1 for x in dims),sum(x-1 for x in dims)+1,2):
                a=matrix(dims,terms,m2)
                np.testing.assert_allclose(a.numeric().toarray(),cart[np.ix_(a.states,a.states)],atol=1e-14)

    def test_wrapped_hamiltonian(self):
        from collections import Counter
        ref=Counter()
        def accumulate(k,v):
            sign=1
            if len(k)==3:
                sign=(-1)**sum(k[i]>k[j] for i in range(3) for j in range(i+1,3))
            ref[tuple(sorted(k))]+=v*sign
        for x,y in product(range(3),repeat=2):
            for l in (0,1):
                a,b,c,d=[site(x+i,y+j,l) for i,j in ((0,0),(1,0),(1,1),(0,1))]
                for bond in ((a,b),(a,d)):
                    accumulate(bond,F(1))
                if l==0:
                    for bond in ((a,c),(b,d)):
                        accumulate(bond,F(1,2))
                for tri in ((a,c,b),(a,d,c),(a,d,b),(b,d,c)):
                    accumulate(tri,F(1) if l else F(3,20))
            sq=[(x+i,y+j) for i,j in ((0,0),(1,0),(1,1),(0,1))]
            for a,b in product(sq,repeat=2):
                accumulate((site(*a,0),site(*b,1)),F(1,16))
        self.assertEqual(dict(ref),physical())
        validate_transfer()

    def test_character_spectrum(self):
        h={k:v for k,v in physical().items() if all(i%2 for i in k)}
        dims,t,_=cluster(range(1,18,2),h,False)
        a=matrix(dims,t)
        levels=[]
        for k,parts,den,w in characters(a):
            block=approx(parts).toarray()/den/np.sqrt(w[:,None]*w[None,:])
            levels.extend(eigvalsh(block))
        np.testing.assert_allclose(sorted(levels),eigvalsh(a.numeric().toarray()),atol=1e-12)

    def test_rectangular_operator_and_transfer(self):
        from collections import Counter
        from bilayer import periodic_terms, scalar
        from rectangular_tori import instance, layer_split
        for lx in (3,4):
            def spin(x,y,l):
                return 2*(x%lx+lx*(y%4))+l
            h=Counter()
            def add(s,v):
                key,sign=scalar(s)
                h[key]+=v*sign
            for x,y in product(range(lx),range(4)):
                corners=[(x+dx,y+dy) for dx,dy in ((0,0),(1,0),(1,1),(0,1))]
                for l in (0,1):
                    a,b,c,d=[spin(i,j,l) for i,j in corners]
                    for pair in ((a,b),(a,d)):
                        add(pair,F(1))
                    if l==0:
                        add((a,c),F(1,2)); add((b,d),F(1,2))
                    for triple in ((a,c,b),(a,d,c),(a,d,b),(b,d,c)):
                        add(triple,F(1) if l else F(3,20))
                for p,q in product(corners,repeat=2):
                    add((spin(*p,0),spin(*q,1)),F(1,16))
            self.assertEqual(h,periodic_terms(instance(lx)))
            c=np.array([[float(h[tuple(sorted((2*i,2*j+1)))]) for j in range(4*lx)]
                        for i in range(4*lx)])
            factors=[np.cos(np.pi*k/lx)**2*np.cos(np.pi*t/4)**2
                     for k,t in product(range(lx),range(4))]
            np.testing.assert_allclose(eigvalsh(c),sorted(factors),atol=1e-14)
            self.assertEqual(np.linalg.matrix_rank(c),9)
            layer_split(lx,F(33,1024))

    def test_rectangular_momentum_spectrum_and_trials(self):
        from rectangular_tori import (component,dimensions,layer_split,momentum_blocks,
                                      product_trial,rayleigh)
        bare,corrected,_,_=layer_split(3,F(33,1024))
        act,group=component(3,'B',corrected[1])
        levels=[]
        for _,parts,den,w in momentum_blocks(act,*group):
            levels.extend(eigvalsh(approx(parts).toarray()/den/np.sqrt(w[:,None]*w[None,:])))
        np.testing.assert_allclose(sorted(levels),eigvalsh(act.numeric().toarray()),atol=1e-12)
        for tag,local,_ in product_trial(3,bare):
            if tag=='A4':
                q=np.random.default_rng(23).integers(-30,30,(len(local.norm),2),dtype=np.int32)
                v=(q[:,0]+1j*q[:,1])*np.sqrt(local.norm)
                self.assertAlmostEqual(float(rayleigh(local,q)),float((v.conj() @ (local.numeric() @ v)).real/(v.conj() @ v).real))
        self.assertEqual(dimensions(3,3)['bilayer']['largest_momentum'],1596620)
        self.assertEqual(dimensions(3,4)['layer_A']['largest_total_spin_momentum'],21554)

    def test_three_row_strip_spectrum(self):
        from rectangular_tori import layer_split,lower_supports,momentum_blocks,restrict,remap
        from collections import Counter
        bare,terms,_,_=layer_split(3,F(3,176),'3x3')
        supports=lower_supports(3,'3x3')
        self.assertEqual((len(supports),len(supports[0])),(4,9))
        # Check the same three-period orbit map on the small spin-1/2 strip.
        local=restrict(bare[1],supports[0])
        small=matrix((2,)*9,local)
        maps=[[3*(j//3)+(j%3+t)%3 for j in range(9)] for t in range(3)]
        levels=[]
        for _,parts,den,w in momentum_blocks(small,3,1,maps):
            levels.extend(eigvalsh(approx(parts).toarray()/den/np.sqrt(w[:,None]*w[None,:])))
        np.testing.assert_allclose(sorted(levels),eigvalsh(small.numeric().toarray()),atol=1e-12)
        # A chirality always occupies one square and appears in two of the four patches.
        triples=Counter()
        for support in supports:
            triples.update(remap({k:c for k,c in terms[0].items() if len(k)==3},support))
        self.assertEqual(triples,{k:c for k,c in bare[0].items() if len(k)==3})

    def test_rotated_strip_coefficients(self):
        from collections import Counter
        from bilayer import clean,moved
        from rotated import split
        w=[F(v,10000) for v in (560,470,373,2512,1975,215,100,350)]
        components,offset=split(w)
        self.assertEqual(offset,0)
        supports=[list(range(0,18,2)),list(range(1,18,2)),
                  sorted(site(x,y,l) for x,y,l in product(range(3),range(2),range(2)))]
        total=Counter()
        for index,((dims,terms,n),supp) in enumerate(zip(components,supports)):
            actual={tuple(supp[j] for j in k):v for k,v in terms.items()}
            if index<2:
                total.update(actual)
            else:
                for t in product(range(3),repeat=2):
                    for r in range(4):
                        total.update({k:v/4 for k,v in moved(actual,t,r).items()})
        self.assertEqual(clean(total),physical())

    def test_row_multiplier_and_full_shared_row(self):
        from collections import Counter
        from bilayer import clean, moved
        from overlap import row_chiralities, shape
        from rotated import split
        from row_check import exact_row_match
        g=[F(j,37) for j in range(1,9)]
        self.assertEqual(len(row_chiralities()),8)
        old=split(g)[0][2][1]
        new=shape(g+[F(j,83) for j in range(1,9)])[0][2][1]
        diff=Counter(new)
        diff.subtract(old)
        accumulated=Counter()
        for shift in product(range(3),repeat=2):
            accumulated.update(moved(clean(diff),shift))
        self.assertEqual(clean(accumulated),{})
        act=matrix((2,)*6,{})
        coord=np.zeros((len(act.states),2),dtype=np.int32)
        coord[np.searchsorted(act.states,7),0]=3
        coord[np.searchsorted(act.states,14),1]=2
        self.assertGreater(exact_row_match(act,coord,2,raw_pair=True),0)
        for twist in range(3):
            self.assertEqual(exact_row_match(act,coord,2,twist),0)

    def test_row_ceiling_orientation_and_integer_capacity(self):
        from bilayer import moved
        from rotated import split
        from overlap import shape
        # A half-turn about the strip midpoint preserves its support and all
        # eight affine directions. Parallel-strip witnesses can be averaged
        # over that identification without changing any of their energies.
        for i in range(9):
            params=[F(int(i==j+1)) for j in range(8)]
            local=split(params)[0][2][1]
            self.assertEqual(moved(local,(0,1),2),local)
        # Upper-bound every exact numerator accumulated into a character entry
        # and each product-basis action term for the retained lower problem.
        weights=[F(x,10**6) for x in (57449,51118,35871,304319,169486,23524,99817,35934,
                                         1299,-3309,-757,2518,-318,158,-4373,-5608)]
        for (dims,terms,_),order in zip(shape(weights)[0],(9,9,3)):
            act=matrix(dims,terms)
            entry=max((int(np.max(np.abs(m.data))) for m in (act.kr,act.ki) if m.nnz),default=0)
            self.assertLess(2*order**2*int(max(act.norm))*entry,2**63)

    def test_four_row_strip_normalisation(self):
        from overlap_ceiling import four_row_B_operators
        from ceiling import rq
        from rotated import split
        # Independent expectation: reduce a normalized twelve-spin wavefunction
        # on each of the twelve placements and apply the six-spin Hamiltonian.
        cover=four_row_B_operators()
        act=cover[5][0]
        rng=np.random.default_rng(37)
        c=rng.integers(-8,9,(len(act.states),2),dtype=np.int32)
        v=np.zeros(4096,complex)
        v[act.states]=c[:,0]+1j*c[:,1]
        v/=np.linalg.norm(v)
        g=[F(int(j==4)) for j in range(8)]
        strip=split(g)[0][2][1]
        local={tuple(i//2 for i in k):val for k,val in strip.items() if all(i%2 for i in k)}
        h=dense((2,)*6,local)
        val=0.
        for y,x in product(range(4),range(3)):
            keep=[3*((y+dy)%4)+(x+dx)%3 for dy,dx in product(range(2),range(3))]
            other=[j for j in range(12) if j not in keep]
            psi=v.reshape((2,)*12).transpose(keep+other).reshape(64,-1)
            val+=np.vdot(psi,h @ psi).real*3/4
        self.assertAlmostEqual(float(rq(act,c)),val,places=12)

    def test_complete_layer_and_row_marginal_maps(self):
        from layer_constraints import reduce_density,marginal_differences
        # Three periodic rungs of two qubits, two-rung strip for this map test.
        # Translation-averaging a complex coherent parent enforces all equalities.
        rng=np.random.default_rng(144)
        phi=rng.normal(size=64)+1j*rng.normal(size=64)
        v=phi.reshape(4,4,4)
        parent=sum(np.outer(u,u.conj()) for u in (v.ravel(),v.transpose(1,2,0).ravel(),
                                                  v.transpose(2,0,1).ravel()))/(3*np.vdot(phi,phi))
        dims=(2,)*6
        a=reduce_density(parent,dims,[0,2,4]);b=reduce_density(parent,dims,[1,3,5])
        t=reduce_density(parent,dims,[0,1,2,3])
        gaps=marginal_differences(a,b,t,(2,2),[0,1],1)
        for r in gaps: np.testing.assert_allclose(r,0,atol=2e-16)
        # The altered coherence keeps the diagonal occupations unchanged.
        changed=a.copy()
        changed[0,4]+=0.01j;changed[4,0]-=0.01j
        self.assertGreater(np.max(np.abs(marginal_differences(changed,b,t,(2,2),[0,1],1)[1])),.009)
        with self.assertRaises(ValueError): reduce_density(t,dims[:4],[1,1])

    def test_pair_products_and_layer_transfer(self):
        from collections import Counter
        from bilayer import clean,moved
        from layer_marginal import shape,move_pairs
        from overlap import shape as row_shape
        for dims in ((2,)*4,(4,2,4,2)):
            terms={(0,2,1,3):F(2,9),(0,1):F(-1,7),(0,1,2):F(1,3)}
            ha=dense(dims,{(0,2):F(1)});hb=dense(dims,{(1,3):F(1)})
            exact=dense(dims,{k:v for k,v in terms.items() if len(k)<4})+2/9*(ha @ hb)
            for t in range(-sum(d-1 for d in dims),sum(d-1 for d in dims)+1,2):
                act=matrix(dims,terms,t)
                np.testing.assert_allclose(act.numeric().toarray(),exact[np.ix_(act.states,act.states)],atol=1e-14)
        params=[F(j,237) for j in range(38)];old=row_shape(params[:16])[0];new=shape(params)[0]
        total=Counter()
        for l in (0,1,2):
            diff=Counter(new[l][1]);diff.subtract(old[l][1])
            if l<2:
                total.update({tuple(2*i+l for i in k):v for k,v in diff.items()})
            else:
                for x,y,r in product(range(3),range(3),range(4)):
                    total.update({k:c/4 for k,c in moved({k:v for k,v in diff.items() if len(k)<4},(x,y),r).items()})
                    for k,c in diff.items():
                        if len(k)==4:total[move_pairs(k,(x,y),r)]+=c/4
        self.assertEqual(clean(total),{})
        self.assertEqual(shape(params[:32]),shape(params[:32]+[F(0)]*6))

    def test_parent_gaussian_integer_contractions(self):
        from layer_trial import exact_pair_matrix,expectation
        rng=np.random.default_rng(182)
        q=rng.integers(-5,6,(3,2,2),dtype=np.int32)
        p=rng.integers(-5,6,(3,4,2),dtype=np.int32)
        metric=np.array([2,5,9],dtype=np.int64)
        v=q[:,:,0]+1j*q[:,:,1];w=p[:,:,0]+1j*p[:,:,1]
        gr,gi=exact_pair_matrix(q,p,metric)
        np.testing.assert_array_equal(gr.astype(float)+1j*gi.astype(float),v.conj().T @ (metric[:,None]*w))
        x=1j*np.array([[0,1],[-1,0]])+np.diag([1,3])
        y=1j*np.array([[0,3,0],[-3,0,1],[0,-1,0]])+np.diag([2,4,-1])
        c=np.array([[1+1j,2-1j,1],[3,-1j,-2]])
        integer=lambda s:(s.real.astype(int).astype(object),s.imag.astype(int).astype(object))
        want=np.vdot(c.ravel(),np.kron(x,y) @ c.ravel()).real
        self.assertEqual(expectation(integer(x),integer(y),integer(c)),int(want))

    def test_full_row_layer_correction_and_positive_lift(self):
        from layer_constraints import reduce_density
        rng=np.random.default_rng(120956)
        # Two rungs, with one spin of each species in a row.
        P=[np.diag([1.,0.]),np.diag([0.,1.])];I=np.eye(2)/2;irow=np.eye(4)/4
        def lift(A,B,indices):
            a=np.kron(A,B).reshape((2,)*8)
            order=np.argsort(indices).tolist()
            return a.transpose(order+[4+j for j in order]).reshape(16,16)
        def species(A,B):return lift(A,B,[0,2,1,3])
        def one(op,k):return np.kron(np.eye(2**k),np.kron(op,np.eye(2**(3-k))))
        v=rng.normal(size=(16,3))+1j*rng.normal(size=(16,3));w=rng.normal(size=(16,3))+1j*rng.normal(size=(16,3))
        Z=w @ v.conj().T+v @ w.conj().T
        def trace(op,keep):return reduce_density(op,(2,)*4,keep)
        A=trace(Z,[0,2]);B=trace(Z,[1,3]);z=np.trace(Z)
        C=species(A,irow)+species(irow,B)-z*np.eye(16)/16
        D=trace(Z-C,[0,1])-trace(Z-C,[2,3])
        J=(np.kron(D,irow)-np.kron(irow,D))/2
        N=sum((-1)**(i+j)*np.kron(np.kron(P[i],I),np.kron(I,P[j]))/4 for i,j in product(range(2),repeat=2))
        S=orthogonal_operators(2)
        def dot(i,j):return sum(one(t,i) @ one(t,j) for t in S)
        a=dot(0,1)+dot(2,3)-2*dot(0,3)
        h=2*dot(0,1)+2*dot(2,3)+dot(0,3)+dot(2,1)
        self.assertAlmostEqual(np.trace(h @ (C+J)).real,0,places=10)
        self.assertAlmostEqual(np.trace(a @ (C+J)).real,0,places=10)
        Q=C+J+N*np.trace(a @ Z)/np.trace(a @ N);K=Z-Q
        for ix in ([0,2],[1,3]):np.testing.assert_allclose(trace(K,ix),0,atol=5e-13)
        np.testing.assert_allclose(trace(K,[0,1]),trace(K,[2,3]),atol=5e-13)
        self.assertLess(abs(np.trace(a @ K)),5e-13)
        u,U=np.linalg.eigh(Q);absQ=(U*abs(u)) @ U.conj().T;t=.03
        T=v @ v.conj().T+t*t*(w @ w.conj().T)-t*K+t*absQ
        self.assertGreater(np.linalg.eigvalsh(T)[0],-1e-10)
        common=trace(Z,[0,1])-trace(Z,[2,3])
        self.assertLessEqual(np.linalg.norm(D,'fro'),np.linalg.norm(common,'fro')+1e-12)

    def test_integer_cross_products_and_directed_roots(self):
        from tangent_certificate import integer_product,root_up
        rng=np.random.default_rng(120955)
        for shape,scale in [((7,13),28),((5,117),2**24),((2,130),2**27)]:
            q=rng.integers(-scale,scale,shape);p=rng.integers(-scale,scale,shape)
            expected=q.astype(object) @ p.astype(object).T
            np.testing.assert_array_equal(integer_product(q,p).astype(object),expected)
        for f in (F(0),F(121,4),F(10,17),F(1,2**111),F(65384671,3421213)):
            u=root_up(f,54);self.assertGreaterEqual(u*u,f)
            if u:self.assertLess((u-F(1,2**54))**2,f)

    def test_unrestricted_multiplier_maps_and_spin_twirl(self):
        from matrix_dual import Support,spin_twirl
        dims=(2,)*4;act=matrix(dims,{})
        rng=np.random.default_rng(61825)
        ids=[2,0];reg=Support(dims,ids,act.states)
        u=rng.normal(size=len(act.states))+1j*rng.normal(size=len(act.states))
        blocks=reg.rho(u)
        M=[rng.normal(size=z.shape)+1j*rng.normal(size=z.shape) for z in blocks]
        M=[(v+v.conj().T)/2 for v in M];assembled=np.zeros((4,4),complex)
        for m,i in zip(M,reg.groups):assembled[np.ix_(i,i)]=m
        y=np.zeros_like(u);reg.apply(M,u,y,1.)
        exp=np.zeros(16,complex);exp[act.states]=u
        p=exp.reshape(dims).transpose(2,0,1,3).reshape(4,4)
        truth=(assembled @ p).reshape(dims).transpose(1,2,0,3).ravel()
        np.testing.assert_allclose(y,truth[act.states],atol=2e-13)
        self.assertAlmostEqual(np.vdot(u,y).real,sum(np.trace(a @ b).real for a,b in zip(M,blocks)),places=12)
        tw=spin_twirl(M,reg);commuting=np.zeros((4,4),complex)
        for m,i in zip(tw,reg.groups):commuting[np.ix_(i,i)]=m
        for spin in orthogonal_operators(2):
            total=np.kron(spin,np.eye(2))+np.kron(np.eye(2),spin)
            np.testing.assert_allclose(total @ commuting,commuting @ total,atol=1e-12)
        np.testing.assert_allclose(np.trace(assembled),np.trace(commuting),atol=1e-12)

    def test_positive_shorting_and_inertia(self):
        from scipy.linalg import solve
        rng=np.random.default_rng(88123)
        n,r=21,6
        Z=rng.standard_normal((n,n))+1j*rng.standard_normal((n,n))
        D=Z @ Z.conj().T/n
        e=np.r_[np.linspace(-3,-.5,r),np.linspace(.25,8,n-r)]
        T=D[:r,:r];B=D[:,:r]
        short=B @ solve(T,B.conj().T,assume_a='pos')
        self.assertGreater(np.linalg.eigvalsh(D-short).min(),-1e-12)
        Q=B[r:]/np.sqrt(e[r:,None])
        reduced=np.diag(e[:r])+T @ solve(T+Q.conj().T @ Q,T,assume_a='pos')
        full=np.linalg.eigvalsh(np.diag(e)+D)
        lower=np.linalg.eigvalsh(np.diag(e)+short)
        self.assertEqual(np.sum(lower<0),np.sum(np.linalg.eigvalsh(reduced)<0))
        self.assertLessEqual(np.sum(full<0),np.sum(lower<0))

    def test_physical_padding_bound_and_spectral_residual_limbs(self):
        from spectral_residual import metric_norm_squared
        rng=np.random.default_rng(442)
        q=rng.integers(-(1<<41),1<<41,(285,2),dtype=np.int64)
        q[:5,0]=[-1,-(1<<18),0,1,1<<40]
        metric=rng.choice([1,3,9,27],len(q))
        exact=sum(int(d)*(int(a)**2+int(b)**2) for d,(a,b) in zip(metric,q))
        self.assertEqual(metric_norm_squared(metric,q),exact)
        from tangent_certificate import root_up
        v=np.array([F(9,10),F(9,100),F(1,100)],dtype=object)
        eig=[F(-3),F(-2),F(1)]
        e=sum(p*l for p,l in zip(v,eig));var=sum(p*(l-e)**2 for p,l in zip(v,eig))
        beta=eig[1]
        self.assertLessEqual(e-var/(beta-e),eig[0])
        self.assertGreaterEqual(root_up(var)**2,var)

    def test_polar_frame_and_schur_replay_bounds(self):
        from validate_operations import small_norms,schur_error
        rng=np.random.default_rng(8200);k=9;n=23
        Q,_=np.linalg.qr(rng.standard_normal((k,k))+1j*rng.standard_normal((k,k)))
        H=Q @ np.diag(np.linspace(.6,2.3,k)) @ Q.conj().T
        R=(rng.standard_normal((n,k))+1j*rng.standard_normal((n,k)))/9
        G=R.conj().T @ R;E=np.linspace(-2,1,k)
        eigs,err=small_norms(H)
        self.assertLessEqual(max(abs(eigs-np.linspace(.6,2.3,k))),err)
        M=dict(H=H,G=G,E=E,cut=1.,source_hermiticity_error=0.,weighted_frob2=np.linalg.norm(R)**2,gram_error=1e-12)
        e,delta,details=schur_error(M,1e-9,2e-8,0.)
        val=np.linalg.eigvalsh(np.diag(E)+H @ np.linalg.solve(H+G,H))
        self.assertLess(max(abs(np.array(e)-val[:4])),delta)
        self.assertGreater(details['compression_positive_floor'],.59)
        broken=dict(M);broken['H']=-H
        with self.assertRaisesRegex(ValueError,'certified positive'):
            schur_error(broken,1e-9,2e-8,0.)

    def test_exact_translation_spin_transfer(self):
        from layer_product import momentum_frames
        from scipy.sparse import diags
        from fourier_band import Band
        from index_coercivity import transfer,sub
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as temp:
            b=Band(1,Path(temp))
            states,f=b.coords(1)
            digits=np.array(np.unravel_index(states,(2,)*9)).T
            # The orbital phases in a matrix element of S_j^z determine
            # the entire bilayer exchange from the spin at the origin.
            c=np.zeros((9,9))
            for sites,u in physical().items():
                if len(sites)==2 and sites[0]%2!=sites[1]%2:
                    i,j=sorted(sites,key=lambda s:s%2);c[i//2,j//2]=float(u)
            k,l,p,h=1,4,4,1
            A=[(f[p].conj().T @ diags(.5-digits[:,i]) @ f[k]).toarray() for i in range(9)]
            B=[(f[h].conj().T @ diags(.5-digits[:,i]) @ f[l]).toarray() for i in range(9)]
            exact=sum(c[i,j]*np.kron(A[i],B[j]) for i,j in product(range(9),repeat=2))
            np.testing.assert_allclose(exact,9*transfer(sub(p,k))*np.kron(A[0],B[0]),atol=2e-14)

    def test_exact_kernel(self):
        rng=np.random.default_rng(912)
        for n,scale in ((3,1<<10),(15,1<<16),(30,1<<21),(2,1<<30)):
            r=np.tril(rng.integers(-scale,scale,(n,n))).astype(object)
            i=np.tril(rng.integers(-scale,scale,(n,n))).astype(object)
            if n==2: r[0,0]=1<<30
            target=np.stack((r @ r.T+i @ i.T,i @ r.T-r @ i.T),axis=2).astype(np.int64)
            factor=np.stack((r,i),axis=2).astype(np.int64)
            target[0,0,0]+=9;target[1,0,1]-=14;target[0,1,1]+=14
            self.assertEqual(KERNEL(n,target.ctypes.data,factor.ctypes.data),23)
        factor[0,0,0]=1<<46
        self.assertLess(KERNEL(n,target.ctypes.data,factor.ctypes.data),0)

    def test_dual_slope_cancellation(self):
        from ceiling import combine
        rows=[[F(4),F(-2),F(-1)],[F(8),F(2),F(0)],[F(6),F(0),F(1)]]
        w,u=combine(rows)
        self.assertEqual(w,[F(1,3)]*3)
        self.assertEqual(u,F(6))
        with self.assertRaises(ValueError):
            combine([[F(4),F(1),F(1)],[F(8),F(2),F(0)],[F(6),F(0),F(2)]])
        with self.assertRaises(ValueError):
            combine([rows[0]]*3)

    def test_rational_lower_bound_and_adverse_witness(self):
        from scipy.sparse import csr_matrix
        a=csr_matrix([[1,0],[0,3]],dtype=np.int64)
        i=csr_matrix((2,2),dtype=np.int64)
        parts=(a,None,i,None);w=np.ones(2,dtype=np.int64)
        shift=F(3,4);packed=propose_factor(parts,1,w,shift)
        verified,_=verify_factor(parts,1,w,shift,27,KERNEL,packed)
        self.assertLessEqual(verified,1)
        self.assertGreater(verified,F(7,10))
        with self.assertRaises(ValueError):
            verify_factor(parts,1,w,shift,27,KERNEL,packed[1:])
        packed[0,0]=0
        with self.assertRaisesRegex(ValueError,'residual exceeds checked range'):
            verify_factor(parts,1,w,F(2),27,KERNEL,packed)

    def test_complete_layer_orbit_grams(self):
        from full_layer_trial import orbit,integer_action,bare_layers
        from rectangular_tori import component,momentum_blocks
        terms=bare_layers()[1]
        b=orbit(2);act,group=component(3,'B',terms)
        for tag,parts,den,w in momentum_blocks(act,*group):
            other,den2,w2=integer_action(2,terms,b,tuple(map(int,tag)))
            self.assertEqual(den,den2)
            np.testing.assert_array_equal(w,w2)
            for p,q in zip(parts,other):
                self.assertEqual((p-q).nnz,0)

    def test_commutator_rotations_and_wide_integer_product(self):
        from full_layer_trial import integer_matvec
        from scipy.sparse import csr_matrix
        for key in ((0,1),(0,1,2)):
            dims=(2,)*len(key)
            h=dense(dims,{key:F(1)})
            delta=[.1,-.8,.4][:len(key)]
            actual=np.zeros_like(h)
            for axis in orthogonal_operators(2):
                o=np.zeros_like(h)
                for a,v in enumerate(delta):
                    block=np.ones((1,1))
                    for j in range(len(key)):
                        block=np.kron(block,axis if a==j else np.eye(2))
                    o+=v*block
                actual+=o @ h @ o-(o @ o @ h+h @ o @ o)/2
            c=sum((a-b)**2 for j,a in enumerate(delta) for b in delta[j+1:])
            np.testing.assert_allclose(actual,-c*(1 if len(key)==2 else .5)*h,atol=1e-14)
        a=np.array([[1<<41,30],[30,-(1<<40)]],np.int64)
        b=np.array([[0,1<<32],[-(1<<32),0]],np.int64)
        ket=np.array([[2**28,-2**29],[-2**28+4,2**27]],np.int32)
        re,im=integer_matvec((csr_matrix(a),csr_matrix(b)),ket)
        x,y=ket[:,0].astype(object),ket[:,1].astype(object)
        np.testing.assert_array_equal(re,a.astype(object) @ x-b.astype(object) @ y)
        np.testing.assert_array_equal(im,a.astype(object) @ y+b.astype(object) @ x)

    def test_cyclic_four_strip_overlap_orientation(self):
        from four_row_bound import grams
        rng=np.random.default_rng(970)
        m=1
        row=np.arange(64)
        twice=9-2*sum((row//4**j)%4 for j in range(3))
        rr=np.array(np.meshgrid(row,row,row,indexing='ij')).reshape(3,-1)
        codes=np.flatnonzero(twice[rr].sum(axis=0)==m)
        short=rng.normal(size=len(codes))+1j*rng.normal(size=len(codes))
        short/=np.linalg.norm(short)
        col=(0,0,-2.,m,codes,short,0.)
        one,two,entries,_,_=grams([col],True)
        a=entries[0][3][2];b=entries[0][3][5]
        v=np.zeros(64**3,complex);v[codes]=short;v=v.reshape(64,64,64)
        direct1=sum(v[b,i,j].conjugate()*v[i,j,a] for i,j in product(row,repeat=2))
        direct2=sum(v[i,b,j].conjugate()*v[j,a,i] for i,j in product(row,repeat=2))
        self.assertAlmostEqual(one[2,5],direct1)
        self.assertAlmostEqual(two[2,5],direct2)
        np.testing.assert_allclose(two,two.conj().T,atol=1e-14)

    def test_diagonal_plaquette_pair_square(self):
        from plaquette_pair import dimension_pairs,geometry,local_action
        from functools import reduce
        self.assertEqual(set(dimension_pairs()),set(product((2,4,6,8,10),(2,4))))
        self.assertEqual(geometry(),6)
        alpha=F(3,176);d=(4,2,2,2,2,2)
        a,c=local_action((2,2),(2,2),alpha)
        indices=a.states
        whole=np.zeros((len(indices),len(indices)),complex)
        for left,right in ((2,3),(4,5)):
            for axis in range(3):
                spins=[]
                for j,dd in enumerate(d):
                    ops=[np.eye(f) for f in d]
                    ops[j]=orthogonal_operators(dd)[axis]
                    spins.append(reduce(np.kron,ops))
                x=(spins[0]+spins[left])*float(alpha)**.5+(spins[1]+spins[right])/(32*float(alpha)**.5)
                whole+=x[indices] @ x[:,indices]
        np.testing.assert_allclose(whole,a.numeric().toarray()+float(c)*np.eye(len(indices)),atol=2e-14)

    def test_cubic_interlayer_spin_tensor(self):
        from itertools import permutations
        from functools import reduce
        x=orthogonal_operators(2);eye=np.eye(2)
        spins=[[reduce(np.kron,[x[t] if i==j else eye for j in range(3)]) for t in range(3)] for i in range(3)]
        chir=dense((2,)*3,{(0,1,2):F(1)})
        r=(np.eye(8)+.35*chir)/8
        def tr(A): return np.trace(r @ A)
        c=np.array([[.25,.125,.0625],[.0625,.25,.125],[.125,.0625,.25]])
        v=sum(c[i,j]*np.kron(spins[i][t],spins[j][t]) for i,j,t in product(range(3),repeat=3))
        tensor=np.zeros((3,3,3),complex)
        for i,j,k in product(range(3),repeat=3):
            tensor[i,j,k]=sum(((-1)**sum(t[a]>t[b] for a in range(3) for b in range(a+1,3)))*
                              tr(spins[i][t[0]] @ spins[j][t[1]] @ spins[k][t[2]]) for t in permutations(range(3)))
        for i,j in product(range(3),repeat=2):
            pair=sum(tr(spins[i][t] @ spins[j][t]) for t in range(3))
            self.assertAlmostEqual(tensor[i,i,j],1j*pair)
            self.assertAlmostEqual(tensor[i,j,i],1j*pair if i==j else -1j*pair)
        conv=tensor
        for _ in range(3):conv=np.tensordot(c,conv,axes=(1,0)).transpose(1,2,0)
        self.assertAlmostEqual((tensor*conv).sum()/6,np.trace(np.kron(r,r) @ v @ v @ v))

    def test_both_character_strip_overlap(self):
        from character_deficit import overlap,row_modes
        from four_row_bound import grams
        rng=np.random.default_rng(824)
        rows=np.arange(64);rw=9-2*sum(rows//4**h%4 for h in range(3))
        q=np.arange(64**3); digits=np.array(np.unravel_index(q,(64,64,64)))
        states=q[rw[digits].sum(axis=0)==1]
        cols=[]
        for j,k in enumerate((0,2)):
            v=rng.normal(size=len(states))+1j*rng.normal(size=len(states))
            cols.append((k,j,-2.,1,states,v/np.linalg.norm(v),0.))
        a,b,ent,off,_=grams(cols,True)
        for kx in range(3):
            w,o,p,_=overlap(cols,kx,-1.,0.)
            from scipy.linalg import block_diag
            u=block_diag(*(row_modes(-1,(kx-e[0])%3)[e[3]] for e in ent))
            np.testing.assert_allclose(o,(u.conj().T @ a @ u)*w[0],atol=2e-14)
            np.testing.assert_allclose(p,(u.conj().T @ b @ u)*w[0],atol=2e-14)

    def test_coupled_spin_frame_and_schur(self):
        from character_deficit import row_modes
        from spin_deficit import coupled_frame
        from sector_schur import matrix_schur
        cols=[(0,0,-1.,m,None,None,0.) for m in (-1,1)]
        entries=[((0,0,m),-1.,row_modes(-m,0),0.) for m in (-1,1)]
        off=np.cumsum([0]+[r[2].shape[1] for r in entries])
        fr,er=coupled_frame(entries,off,cols)
        sizes={}
        for j in range(1,10,2):
            mult=row_modes(j,0).shape[1]-row_modes(j+2,0).shape[1]
            for t in ((j-1)//2,(j+1)//2):sizes[t]=sizes.get(t,0)+mult
        self.assertEqual({s:u.shape[1] for s,u in fr.items()},{s:m for s,m in sizes.items() if m})
        self.assertLess(er,1e-5)
        rng=np.random.default_rng(665)
        q=rng.normal(size=(8,5))+1j*rng.normal(size=(8,5));q/=6
        kk=q @ q.conj().T
        from scipy.linalg import block_diag
        a=np.diag([-3.,-2.6,-2.4]);b=np.diag([-1.5,-1.,0.,1.,1.3])
        h=block_diag(a,b)+kk;z=-2.2;w=kk[:3,3:] @ kk[3:,:3]
        lower=matrix_schur(z,0.,a,kk[:3,:3],w,0.,-1.5-z)
        comp=h[:3,:3]-z*np.eye(3)-h[:3,3:] @ np.linalg.solve(h[3:,3:]-z*np.eye(5),h[3:,:3])
        self.assertLessEqual(lower,min(np.linalg.eigvalsh(comp)))

    def test_complementary_inverse_residual(self):
        import scalar_krylov
        from scipy.sparse import csr_matrix
        rng=np.random.default_rng(492)
        diag=np.linspace(-2.,4.,32);ham=csr_matrix(np.diag(diag))
        x=np.eye(32,dtype=complex)[:,:2]
        dx=rng.normal(size=(32,2))+1j*rng.normal(size=(32,2))
        trial=scalar_krylov.prepare(ham,x,dx,1e-12,degree=3)
        z=-2.8
        exact=dx[2:].conj().T @ (dx[2:]/(diag[2:,None]-z))
        upper=scalar_krylov.upper(z,0.,diag[2],trial)
        self.assertGreaterEqual(np.min(np.linalg.eigvalsh(upper-exact)),-1e-11)
        self.assertLess(np.linalg.norm(upper-exact),np.linalg.norm(exact))

    def test_transfer_trial_has_independent_momenta(self):
        from fourier_trial import directions
        from whole_layer_upper import transfer
        ms=np.array(directions(),float);physical=np.array(transfer(),float)
        for i,op in enumerate(ms):
            np.testing.assert_allclose(op @ op,op,atol=1e-14)
            for other in ms[:i]:np.testing.assert_allclose(op @ other,0,atol=1e-14)
        exact=np.ones((12,12))/12+ms[0]/4+ms[1]/2+ms[2]/8
        np.testing.assert_allclose(exact,physical,atol=1e-15)

    def test_bra_ket_resolvent_blocks(self):
        from scipy.linalg import block_diag
        rng=np.random.default_rng(127)
        h=rng.normal(size=(8,8))+1j*rng.normal(size=(8,8));h=h.conj().T @ h
        a=rng.normal(size=(8,2))+1j*rng.normal(size=(8,2))
        b=rng.normal(size=(4,3))+1j*rng.normal(size=(4,3))
        energies=np.arange(1.,5.)
        lhs=sum(np.kron(a.conj().T @ np.linalg.solve(h+eb*np.eye(8),a),np.outer(row.conj(),row))
                for eb,row in zip(energies,b))
        trans=np.vstack([np.kron(a,row[None,:]) for row in b])
        direct=trans.conj().T @ np.linalg.solve(block_diag(*(h+eb*np.eye(8) for eb in energies)),trans)
        np.testing.assert_allclose(lhs,direct,atol=1e-12)

if __name__=='__main__':
    import sys
    KERNEL=load_kernel(sys.argv.pop(1))
    unittest.main()
