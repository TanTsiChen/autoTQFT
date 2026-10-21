"""Independent finite-ED and covariance controls for subspace parallel transport.

These fixtures supply physical paths and expectations only to developer tests.
The production operation sees small overlap matrices and makes no phase verdict.
"""
import itertools
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
from scipy import integrate, linalg

from autotqft.numerical import modular
from autotqft.numerical.low_energy_test import independent_edge, pauli_action


def from_frames(frames, endpoint_image):
    return modular.subspace_parallel_transport(
        (b.conj().T @ a for a, b in zip(frames, frames[1:])),
        endpoint_overlap=frames[0].conj().T @ endpoint_image)


def interacting_case(case, shape):
    """Evaluator-only physical input through the public lattice boundary."""
    from autotqft.lattice import interpret
    from autotqft.lattice.numerical_input import prepare_numerical_study
    from autotqft.lattice.physical_conditions import resolve_charges
    from autotqft.numerical.hamiltonian import Hamiltonian
    root = Path(__file__).resolve().parents[3]/'harness/benchmarks/numerical/set-1'/f'case-{case:03}'
    document = json.loads((root/'model.json').read_text())
    document['instance']['shape'] = shape
    physical = prepare_numerical_study(document,
        json.loads((root/'physical_conditions.json').read_text()))
    model = interpret(physical['model'])
    h = Hamiltonian(model)
    op, indices = h.sector(**resolve_charges(model, physical['physical_conditions']))
    return h, op, indices


def toric_path(steps, perturbation=0.):
    """Local CNOT shear plus explicit geometric relabelling on a 2x2 torus.

    A Z2 connection on a diagonal edge is the sum of its two path edges.
    CNOT h(x,y) -> v(x+1,y) introduces this diagonal connection. Relabel
    h(x,y) <- h(x+y,y), v(x,y) <- v(x+y+1,y) closes the sheared cellulation.
    See Zhu--Lavasani--Barkeshli, arXiv:1806.06078, Sec. III.2; this is a
    fixed finite positive control, not a general Hamiltonian-path builder.
    """
    n, d = 8, 256
    eye = np.eye(d)
    site = lambda x,y,s: 2*((y % 2)*2+x % 2)+s
    h0 = independent_edge(eye, (2,2))
    rows = np.arange(d)
    gates = []
    for y,x in itertools.product(range(2),repeat=2):
        c,t = site(x,y,0), site(x+1,y,1)
        destination = rows ^ (((rows >> (n-1-c)) & 1) << (n-1-t))
        gates.append(eye[:,destination])
    destination = []
    for row in rows:
        bits = [(int(row) >> (7-j)) & 1 for j in range(8)]
        output = [0]*8
        for y,x in itertools.product(range(2),repeat=2):
            output[site(x,y,0)] = bits[site(x+y,y,0)]
            output[site(x,y,1)] = bits[site(x+y+1,y,1)]
        destination.append(sum(b << (7-j) for j,b in enumerate(output)))
    permutation = np.zeros((d,d)); permutation[destination,rows] = 1.
    circuit = eye
    for gate in gates:
        circuit = gate @ circuit
    end = circuit @ h0 @ circuit.T
    identified = permutation.T @ h0 @ permutation
    perturb = -sum(pauli_action(eye,n,x_sites=[j])+
                   .7*pauli_action(eye,n,z_sites=[j]) for j in range(n))
    def path():
        if perturbation:
            for t in np.linspace(0,1,steps,endpoint=False):
                yield h0+perturbation*(1-t)*perturb
        for t in np.linspace(0,1,steps,endpoint=False):
            u = np.eye(d,dtype=np.complex128)
            phase = np.exp(-1j*np.pi*t)
            for gate in gates:
                u = ((1+phase)/2)*u+((1-phase)/2)*(gate @ u)
            yield u @ h0 @ u.conj().T
        # The exact endpoints share their ground kernel, not all excited
        # levels. Interpolate their local positive stabilizer penalties.
        for t in np.linspace(0,1,steps,endpoint=False):
            yield (1-t)*end+t*identified
        if perturbation:
            for t in np.linspace(0,1,steps,endpoint=False):
                yield permutation.T @ (h0+perturbation*t*perturb) @ permutation
        yield permutation.T @ (h0+perturbation*perturb) @ permutation
    frames, spectrum = [], []
    for h in path():
        energy, v = linalg.eigh(h)
        frames.append(v[:,:4])
        spectrum.append([float(energy[3]-energy[0]),float(energy[4]-energy[3])])
    return frames, permutation @ frames[-1], np.asarray(spectrum), circuit, permutation, h0


class SubspaceParallelTransport(unittest.TestCase):
    def test_three_interacting_contract_loops_against_kato_transport(self):
        # These physical onsite-potential loops test transport on actual
        # interacting models. They are NOT shears or modular-T controls.
        for case, shape, q in [(102, [3, 2], 2), (104, [2, 4], 4), (103, [3, 2], 3)]:
            with self.subTest(case=case):
                h, op, indices = interacting_case(case, shape)
                dense = op @ np.eye(len(indices), dtype=h.dtype)
                energy, v = linalg.eigh(dense)
                n = len(h.basis.factors)
                digits = np.asarray([[(int(i) >> (n-1-j)) & 1 for j in range(n)] for i in indices])
                w1 = np.diag((digits[:, 0]-digits[:, 1]).astype(np.float64))
                w2 = np.diag((digits[:, 2]-digits[:, 3]).astype(np.float64))
                amplitude = min(.01, float(energy[q]-energy[q-1])/12)
                self.assertGreater(amplitude, 0.)

                def system(t):
                    angle = 2*np.pi*t
                    e, u = linalg.eigh(dense+amplitude*(np.sin(angle)*w1+(1-np.cos(angle))*w2))
                    return e, u, amplitude*2*np.pi*(np.cos(angle)*w1+np.sin(angle)*w2)

                def derivative(t, y):
                    e, u, dh = system(t)
                    a, b = u[:, :q], u[:, q:]
                    cross = (b.conj().T @ dh @ a)/(e[:q][None, :]-e[q:][:, None])
                    z = y.reshape(len(indices), q)
                    return (b @ cross @ (a.conj().T @ z)-a @ cross.conj().T @ (b.conj().T @ z)).ravel()

                reference = integrate.solve_ivp(derivative, [0, 1], v[:, :q].ravel(),
                    method='DOP853', rtol=1e-11, atol=1e-12)
                self.assertTrue(reference.success)
                target = v[:, :q].conj().T @ reference.y[:, -1].reshape(len(indices), q)
                errors = []
                for steps in (16, 32, 64):
                    frames = [system(t)[1][:, :q] for t in np.linspace(0, 1, steps+1)]
                    result = from_frames(frames, frames[-1])
                    errors.append(linalg.norm(result['matrix']-target))
                self.assertLess(errors[-1], 1e-5)
                self.assertLess(errors[-1], errors[0]/10)

    def test_small_honeycomb_sample_does_not_supply_an_isolated_pair(self):
        _, op, indices = interacting_case(102, [2, 2])
        energy = linalg.eigh(op @ np.eye(len(indices), dtype=op.dtype), eigvals_only=True)
        # A reference multiplicity is not a substitute for the actual spectrum.
        self.assertLess(abs(energy[2]-energy[1]), 1e-12)
        self.assertGreater(energy[1]-energy[0], 1e-3)

    def test_nonabelian_transport_against_independent_kato_ode(self):
        rng = np.random.default_rng(93)
        a = rng.normal(size=(6,6))+1j*rng.normal(size=(6,6))
        generator = (a+a.conj().T)/4
        q0 = np.eye(6,dtype=np.complex128)[:,:2]
        p0 = q0 @ q0.conj().T
        diagonal = np.diag([-2.,-2.,1.,2.,3.,4.])
        def at(t):
            u = linalg.expm(-1j*t*generator)
            return u, u @ p0 @ u.conj().T
        def derivative(t,y):
            _, p = at(t)
            dp = -1j*(generator @ p-p @ generator)
            return ((dp @ p-p @ dp) @ y.reshape(6,2)).ravel()
        reference = integrate.solve_ivp(derivative,[0,1],q0.ravel(),
            method='DOP853',rtol=2e-12,atol=2e-13).y[:,-1].reshape(6,2)
        endpoint = at(1)[0].conj().T
        errors=[]; open_errors=[]
        for steps in (16,32,64):
            frames=[]
            for t in np.linspace(0,1,steps+1):
                u,_ = at(t)
                _, v = linalg.eigh(u @ diagonal @ u.conj().T)
                frames.append(v[:,:2])
            result=from_frames(frames,endpoint @ frames[-1])
            opened=modular.subspace_parallel_transport(
                (b.conj().T @ a for a,b in zip(frames,frames[1:])))
            self.assertIsNone(opened['matrix'])
            self.assertIsNone(opened['endpoint_overlap'])
            open_errors.append(float(linalg.norm(frames[-1] @ opened['open_transport']
                - reference @ (q0.conj().T @ frames[0]))))
            target=frames[0].conj().T @ endpoint @ reference @ (q0.conj().T @ frames[0])
            errors.append(float(np.linalg.norm(result['matrix']-target)))
        self.assertLess(errors[2],errors[1]/3.8)
        self.assertLess(errors[1],errors[0]/3.8)
        self.assertLess(errors[-1],5e-4)
        self.assertLess(open_errors[2],open_errors[1]/3.8)
        self.assertLess(open_errors[1],open_errors[0]/3.8)
        self.assertLess(open_errors[-1],5e-4)

    def test_independent_frame_gauges_and_reversed_path(self):
        rng=np.random.default_rng(2)
        base=linalg.qr(rng.normal(size=(8,3))+1j*rng.normal(size=(8,3)),mode='economic')[0]
        a=rng.normal(size=(8,8))+1j*rng.normal(size=(8,8)); a=(a+a.conj().T)/3
        frames=[linalg.expm(-1j*t*a) @ base for t in np.linspace(0,.6,19)]
        endpoint=linalg.expm(.6j*a)
        reference=from_frames(frames,endpoint @ frames[-1])
        gauges=[linalg.qr(rng.normal(size=(3,3))+1j*rng.normal(size=(3,3)))[0] for _ in frames]
        changed=[q @ g for q,g in zip(frames,gauges)]
        actual=from_frames(changed,endpoint @ changed[-1])
        np.testing.assert_allclose(actual['matrix'],gauges[0].conj().T @ reference['matrix'] @ gauges[0],atol=1e-13)
        links=[b.conj().T @ a for a,b in zip(frames,frames[1:])]
        opened=modular.subspace_parallel_transport(iter(links))
        gauged=modular.subspace_parallel_transport(
            (b.conj().T @ a for a,b in zip(changed,changed[1:])))
        np.testing.assert_allclose(gauged['open_transport'],
            gauges[-1].conj().T @ opened['open_transport'] @ gauges[0],atol=1e-13)
        reverse=modular.subspace_parallel_transport([x.conj().T for x in links[::-1]])
        self.assertIsNone(reverse['matrix'])
        np.testing.assert_allclose(reverse['open_transport'],reference['open_transport'].conj().T,atol=1e-13)

    def test_endpoint_loss_is_not_polar_repaired(self):
        q=np.eye(3)[:,:2]
        last=q.copy(); last[:,1]=[0.,.8,.6]
        result=from_frames([q,last],last)
        np.testing.assert_allclose(result['matrix'],np.diag([1.,.8]),atol=1e-15)
        self.assertNotIn('T',result)
        self.assertNotIn('gap',result)
        self.assertGreater(np.linalg.norm(result['matrix'].T @ result['matrix']-np.eye(2)),.3)

    def test_native_mps_links_match_full_ed_physical_columns(self):
        from autotqft.numerical import mps
        from autotqft.numerical.states_test import basis_for, native
        frames,endpoint,_,_,_,_=toric_path(4,.08)
        basis=basis_for([2]*8)
        initial=[native(v,basis) for v in frames[0].T]
        previous=initial
        links=[]
        for frame in frames[1:]:
            current=[native(v,basis) for v in frame.T]
            gram=mps.overlap(current,basis,current,basis)
            np.testing.assert_allclose(gram,np.eye(4),atol=3e-13)
            links.append(mps.overlap(current,basis,previous,basis))
            previous=current
        endpoint_states=[native(v,basis) for v in endpoint.T]
        closure=mps.overlap(initial,basis,endpoint_states,basis)
        actual=modular.subspace_parallel_transport(links,endpoint_overlap=closure)
        reference=from_frames(frames,endpoint)
        np.testing.assert_allclose(actual['matrix'],reference['matrix'],atol=4e-13)
        np.testing.assert_allclose(actual['link_singular_values'],reference['link_singular_values'],atol=2e-13)

    def test_single_level_geometric_phase_is_not_topological_classification(self):
        theta=.9
        frames=[np.array([[np.cos(theta/2)],[np.exp(1j*p)*np.sin(theta/2)]]) for p in np.linspace(0,2*np.pi,513)]
        result=from_frames(frames,frames[-1])
        expected=np.exp(-1j*np.pi*(1-np.cos(theta)))
        self.assertLess(abs(result['matrix'][0,0]-expected),2e-5)
        self.assertEqual(result['matrix'].shape,(1,1))
        self.assertNotIn('relative_T',result)

    def test_invalid_and_singular_links_and_native_fallback(self):
        for bad in ([],[np.zeros((2,2))],[np.ones((2,2))],[np.eye(3)],
                    [np.array([[np.nan,0],[0,1]])],[np.eye(2,dtype=np.float32)]):
            with self.subTest(bad=bad), self.assertRaises((ValueError,linalg.LinAlgError)):
                modular.subspace_parallel_transport(bad,endpoint_overlap=np.eye(2))
        for bad in ([],[np.zeros((2,2))],[np.ones((2,2))],[np.eye(2),np.eye(3)],
                    [np.array([[np.nan,0],[0,1]])],[np.eye(2,dtype=np.float32)]):
            with self.subTest(open_path=bad), self.assertRaises((ValueError,linalg.LinAlgError)):
                modular.subspace_parallel_transport(iter(bad))
        native=linalg.svd; drivers=[]
        def unreliable(a,**kwargs):
            drivers.append(kwargs['lapack_driver'])
            if kwargs['lapack_driver']=='gesdd':
                raise linalg.LinAlgError('Simulated native nonconvergence')
            return native(a,**kwargs)
        with patch.object(modular.linalg,'svd',side_effect=unreliable):
            result=modular.subspace_parallel_transport([np.diag([.9,.8])],endpoint_overlap=np.eye(2))
        self.assertEqual(drivers,['gesdd','gesvd'])
        np.testing.assert_allclose(result['matrix'],np.eye(2),atol=1e-15)

    def test_local_toric_shear_exact_and_perturbed_full_diagonalization(self):
        for perturbation in (0.,.08):
            errors=[]
            for steps in (16,32,64):
                frames,endpoint,spectrum,circuit,permutation,h0=toric_path(steps,perturbation)
                result=from_frames(frames,endpoint)
                if perturbation == 0 and steps == 16:
                    q=frames[0]; physical=permutation @ circuit
                    zx=pauli_action(np.eye(256),8,z_sites=[0,2])
                    zy=pauli_action(np.eye(256),8,z_sites=[1,5])
                    # Verify the actual cycle action, not just a spectrum
                    # that happens to have the desired multiplicities.
                    np.testing.assert_allclose(physical @ q,
                        q @ (q.conj().T @ physical @ q),atol=5e-13)
                    np.testing.assert_allclose(q.conj().T @ physical.conj().T @ zx @ physical @ q,
                        q.conj().T @ zx @ q,atol=5e-13)
                    np.testing.assert_allclose(q.conj().T @ physical.conj().T @ zy @ physical @ q,
                        q.conj().T @ zx @ zy @ q,atol=5e-13)
                # The common phase is removed ONLY for this known-control
                # spectral comparison, without relabelling or modifying data.
                values=linalg.eigvals(result['matrix'])
                common=np.trace(result['matrix'])/abs(np.trace(result['matrix']))
                values=values/common
                errors.append(float(np.linalg.norm(np.sort_complex(values)-np.array([-1.,1.,1.,1.]))))
                self.assertGreater(float(np.min(spectrum[:,1])),3.)
                self.assertLess(float(np.max(spectrum[:,0])),.2)
                self.assertLess(np.linalg.norm(result['matrix'].conj().T @ result['matrix']-np.eye(4)),2e-12)
            # A finite path mesh has its own error even with accurate full ED.
            self.assertLess(errors[-1],2e-3)
            self.assertLess(errors[-1],errors[-2]/3.8)
            self.assertLess(errors[-2],errors[-3]/3.8)


if __name__=='__main__':
    unittest.main()
