"""Native MPS cross-cut S and physical-action compositions against independent columns.

Expected models/rays and numerical comparison thresholds belong to these
developer controls, not the numerical research instruction or production tools.
"""

import itertools
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy import linalg

from autotqft.numerical import mps, mps_mes, modular
from autotqft.numerical.basis import ProductBasis
from autotqft.numerical.states_test import basis_for, native, dicke
from autotqft.numerical.mps_mes_test import charged, amplitudes, NO_DISCARD


def explicit_permutation(column, basis, order):
    """Independent product-coordinate enumeration, including occupied inversions."""
    dims = tuple(basis.dimensions[i] for i in order)
    result = np.zeros_like(column)
    for row, digits in enumerate(itertools.product(*(range(d) for d in basis.dimensions))):
        odd = [i for i, digit in enumerate(digits) if basis.parities[i][digit] == -1]
        positions = [order.index(i) for i in odd]
        sign = (-1)**sum(a > b for j, a in enumerate(positions) for b in positions[j+1:])
        destination = np.ravel_multi_index(tuple(digits[i] for i in order), dims)
        result[destination] = sign*column[row]
    return result


def align(frame, basis, target, **kwargs):
    order = [basis.factors.index(f) for f in target.factors]
    results = [mps.reorder(s, basis, order, **kwargs) for s in frame]
    if any(b != target for _, b, _ in results):
        raise ValueError('Incompatible local bases.')
    return [s for s, _, _ in results]


class NativeRearrangement(unittest.TestCase):
    def test_general_orders_against_independent_graded_coordinates(self):
        rng = np.random.default_rng(62)
        for dimensions, parities in [([2]*5, [(1,1)]*5),
                ([2]*5, [(1,-1)]*5), ([2,3,4,2], [(1,-1),(1,1,1),(1,-1,-1,1),(1,1)])]:
            basis = basis_for(dimensions, parities)
            for complex_values in (False, True):
                column = rng.normal(size=basis.dimension)
                if complex_values:
                    column = column+1j*rng.normal(size=basis.dimension)
                column /= np.linalg.norm(column)
                state = native(column, basis); state.norm = 1.7
                column = amplitudes(state)
                original_sites = list(state.sites)
                for _ in range(4):
                    order = rng.permutation(len(dimensions)).tolist()
                    with self.subTest(dimensions=dimensions, complex=complex_values, order=order):
                        events = []
                        moved, new_basis, record = mps.reorder(state, basis, order,
                            trunc_params=NO_DISCARD, observer=events.append)
                        np.testing.assert_allclose(amplitudes(moved), explicit_permutation(column, basis, order),
                                                   atol=8e-14, rtol=0)
                        self.assertEqual(moved.sites, [original_sites[i] for i in order])
                        self.assertEqual(new_basis.factors, tuple(basis.factors[i] for i in order))
                        progress = [e for e in events if e['phase'] == 'mps_reorder_progress']
                        self.assertEqual(len(progress), record['adjacent_swaps'])
                        self.assertEqual(events[-1]['completed'], events[0]['total'])
                        self.assertNotIn('bond', record)
                        restored = align([moved], new_basis, basis, trunc_params=NO_DISCARD)[0]
                        np.testing.assert_allclose(amplitudes(restored), column, atol=1e-13, rtol=0)
                np.testing.assert_array_equal(amplitudes(state), column)
                self.assertEqual(state.sites, original_sites)

    def test_matches_native_permutation_rank_convention(self):
        rng = np.random.default_rng(54)
        basis = basis_for([2]*6, [(1,-1)]*6)
        v = np.zeros(64, np.complex128)
        support = [i for i in range(64) if i.bit_count() == 3]
        v[support] = rng.normal(size=len(support))+1j*rng.normal(size=len(support))
        v /= np.linalg.norm(v)
        source = charged(v[:,None], 6)[0]
        order = [2,5,1,4,0,3]
        moved, _, _ = mps.reorder(source, basis, order, trunc_params=NO_DISCARD)
        standard = source.copy()
        # Installed TeNPy permute_sites sorts destination ranks, i.e. the
        # inverse of this tool's explicit output-position-to-input-site list.
        standard.permute_sites(np.argsort(order), trunc_par=NO_DISCARD)
        np.testing.assert_allclose(amplitudes(moved), amplitudes(standard), atol=3e-14, rtol=0)
        np.testing.assert_array_equal(source.get_total_charge(only_physical_legs=True),
                                      moved.get_total_charge(only_physical_legs=True))

    def test_reordered_state_retains_native_operators_and_loads_independently(self):
        source = dicke(8, 3)
        basis = basis_for([2]*8, [(1,-1)]*8)
        moved, ordered, _ = mps.reorder(source, basis, [3,1,6,0,7,2,5,4], trunc_params=NO_DISCARD)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'state.h5'
            mps.save(path, moved, ordered)
            loaded, stored_basis = mps.load(path)
            self.assertEqual(stored_basis, ordered)
            for a, b in zip(moved.sites, loaded.sites):
                self.assertEqual(a.opnames, b.opnames)
            restored = align([loaded], ordered, basis, trunc_params=NO_DISCARD)[0]
            self.assertAlmostEqual(abs(source.overlap(restored)), 1., places=13)

    def test_invalid_order_fails_before_copy_or_swap(self):
        from tenpy.networks.mps import MPS
        basis = basis_for([2]*3)
        v = np.zeros(8); v[0] = 1.
        state = native(v, basis)
        with patch.object(MPS, 'swap_sites', side_effect=AssertionError('must not swap')):
            for order in ([0,1], [0,1,1], [0,1,3], [0,1,2.], [0,True,2]):
                with self.assertRaises(ValueError):
                    mps.reorder(state, basis, order)

    def test_single_factor_identity_preserves_complex_ray(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import Site
        from tenpy.linalg import np_conserved as npc
        basis = basis_for([3])
        v = np.array([1., 2j, -.5]); v /= np.linalg.norm(v)
        source = MPS.from_product_state([Site(npc.LegCharge.from_trivial(3))],
                    [v], dtype=np.complex128, unit_cell_width=1)
        changed, ordered, record = mps.reorder(source, basis, [0])
        self.assertEqual(ordered, basis)
        self.assertEqual(record['adjacent_swaps'], 0)
        self.assertEqual(record['maximum_bond'], 1)
        np.testing.assert_allclose(amplitudes(changed), v, atol=1e-15, rtol=0)

    def test_zero_discard_swaps_remain_valid_for_later_native_overlap(self):
        basis = basis_for([2]*6, [(1,-1)]*6)
        v = np.zeros((64,3),np.complex128); v[[7,11,19],np.arange(3)] = 1.
        source = mps_mes.combine(charged(v,6),np.ones(3)/np.sqrt(3))
        moved, ordered, _ = mps.reorder(source,basis,[2,0,4,1,3,5],trunc_params=NO_DISCARD)
        events = []
        restored = align([moved],ordered,basis,trunc_params=NO_DISCARD,observer=events.append)[0]
        # Native swaps with every truncation constraint disabled can create
        # zero Schmidt directions, even at exactly zero discarded weight.
        # The next ordinary contraction must still describe the original ray.
        self.assertAlmostEqual(source.overlap(restored).real,1.,places=13)
        self.assertAlmostEqual(restored.overlap(restored).real,1.,places=13)
        np.testing.assert_allclose(amplitudes(restored),v @ np.ones(3)/np.sqrt(3),atol=1e-14,rtol=0)
        self.assertEqual(sum(e['phase']=='mps_reorder_canonicalize' for e in events),1)

    def test_truncation_default_is_visible_and_refinement_uses_original(self):
        basis = basis_for([2]*8)
        v = np.zeros(256)
        for digits in itertools.product(range(2), repeat=4):
            row = sum(digit << (7-j) for j, digit in enumerate(x for d in digits for x in (d,d)))
            v[row] = .25
        source = native(v, basis)
        order = [0,2,4,6,1,3,5,7]
        source_bond = max(source.chi)
        small, b, report = mps.reorder(source, basis, order)
        exact, _, good = mps.reorder(source, basis, order, trunc_params=NO_DISCARD)
        self.assertEqual(report['trunc_params']['chi_max'], source_bond)
        self.assertGreater(report['discarded_weight_sum'], .1)
        self.assertLess(good['discarded_weight_sum'], 1e-24)
        self.assertLess(abs(small.overlap(exact)), .95)
        np.testing.assert_allclose(amplitudes(exact), explicit_permutation(v,basis,order), atol=1e-14)
        np.testing.assert_allclose(amplitudes(source), v, atol=1e-14)
        self.assertEqual(b.dimensions, basis.dimensions)


class NativePhysicalAction(unittest.TestCase):
    def test_active_graded_action_keeps_output_coordinates_and_operators(self):
        rng = np.random.default_rng(63)
        basis = basis_for([2]*6, [(1,-1)]*6)
        v = np.zeros((64,2), np.complex128)
        support = [i for i in range(64) if i.bit_count() == 3]
        v[support] = rng.normal(size=(len(support),2))+1j*rng.normal(size=(len(support),2))
        v /= np.linalg.norm(v,axis=0)
        states = charged(v,6)
        order = [2,5,1,4,0,3]
        for source, column in zip(states,v.T):
            source.norm = 1.7
            expected = explicit_permutation(1.7*column,basis,order)
            changed, returned, record = mps.permute(source,basis,order,trunc_params=NO_DISCARD)
            self.assertEqual(changed.dtype,np.dtype(np.complex128))
            np.testing.assert_allclose(amplitudes(changed),expected,atol=3e-14,rtol=0)
            self.assertEqual(returned,basis)
            self.assertEqual(changed.sites,source.sites)
            self.assertEqual(record['factor_order'],order)
            restored, _, _ = mps.permute(changed,basis,np.argsort(order).tolist(),trunc_params=NO_DISCARD)
            np.testing.assert_allclose(amplitudes(restored),1.7*column,atol=6e-14,rtol=0)
            np.testing.assert_allclose(amplitudes(source),1.7*column,atol=2e-14,rtol=0)
            passive, moved, _ = mps.reorder(source,basis,order,trunc_params=NO_DISCARD)
            np.testing.assert_allclose(amplitudes(passive),expected,atol=3e-14,rtol=0)
            self.assertNotEqual(moved,basis)
            with self.assertRaisesRegex(ValueError,'same ordered physical basis'):
                mps.overlap([source],basis,[passive],moved)

    def test_active_action_rejects_incompatible_local_coordinates_before_swapping(self):
        from tenpy.networks.mps import MPS
        for basis in (basis_for([2,3]),basis_for([2,2],[(1,1),(1,-1)]),
                      ProductBasis([((0,),'s'),((1,),'s')],[(0,1),(1,0)],[(1,1)]*2)):
            v=np.zeros(basis.dimension); v[0]=1.
            with patch.object(MPS,'swap_sites',side_effect=AssertionError('must not swap')):
                with self.assertRaisesRegex(ValueError,'matching local bases'):
                    mps.permute(native(v,basis),basis,[1,0])
        basis=basis_for([2,2]); v=np.zeros(4);v[0]=1.
        with self.assertRaisesRegex(ValueError,'complete permutation'):
            mps.permute(native(v,basis),basis,[0,0])

    def test_active_action_has_the_same_visible_refinement_control_as_cuts(self):
        basis=basis_for([2]*8)
        v=np.zeros(256)
        for digits in itertools.product(range(2),repeat=4):
            row=sum(digit << (7-j) for j,digit in enumerate(x for d in digits for x in (d,d)))
            v[row]=.25
        source=native(v,basis); order=[0,2,4,6,1,3,5,7]
        small, _, record=mps.permute(source,basis,order)
        fine, _, checked=mps.permute(source,basis,order,trunc_params=NO_DISCARD)
        self.assertEqual(record['trunc_params']['chi_max'],max(source.chi))
        self.assertGreater(record['discarded_weight_sum'],.1)
        self.assertLess(checked['discarded_weight_sum'],1e-24)
        self.assertLess(abs(small.overlap(fine)),.95)
        np.testing.assert_allclose(amplitudes(fine),explicit_permutation(v,basis,order),atol=2e-14)

    def test_active_action_preserves_distinct_output_site_operators(self):
        from tenpy.networks.mps import MPS
        basis=basis_for([2,3,2,3])
        rng=np.random.default_rng(84)
        v=rng.normal(size=basis.dimension);v/=np.linalg.norm(v)
        source=native(v,basis)
        for i,site in enumerate(source.sites):
            site.add_op('Marker',(i+1)*np.diag(np.arange(site.dim,dtype=np.float64)))
        order=[2,3,0,1]
        changed,b,_=mps.permute(source,basis,order,trunc_params=NO_DISCARD)
        reference=native(explicit_permutation(v,basis,order),basis)
        reference.sites=list(source.sites)
        self.assertEqual(changed.dtype,np.dtype(np.float64))
        self.assertEqual(changed.sites,source.sites)
        self.assertEqual(b,basis)
        np.testing.assert_allclose(changed.expectation_value('Marker'),
                                   reference.expectation_value('Marker'),atol=2e-14,rtol=0)

    def test_native_toric_shear_and_projection_preserve_finite_defects(self):
        from tenpy.linalg import np_conserved as npc
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.low_energy_test import edge_model, independent_edge, pauli_action
        h=Hamiltonian(interpret(edge_model()))
        base=independent_edge(np.eye(256),(2,2))
        site=lambda x,y,s:2*((y%2)*2+x%2)+s
        order=[0]*8
        for y,x in itertools.product(range(2),repeat=2):
            order[site(x,y,0)]=site(x+y,y,0)
            order[site(x,y,1)]=site(x+y+1,y,1)
        destinations=[]
        for row in range(256):
            bits=[(row >> (7-j)) & 1 for j in range(8)]
            output=[0]*8
            for y,x in itertools.product(range(2),repeat=2):
                output[site(x,y,0)]=bits[site(x+y,y,0)]
                output[site(x,y,1)]=bits[site(x+y,y,0)] ^ bits[site(x+y+1,y,1)]
            destinations.append(sum(a << (7-j) for j,a in enumerate(output)))
        self.assertEqual(len(set(destinations)),256)
        gate=np.zeros((2,2,2,2),np.float64)
        for a,b in itertools.product(range(2),repeat=2): gate[a,a^b,a,b]=1.
        for perturbation in (0.,.07):
            full=base+perturbation*(pauli_action(np.eye(256),8,x_sites=[0])
                                   +pauli_action(np.eye(256),8,z_sites=[3]))
            _,v=linalg.eigh(full); v=v[:,:4]
            if perturbation==0:
                z=v.T@pauli_action(v,8,z_sites=[0,2]);x=v.T@pauli_action(v,8,x_sites=[1,3])
                _,c=linalg.eigh(z+2*x)
                labels=[(round(a@z@a),round(a@x@a)) for a in c.T]
                v=v@c[:,[labels.index(p) for p in [(1,1),(1,-1),(-1,1),(-1,-1)]]]
            else:
                # A finite, nonorthogonal candidate frame is deliberately
                # retained; no identity-Gram substitution or unitary repair.
                v=v @ np.array([[1.,.12,0.,0.],[0.,1.,0.,0.],[0.,0.,1.,.09],[0.,0.,0.,1.]])
                v/=np.linalg.norm(v,axis=0)
            expected=np.zeros_like(v);expected[destinations]=v
            states=[native(x,h.basis) for x in v.T];images=[]
            for state in states:
                changed,_,_=mps.permute(state,h.basis,order,trunc_params=NO_DISCARD)
                for i in range(0,8,2):
                    legs=[changed.sites[i].leg,changed.sites[i+1].leg]
                    operator=npc.Array.from_ndarray(gate,legs+[leg.conj() for leg in legs],
                                  labels=['p0','p1','p0*','p1*'])
                    changed.apply_local_op(i,operator,unitary=True,cutoff=0.)
                changed.canonical_form()
                images.append(changed)
            actual=np.column_stack([amplitudes(s) for s in images])
            np.testing.assert_allclose(actual,expected,atol=3e-14,rtol=0)
            raw=mps.overlap(states,h.basis,images,h.basis)
            gram=mps.overlap(states,h.basis,states,h.basis)
            image_gram=mps.overlap(images,h.basis,images,h.basis)
            np.testing.assert_allclose(raw,v.conj().T@expected,atol=8e-14,rtol=0)
            # This small-Gram diagnostic is squared leakage; cancellation near
            # roundoff does NOT establish an exact zero or a positive norm.
            residual=expected-v @ linalg.lstsq(v,expected)[0]
            squared=image_gram-raw.conj().T @ linalg.solve(gram,raw,assume_a='pos')
            np.testing.assert_allclose(squared,residual.conj().T@residual,atol=8e-14,rtol=0)
            out=modular.from_action(raw,word='T',vacuum=0)
            if perturbation==0:
                np.testing.assert_allclose(out['relative_T'],np.diag([1.,1.,1.,-1.]),atol=2e-13,rtol=0)
                self.assertLess(out['offdiagonal_frobenius'],2e-13)
                # An arbitrary local swap is not a mapping-class operation;
                # unchanged norms do not make it preserve this low-energy span.
                bad_order=[1,0,2,3,4,5,6,7]
                bad=[mps.permute(s,h.basis,bad_order,trunc_params=NO_DISCARD)[0] for s in states]
                bad_raw=mps.overlap(states,h.basis,bad,h.basis)
                bad_gram=mps.overlap(bad,h.basis,bad,h.basis)
                self.assertGreater(np.trace(bad_gram-bad_raw.conj().T@bad_raw).real,.5)
            else:
                self.assertGreater(np.linalg.norm(residual),.01)
                self.assertGreater(out['offdiagonal_frobenius'],.01)
                self.assertGreater(np.linalg.norm(gram-np.eye(4)),.1)
            # The resulting ordinary native data remain independently usable.
            with tempfile.TemporaryDirectory() as directory:
                path=Path(directory)/'image.h5';mps.save(path,images[0],h.basis)
                loaded,basis=mps.load(path)
                replay=mps.overlap(states,h.basis,[loaded],basis)
                np.testing.assert_allclose(replay[:,0],raw[:,0],atol=3e-14,rtol=0)


class NativeCutActionComparison(unittest.TestCase):
    """Cross-cut comparisons are physical contractions, not a comparison registry."""

    def test_same_action_in_nonorthogonal_cut_frames_and_after_reload(self):
        rng = np.random.default_rng(811)
        basis = basis_for([2]*6, [(1,-1)]*6)
        source = np.zeros((64,3), np.complex128)
        source[[7,28,49], np.arange(3)] = 1.
        states = charged(source,6)
        # Two full frames of the same physical space, with different finite
        # rays, phases, norms and chain orders. They need not be orthogonal MES.
        transforms = [np.array([[1.,.11j,0.],[.07,1.,.09],[0.,0.,1.]]),
                      np.array([[1.,.15,0.],[0.,1.,-.13j],[.04,0.,1.]])]
        transforms = [c*np.exp(1j*rng.normal(size=3)) for c in transforms]
        regions = [[0,3], [0,1,3,4]]
        order = [2,3,4,5,0,1]
        frames = []
        references = []
        with tempfile.TemporaryDirectory() as directory:
            for cut, (transform, region) in enumerate(zip(transforms,regions)):
                original = [mps_mes.combine(states,c) for c in transform.T]
                prepared = [mps.prepare_cut(s,basis,region=region,
                                            trunc_params=NO_DISCARD) for s in original]
                for j,(s,b,_) in enumerate(prepared):
                    mps.save(Path(directory)/f'cut-{cut}-{j}.h5',s,b)
                loaded = [mps.load(Path(directory)/f'cut-{cut}-{j}.h5') for j in range(3)]
                frames.append(align([s for s,_ in loaded],loaded[0][1],basis,
                                    trunc_params=NO_DISCARD))
                references.append(source @ transform)
            left,right = frames
            a,b = references
            images = [[mps.permute(s,basis,order,trunc_params=NO_DISCARD)[0]
                       for s in frame] for frame in frames]
            expected = [np.column_stack([explicit_permutation(v,basis,order) for v in ref.T])
                        for ref in references]
            gram = mps.overlap(left,basis,left,basis)
            cross = mps.overlap(left,basis,right,basis)
            raw = [mps.overlap(frame,basis,image,basis) for frame,image in zip(frames,images)]
            np.testing.assert_allclose(gram,a.conj().T @ a,atol=3e-13,rtol=0)
            np.testing.assert_allclose(cross,a.conj().T @ b,atol=3e-13,rtol=0)
            for actual,ref,image in zip(raw,references,expected):
                np.testing.assert_allclose(actual,ref.conj().T @ image,atol=3e-13,rtol=0)
            transport = linalg.solve(gram,cross,assume_a='pos')
            np.testing.assert_allclose(a @ transport,b,atol=4e-13,rtol=0)
            np.testing.assert_allclose(transport.conj().T @ raw[0] @ transport,raw[1],
                                       atol=5e-13,rtol=0)
            self.assertGreater(np.linalg.norm(raw[0]-raw[1]),.1)
            # A full basis change can remove matrix differences even though
            # physical rays differ. It is not a proof of cut-stable MES rays.
            normalized = abs(cross)/np.sqrt(np.diag(gram).real[:,None]
                *np.diag(mps.overlap(right,basis,right,basis)).real[None,:])
            self.assertLess(np.min(np.max(normalized,axis=0)),.995)
            wrong = cross.conj().T @ raw[0] @ cross
            self.assertGreater(np.linalg.norm(wrong-raw[1]),.05)
            for image,frame,action in zip(images,frames,raw):
                g = mps.overlap(frame,basis,frame,basis)
                squared = mps.overlap(image,basis,image,basis)-action.conj().T @ linalg.solve(g,action)
                np.testing.assert_allclose(squared,0.,atol=5e-13,rtol=0)

    def test_ray_phases_orders_and_ambiguous_correspondence(self):
        basis = basis_for([2]*6, [(1,-1)]*6)
        source = np.zeros((64,3),np.complex128)
        source[[7,28,49],np.arange(3)] = 1.
        states = charged(source,6)
        order = [2,3,4,5,0,1]
        actions = [mps.permute(s,basis,order,trunc_params=NO_DISCARD)[0] for s in states]
        raw = mps.overlap(states,basis,actions,basis)
        transform = np.eye(3)[:,[2,0,1]]*np.exp(1j*np.array([.3,-.8,1.7]))
        changed = [mps_mes.combine(states,c) for c in transform.T]
        changed_action = [mps.permute(s,basis,order,trunc_params=NO_DISCARD)[0] for s in changed]
        cross = mps.overlap(states,basis,changed,basis)
        actual = mps.overlap(changed,basis,changed_action,basis)
        np.testing.assert_allclose(cross,transform,atol=8e-14,rtol=0)
        np.testing.assert_allclose(actual,transform.conj().T @ raw @ transform,atol=2e-13,rtol=0)
        self.assertGreater(np.linalg.norm(actual-raw),1.)
        fourier = np.exp(2j*np.pi*np.outer(np.arange(3),np.arange(3))/3)/np.sqrt(3)
        alternative = [mps_mes.combine(states,c) for c in fourier.T]
        ambiguous = mps.overlap(states,basis,alternative,basis)
        np.testing.assert_allclose(abs(ambiguous),1/np.sqrt(3),atol=1e-13,rtol=0)
        # Native contraction exposes the ambiguity. A shape or a solver label
        # cannot turn this into a one-to-one identification of physical rays.
        self.assertEqual(ambiguous.shape,cross.shape)

    def test_changed_span_and_changed_action_remain_visible(self):
        basis = basis_for([2]*6,[(1,-1)]*6)
        a = np.zeros((64,3),np.complex128);a[[7,28,49],np.arange(3)]=1.
        b = a.copy();b[:,1]*=np.sqrt(1-.04**2);b[11,1]=.04
        left,right = charged(a,6),charged(b,6)
        g = mps.overlap(left,basis,left,basis)
        cross = mps.overlap(left,basis,right,basis)
        native_squared = mps.overlap(right,basis,right,basis)-cross.conj().T @ linalg.solve(g,cross)
        residual = b-a @ linalg.lstsq(a,b)[0]
        np.testing.assert_allclose(native_squared,residual.conj().T @ residual,atol=1e-13,rtol=0)
        self.assertAlmostEqual(np.trace(native_squared).real,.04**2,places=12)
        # Same norms and matrix shapes do not establish the same action.
        forward = [mps.permute(s,basis,[2,3,4,5,0,1],trunc_params=NO_DISCARD)[0] for s in left]
        inverse = [mps.permute(s,basis,[4,5,0,1,2,3],trunc_params=NO_DISCARD)[0] for s in left]
        f = mps.overlap(left,basis,forward,basis)
        r = mps.overlap(left,basis,inverse,basis)
        np.testing.assert_allclose(f.conj().T,r,atol=1e-13,rtol=0)
        self.assertGreater(np.linalg.norm(f-r),1.)


class NativeModularS(unittest.TestCase):
    def test_complex_nonorthogonal_frames_need_actual_cross_gram(self):
        rng = np.random.default_rng(15)
        basis = basis_for([2]*6, [(1,-1)]*6)
        support = [i for i in range(64) if i.bit_count() == 3]
        orth, _ = linalg.qr(rng.normal(size=(20,3))+1j*rng.normal(size=(20,3)), mode='economic')
        original = np.zeros((64,3), np.complex128); original[support] = orth
        states = charged(original, 6)
        # Distinct, nonorthonormal physical frames of the same span.
        a = rng.normal(size=(3,3))+1j*rng.normal(size=(3,3))
        b = rng.normal(size=(3,3))+1j*rng.normal(size=(3,3))
        left = [mps_mes.combine(states, c) for c in a.T]
        right = [mps_mes.combine(states, c) for c in b.T]
        ca = rng.normal(size=(3,3))+1j*rng.normal(size=(3,3))
        cb = rng.normal(size=(3,3))+1j*rng.normal(size=(3,3))
        ca /= np.linalg.norm(original@a@ca, axis=0)
        cb /= np.linalg.norm(original@b@cb, axis=0)
        prepared = [mps.prepare_cut(s,basis,region=[1,3,4],trunc_params=NO_DISCARD) for s in right]
        ordered = prepared[0][1]
        with self.assertRaisesRegex(ValueError, 'same ordered physical basis'):
            mps.overlap(left,basis,[s for s,_,_ in prepared],ordered)
        right = align([s for s,_,_ in prepared],ordered,basis,trunc_params=NO_DISCARD)
        cross = mps.overlap(left,basis,right,basis)
        measured = ca.conj().T@cross@cb
        direct = (original@a@ca).conj().T@(original@b@cb)
        np.testing.assert_allclose(measured,direct,atol=2e-13,rtol=0)
        self.assertGreater(np.linalg.norm(measured-ca.conj().T@cb), .1)
        result = modular.phase_fixed_overlap(measured)
        np.testing.assert_allclose(abs(result['matrix']),abs(direct),atol=2e-13,rtol=0)
        self.assertGreater(np.linalg.norm(result['matrix'].conj().T@result['matrix']-np.eye(3)), .1)

    def test_three_cut_formula_consumes_native_complex_charge_frames(self):
        rng = np.random.default_rng(98)
        basis = basis_for([2]*6, [(1,-1)]*6)
        v = np.zeros((64,3),np.complex128); v[[7,11,19],np.arange(3)] = 1.
        source = charged(v,6)
        j = np.arange(3)
        expected = np.exp(2j*np.pi*np.outer(j,j)/3)/np.sqrt(3)
        t = np.diag(np.exp(-2j*np.pi*j*j/3))
        frames = []
        for transform,order in zip([np.eye(3),expected.conj().T,t @ expected.conj().T @ t],
                                   [[0,1,2,3,4,5],[2,0,4,1,3,5],[5,3,1,4,2,0]]):
            rays = [mps_mes.combine(source,c) for c in
                    (transform*np.exp(1j*rng.normal(size=3))).T]
            moved = [mps.reorder(s,basis,order,trunc_params=NO_DISCARD) for s in rays]
            frames.append(align([s for s,_,_ in moved],moved[0][1],basis,trunc_params=NO_DISCARD))
        a,b,c = frames
        result = modular.s_from_three_cuts(mps.overlap(b,basis,a,basis),
                    mps.overlap(b,basis,c,basis),mps.overlap(c,basis,a,basis))
        np.testing.assert_allclose(result['S'],expected,atol=3e-13,rtol=0)
        r21,_,r31 = [x['right_phases'] for x in result['phase_conventions']]
        spin = modular.spins_from_three_cuts(result['S'],r21,r31,attachment=0,vacuum=0)
        np.testing.assert_allclose(spin['relative_spins'],np.diag(t),atol=3e-13,rtol=0)

    def test_hu_ground_states_to_two_mes_cuts_and_s(self):
        from autotqft.lattice import interpret
        from autotqft.numerical.hamiltonian import Hamiltonian
        from autotqft.numerical.low_energy_test import edge_model, independent_edge, pauli_action
        h = Hamiltonian(interpret(edge_model()))
        _, v = linalg.eigh(independent_edge(np.eye(256),(2,2))); v = v[:,:4]
        states = [native(x,h.basis) for x in v.T]
        restored, chosen, references = [], [], []
        for region,zsites,xsites in [([0,1,2,3],[0,2],[1,3]),([0,1,4,5],[1,5],[0,4])]:
            z = v.T@pauli_action(v,8,z_sites=zsites)
            x = v.T@pauli_action(v,8,x_sites=xsites)
            _, c = linalg.eigh(z+2*x)
            labels = [(int(round(a@z@a)),int(round(a@x@a))) for a in c.T]
            c = c[:,[labels.index(label) for label in [(1,1),(1,-1),(-1,1),(-1,-1)]]]
            reference = v@c; references.append(reference)
            result = mps_mes.minimize_entropy(states,h.basis,region=region,starts=32,
                                               seed=4,trunc_params=NO_DISCARD)
            frame = align(result['frame'],result['basis'],h.basis,trunc_params=NO_DISCARD)
            actual = np.column_stack([amplitudes(s) for s in frame])@result['coordinates']
            matches = np.argmax(abs(reference.conj().T@actual),axis=1)
            self.assertEqual(len(set(matches)),4)
            self.assertGreater(np.min(abs(np.einsum('ij,ij->j',reference.conj(),actual[:,matches]))),1-1e-10)
            self.assertTrue(all(abs(result['attempts'][i]['renyi2_nats']-np.log(4))<1e-10 for i in matches))
            restored.append(frame); chosen.append(result['coordinates'][:,matches])
        raw = chosen[0].conj().T @ mps.overlap(restored[0],h.basis,restored[1],h.basis) @ chosen[1]
        measured = modular.phase_fixed_overlap(raw)['matrix']
        reference = modular.phase_fixed_overlap(references[0].conj().T@references[1])['matrix']
        np.testing.assert_allclose(measured,reference,atol=2e-7,rtol=0)
        np.testing.assert_allclose(abs(measured),.5,atol=2e-7,rtol=0)
        self.assertLess(np.linalg.norm(measured.conj().T @ measured-np.eye(4)),5e-7)

    def test_large_native_overlap_needs_no_ambient_ket(self):
        from tenpy.networks.mps import MPS
        basis = basis_for([2]*64, [(1,-1)]*64)
        a = dicke(64,2)
        b = a.copy(); b.apply_local_op(0,'JW')
        source = [a,b]
        gram = mps.overlap(source,basis,source,basis)
        transform = linalg.solve_triangular(linalg.cholesky(gram),np.eye(2))
        frame = [mps_mes.combine(source,c) for c in transform.T]
        s = np.array([[1.,1.],[1.,-1.]])/np.sqrt(2)
        right = [mps_mes.combine(frame,c) for c in s.T]
        original_theta = MPS.get_theta
        def local_theta(state,i,n=2,*args,**kwargs):
            if n > 2: raise AssertionError('No ambient ket in MPS overlaps/rearrangement.')
            return original_theta(state,i,n,*args,**kwargs)
        with patch.object(MPS,'get_theta',local_theta):
            order = [1,0]+list(range(2,64))
            moves = [mps.reorder(state,basis,order,trunc_params=NO_DISCARD) for state in right]
            right = align([a for a,_,_ in moves],moves[0][1],basis,trunc_params=NO_DISCARD)
            raw = mps.overlap(frame,basis,right,basis)
        np.testing.assert_allclose(modular.phase_fixed_overlap(raw)['matrix'],s,atol=1e-12,rtol=0)


if __name__ == '__main__':
    unittest.main()
