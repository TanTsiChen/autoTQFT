"""Selected physical candidate -> independent ED -> original-file feedback.

These are native integration controls, not model-driven research or phase
identification. Run explicitly in the qualified numerical environment.
"""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from autotqft.lattice import interpret
from autotqft.lattice import materials, products, research
from autotqft.numerical import vectors
from autotqft.lattice.numerical_input import prepare_numerical_input
from autotqft.realization.proposal import prepare_proposal


ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / 'harness/contracts/examples/lattice-v2'

# The numerical process receives only an anonymous physical file and its output
# directory. Even importable old workflow and target readers are unavailable.
SOLVE = '''
import importlib.abc, json, sys
from pathlib import Path
class NoWorkflow(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith(('autotqft.realization', 'autotqft.dshworker',
            'autotqft.search', 'autotqft.evidence', 'autotqft.completion',
            'autotqft.verification', 'autotqft.execution', 'tenpy', 'quspin')):
            raise AssertionError('Scientific operation imported control/target: '+fullname)
sys.meta_path.insert(0, NoWorkflow())
from autotqft.lattice import interpret, load
from autotqft.numerical.hamiltonian import Hamiltonian
from autotqft.numerical import ed, vectors
root = Path(sys.argv[1])
h = Hamiltonian(interpret(load(root/'physical.json')))
count = min(3, h.basis.dimension)
energies, states, diagnostics = ed.solve(h.action(), count, method='gd')
vectors.save(root/'states.npz', states, h.basis)
(root/'spectrum.json').write_text(json.dumps({
    'model': 'physical.json', 'states': 'states.npz',
    'energies': energies.tolist(), 'diagnostics': diagnostics,
    'requested_count': count, 'scope': 'full physical space, low-energy prefix'
}, allow_nan=False)+'\\n')
'''


class IndependentEDHandoff(unittest.TestCase):
    def exercise(self, example):
        with tempfile.TemporaryDirectory(prefix='autotqft-ed-handoff-') as temporary:
            root = Path(temporary)
            candidate = root/'candidate'
            candidate.mkdir()
            (candidate/'model.json').write_bytes((EXAMPLES/example).read_bytes())
            source = 'Named target and construction argument: private transport control.\n'
            (candidate/'source.md').write_text(source)
            proposal = prepare_proposal(candidate/'model.json', candidate/'source.md',
                method='selected developer control',
                assembly_notes=['Only the bound physical definition enters numerics.'])
            (candidate/'proposal.json').write_text(json.dumps(proposal)+'\n')
            selected = products.read_candidate((candidate/'proposal.json').read_bytes(),
                model=(candidate/'model.json').read_bytes(),
                source=(candidate/'source.md').read_bytes())
            physical = prepare_numerical_input(selected['model'])
            original = interpret(selected['model'])
            expected = np.array(original.matrix(list(original.full_basis())).evalf(),
                                dtype=np.complex128)

            results = root/'scientific'
            results.mkdir()
            model_bytes = (json.dumps(physical)+'\n').encode()
            (results/'physical.json').write_bytes(model_bytes)
            self.assertNotIn(source.strip(), model_bytes.decode())
            self.assertNotIn('category_input', physical)
            self.assertNotIn('category_resource', physical)
            self.assertNotIn('source_map', physical)
            # This invocation is disposable; none of its files select a state.
            invocation = root/'invocation'
            invocation.mkdir()
            process = subprocess.run([sys.executable, '-B', '-c', SOLVE, str(results)],
                cwd=invocation, env={**os.environ, 'PYTHONPATH': str(ROOT/'prototype')},
                capture_output=True, text=True)
            self.assertEqual(process.returncode, 0, process.stderr)
            shutil.rmtree(invocation)
            spectrum = json.loads((results/'spectrum.json').read_text())
            states, basis, indices = vectors.load(results/'states.npz')
            self.assertIsNone(indices)
            count = spectrum['requested_count']
            np.testing.assert_allclose(spectrum['energies'],
                np.linalg.eigvalsh(expected)[:count], atol=2e-9, rtol=0)
            np.testing.assert_allclose(expected@states,
                states*np.asarray(spectrum['energies']), atol=2e-9, rtol=0)
            # Actual columns, including a non-prefix selection, survive removal
            # of the producer. Measurement does not consume a spectrum/plan.
            chosen = [count-1, 0]
            entropy = vectors.entropy(states[:, chosen], basis, region=[0])
            observation = {'state_file': 'states.npz', 'columns': chosen,
                           'region': [0], 'measurement': entropy}
            (results/'entropy.json').write_text(json.dumps(observation)+'\n')

            # These two texts are explicit scripted fixtures. They demonstrate
            # the handoff, not an agent assessment or a numerical phase rule.
            (results/'assessment.md').write_text(
                'intrinsic_order_assessment: inconclusive\n\n'
                'This control has one finite size and three low eigenpairs. '
                'No topological classification is claimed. See spectrum.json '
                'and entropy.json for the actual computation and selected states.\n')
            (candidate/'comparison.md').write_text(
                'The selected target remains untested by this limited evidence. '
                'This is neither a phase rejection nor evidence against other TQFTs.\n')
            view = root/'feedback'
            refs = []
            for path in (results/'assessment.md', results/'spectrum.json',
                         results/'entropy.json', candidate/'comparison.md'):
                item = materials.select(path.parent, path.name)
                materials.retain(view, path.name, item)
                refs.append({'resource': path.name, **materials.binding(item.raw)})
                self.assertEqual(materials.location(view, path.name)[0], path.resolve())
            item = materials.select(candidate, 'proposal.json')
            materials.retain(view, 'proposal.json', item)
            candidate_ref = {'resource': 'proposal.json', **materials.binding(item.raw)}
            decision = research.decide(action='study',
                reason='Resolve finite-size evidence without changing its target-independent assessment.',
                candidate=candidate_ref, sources=refs,
                numerical_research='Investigate useful additional finite sizes and competing explanations.',
                required_sources=['assessment.md', 'comparison.md'])
            raw_decision = json.dumps(decision).encode()
            read = lambda ref: materials.read(view, ref['resource'], ref)
            self.assertEqual(research.read_decision(raw_decision, read=read), decision)
            self.assertEqual(len(list(root.rglob('states.npz'))), 1)
            self.assertEqual(len(list(root.rglob('assessment.md'))), 1)
            self.assertNotIn('states.npz', materials.names(view))
            # Later reuse checks the selected original report, not a stale
            # in-memory copy. The state need not be reread to make a decision.
            (results/'assessment.md').write_text('Changed interpretation.\n')
            with self.assertRaises(ValueError):
                research.read_decision(raw_decision, read=read)

    def test_real_qubits(self):
        self.exercise('edge-qubits.json')

    def test_interacting_complex_fermions(self):
        self.exercise('square-fermion.json')


if __name__ == '__main__':
    unittest.main()
