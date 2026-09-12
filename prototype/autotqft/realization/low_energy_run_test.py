"""Bound archive reopening, physical basis and failed-attempt controls."""

import hashlib
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
import uuid

import numpy as np

from autotqft.realization import low_energy as low, low_energy_run as run
from autotqft.realization.matrix_free_test import EXAMPLES, physical, OPTIONS, checked_boundary_result
from autotqft.lattice.expressions import DefinitionError, load


class LowEnergyRunTest(unittest.TestCase):
    def test_complete_sectors_archive_all_seven_local_spaces_in_physical_coordinates(self):
        from autotqft.realization.conserved_sectors_test import model_for
        from autotqft.realization import conserved_sectors, dense_reference, matrix_free
        from scipy import linalg
        for family in ('spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
                       'spin_half', 'spin_one', 'spin_three_half'):
            with self.subTest(family=family):
                document, charges = model_for(family, complex_hopping=True)
                parent = matrix_free.compile_hamiltonian(document, memory_bytes=2**30)
                split = conserved_sectors.partition(parent, charges, memory_bytes=2**30)
                label = max(split['sectors'], key=lambda k: len(split['sectors'][k]))
                result = low.solve_sector_dense(document, sector={'charges': charges, 'label': list(label)},
                                                memory_bytes=2**30)
                full = dense_reference.solve(document, max_dimension=64, tolerance=1e-9)
                indices = result.physical_indices
                exact, vectors = linalg.eigh(full.matrix[np.ix_(indices, indices)], driver='evd')
                from autotqft.realization.ed_qualification import assess_eigenpairs
                compared = assess_eigenpairs(result.energies, result.states, exact, vectors,
                    requested_count=len(exact), energy_tolerance=1e-11, subspace_tolerance=1e-8, cluster_tolerance=1e-10)
                self.assertEqual(compared['status'], 'passed', compared)
                with tempfile.TemporaryDirectory() as directory:
                    root = Path(directory)/'run'
                    digest = run.save(result, root)
                    before = {p.name: p.read_bytes() for p in root.iterdir()}
                    with patch.object(low, 'solve_sector_dense', side_effect=AssertionError('No repeated ED')):
                        reopened, _ = run.reopen(root, expected_manifest_sha256=digest['sha256'], memory_bytes=2**30)
                    np.testing.assert_array_equal(reopened.physical_indices, indices)
                    np.testing.assert_array_equal(reopened.states, result.states)
                    self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})

    def test_partial_sector_archive_retains_complement_scope_and_matches_free_fermions(self):
        from autotqft.realization.ed_size_controls import translated_chain
        from autotqft.realization.ed_qualification import assess_eigenpairs
        from itertools import combinations
        n = 12
        selection = {'charges': [{'kind': 'sum', 'local_values': [[0, 1]]*n}], 'label': [2]}
        result = low.solve_matrix_free(translated_chain('fermion_massive', n), initial_count=2,
            minimum_count=2, max_count=6, memory_bytes=2**30, solver='adaptive', sector=selection)
        # Independent one-body sine waves and antisymmetric two-body products.
        modes = np.arange(1, n+1)
        single = np.sqrt(2/(n+1))*np.sin(np.pi*np.outer(modes, modes)/(n+1))
        energies = 3-2*np.cos(np.pi*modes/(n+1))
        pairs = list(combinations(range(n), 2))
        values = np.asarray([energies[a]+energies[b] for a, b in pairs])
        occupations = [[i for i in range(n) if int(row) & (1 << (n-i-1))] for row in result.physical_indices]
        vectors = np.asarray([[single[i, a]*single[j, b]-single[i, b]*single[j, a] for a, b in pairs]
                              for i, j in occupations])
        order = np.argsort(values)
        compared = assess_eigenpairs(result.energies, result.states, values[order], vectors[:, order],
            requested_count=len(result.energies), energy_tolerance=1e-10, subspace_tolerance=1e-7, cluster_tolerance=1e-10)
        self.assertEqual(compared['status'], 'passed', compared)
        self.assertEqual(result.states.shape[0], 66)
        self.assertEqual(result.summary()['window']['full_physical_dimension'], 4096)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)/'run'
            digest = run.save(result, root)
            reopened, _ = run.reopen(root, expected_manifest_sha256=digest['sha256'], memory_bytes=2**30)
            self.assertEqual(reopened.summary(), result.summary())

    def test_archive_with_double_digit_domains_reopens_without_rewriting(self):
        from copy import deepcopy
        document = physical('edge-qubits')
        domain = next(iter(document['domains'].values()))
        for i in range(12):
            document['domains'][f'extra_domain_{i}'] = deepcopy(domain)
        result = low.solve_matrix_free(document, **OPTIONS)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'archive'
            binding = run.save(result, root)
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            with patch.object(low, 'lobpcg', side_effect=AssertionError('no new eigensolve')):
                reopened, _ = run.reopen(root, expected_manifest_sha256=binding['sha256'], memory_bytes=2**29)
            np.testing.assert_array_equal(reopened.energies, result.energies)
            np.testing.assert_array_equal(reopened.states, result.states)
            self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})

    def test_standalone_solver_cannot_exceed_its_execution_memory_allocation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root/'input.json').write_text(json.dumps(physical('square-fermion')))
            (root/'options.json').write_text(json.dumps({**OPTIONS, 'memory_bytes': 2**30}))
            argv = ['low_energy_run', 'solve', '--input', str(root/'input.json'),
                    '--options', str(root/'options.json'), '--output', str(root/'result')]
            with patch.object(sys, 'argv', argv), \
                 patch.dict(os.environ, {'AUTOTQFT_EXECUTION_MEMORY_BYTES': str(2**29)}), \
                 patch.object(low, 'solve_matrix_free') as solve:
                with self.assertRaisesRegex(ValueError, 'must fit the execution allocation'):
                    run.main()
                solve.assert_not_called()
            self.assertFalse((root/'result').exists())

    def test_counted_terminal_subspace_retains_a_lower_gap_without_inventing_an_upper(self):
        from autotqft.realization import spectral_window
        options = {**OPTIONS, 'initial_count':4, 'max_count':4, 'minimum_count':4,
                   'solver':'adaptive', 'count_max_sectors':256}
        result = low.solve_matrix_free(physical('edge-qubits'), **options)
        row = spectral_window.gap_report(result.summary())['prefixes'][-1]
        self.assertEqual(row['q'], 4)
        self.assertEqual(row['gap_status'], 'lower_estimate_only')
        self.assertGreater(row['gap_lower_estimate'], 0)
        self.assertIsNone(row['gap_interval_estimate'])

    def test_exact_block_count_reopens_with_its_distinct_verification_scope(self):
        from copy import deepcopy
        from autotqft.realization import pauli_reference, pauli_block_counts, pauli_count

        result = low.solve_matrix_free(physical("edge-qubits"), **OPTIONS,
                                      minimum_count=8, solver="adaptive", count_max_sectors=256)
        reference = pauli_reference.prepare(result.model.document, dtype=result.matrix.dtype, memory_bytes=2**29)
        counts = pauli_block_counts.interval_counts(reference, requested_count=8, max_sectors=256)
        self.assertTrue(counts['intervals'])
        # Supply the actual independently computed proof before production
        # assessment, so every dependent precision/eligibility field agrees.
        with patch.object(pauli_count, 'interval_counts', return_value=counts):
            result = low.solve_matrix_free(physical("edge-qubits"), **OPTIONS,
                                          minimum_count=8, solver="adaptive", count_max_sectors=256)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'counted'
            binding = run.save(result, root)
            with patch.object(pauli_block_counts, 'interval_counts', side_effect=AssertionError('no new proof on read')):
                reopened, _ = run.reopen(root, expected_manifest_sha256=binding['sha256'], memory_bytes=2**29)
            self.assertEqual(reopened.quality['interval_count_evidence']['method'], pauli_block_counts.METHOD)
        summary = result.summary()
        for field, value in [('physical_eigensolver_data_consumed', True), ('eigensolver_data_consumed', False)]:
            forged = deepcopy(summary)
            forged['quality']['interval_count_evidence'][field] = value
            with self.assertRaises(ValueError):
                run.validate_interval_counts(forged)
        forged = deepcopy(summary)
        forged['quality']['interval_count_evidence']['intervals'][0]['minimum_dominance_numerator'] = 0
        with self.assertRaises(ValueError):
            run.validate_interval_counts(forged)

    def test_gap_assessment_reopens_original_evidence_without_solving_or_upgrading_it(self):
        from autotqft.realization import pauli_count, spectral_guard

        result = low.solve_matrix_free(physical("edge-qubits"), **OPTIONS,
                                      minimum_count=8, solver="adaptive", count_max_sectors=256)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            archive = root / "result"
            binding = run.save(result, archive)
            (root / "binding.json").write_text(json.dumps(binding))
            before = {p.name: p.read_bytes() for p in archive.iterdir()}
            argv = ["low_energy_run", "assess", "--result", str(archive),
                    "--binding", str(root / "binding.json"), "--memory-bytes", str(2**29),
                    "--output", str(root / "assessment.json")]
            with patch.object(sys, "argv", argv), contextlib.redirect_stdout(io.StringIO()), \
                 patch.object(low, "lobpcg", side_effect=AssertionError("no eigensolve")), \
                 patch.object(pauli_count, "interval_counts", side_effect=AssertionError("no new count")), \
                 patch.object(spectral_guard, "probe", side_effect=AssertionError("no new random evidence")):
                run.main()
            assessment = json.loads((root / "assessment.json").read_bytes())
            self.assertEqual(assessment["reopened"]["manifest_sha256"], binding["sha256"])
            gap = assessment["spectrum"]["prefixes"][3]
            self.assertEqual(gap["gap_status"], "positive_lower_estimate")
            self.assertIsNone(assessment["spectrum"]["bulk_gap"])
            self.assertEqual(before, {p.name: p.read_bytes() for p in archive.iterdir()})

    def test_boundary_evidence_reopens_without_repeating_comparisons(self):
        result, _ = checked_boundary_result()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "boundary"
            binding = run.save(result, root)
            original = {p.name: p.read_bytes() for p in root.iterdir()}
            with patch.object(low, "lobpcg", side_effect=AssertionError("must not solve")), \
                 patch.object(low, "compare_frames", side_effect=AssertionError("bound comparisons remain historical")):
                reopened, _ = run.reopen(root, expected_manifest_sha256=binding["sha256"], memory_bytes=2**29)
            self.assertEqual(reopened.summary(), result.summary())
            self.assertEqual(original, {p.name: p.read_bytes() for p in root.iterdir()})

    def test_current_execution_collects_success_and_numerical_failure(self):
        from autotqft.realization import numerical_execution as execution

        parent = os.environ.get("AUTOTQFT_C_TEST_OUTPUT")
        root = Path(tempfile.mkdtemp(prefix="low-energy-execution-", dir=parent)).resolve()
        if parent is None:
            self.addCleanup(shutil.rmtree, root)
        pool = execution.LocalExecution.create(root / "pool", threads=1, memory_bytes=2**29)
        source = Path(__file__).resolve().parents[3]
        paths = ["prototype/autotqft/__init__.py", "prototype/autotqft/realization/__init__.py"]
        paths += ["prototype/autotqft/lattice/" + name + ".py" for name in
                  ("__init__", "model", "couplings", "expressions", "geometry", "operators", "render")]
        paths += ["prototype/autotqft/realization/" + name + ".py" for name in
                  ("numerical_input", "numerical_precision", "dense_reference", "observables", "matrix_free", "conserved_sectors", "low_energy", "low_energy_run", "spectral_window", "spectral_guard")]
        document = physical("square-fermion")
        inputs = {"physical.json": (json.dumps(document) + "\n").encode()}
        stages = []
        for name, iterations in (("success", 200), ("failure", 1)):
            inputs[name + ".options.json"] = json.dumps({**OPTIONS, "max_iterations": iterations}).encode()
            stages.extend([
                {"id": name + "-solve", "argv": ["python", "-B", "-m", "autotqft.realization.low_energy_run", "solve",
                    "--input", "../input/physical.json", "--options", "../input/" + name + ".options.json",
                    "--output", name], "required_outputs": [name + "/manifest.json", name + "/states.npz"]},
                {"id": name + "-reopen", "argv": ["python", "-B", "-m", "autotqft.realization.low_energy_run", "reopen",
                    "--result", name, "--binding", name + ".binding.json", "--memory-bytes", str(2**29),
                    "--output", name + ".reopened.json"], "required_outputs": [name + ".reopened.json"]}])
        prepared = pool.prepare(source_root=source, source_paths=paths, inputs=inputs, stages=stages,
                                threads=1, memory_bytes=2**29, wall_seconds=30)
        job = prepared["job"]
        try:
            self.assertEqual(pool.prepared(job)["inputs"], inputs)
            pool.submit(job)
            deadline = time.monotonic() + 40
            while time.monotonic() < deadline:
                view = pool.reconcile(job)
                if view["last_observation"]["state"] in execution.TERMINAL and not view["reservation_held"]:
                    break
                time.sleep(.1)
            collected = execution.LocalExecution(pool.root).collect(job)
            self.assertEqual(collected["result"]["state"], "SUCCEEDED")
            self.assertEqual([s["id"] for s in collected["result"]["stages"]], [s["id"] for s in stages])
            for name, status in (("success", "returned_pairs_revalidated"), ("failure", "failed_attempt_reopened")):
                directory = collected["output_root"] / name
                expected = collected["result"]["outputs"][name + "/manifest.json"]["sha256"]
                with patch.object(low, "lobpcg", side_effect=AssertionError("must not solve")):
                    result, checked = run.reopen(directory, expected_manifest_sha256=expected, memory_bytes=2**29)
                self.assertEqual(checked["status"], status)
                self.assertEqual(low.prepare_numerical_input(result.model.document), document)
                self.assertEqual(json.loads(json.dumps(result.summary(), allow_nan=False)),
                                 json.loads((directory / "summary.json").read_bytes()))
                self.assertEqual(low.observe(result, max_probe_elements=10**6)["status"], "no_qualified_probe_prefix")
                self.assertEqual(result.quality["coverage"], "unresolved")
        finally:
            view = pool.inspect(job, log_bytes=0)
            if view["backend"] == "running":
                pool.control(job, control_id=uuid.uuid4().hex, action="cancel",
                             expected_request=view["request"], observed_at=view["last_observation"]["observed_at"])
                deadline = time.monotonic() + 10
                while time.monotonic() < deadline and pool.reconcile(job)["reservation_held"]:
                    time.sleep(.1)

    def test_cli_preserves_exact_physical_numbers_and_rejects_duplicate_keys(self):
        source = (EXAMPLES / "binary-cell.json").read_text()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            options = root / "options.json"
            options.write_text(json.dumps(OPTIONS))
            for kind, replacement in (("decimal", '"alpha": 2.0000000000000001'),
                                      ("duplicate", '"alpha": 100, "alpha": 2')):
                path, output = root / (kind + ".json"), root / kind
                path.write_text(source.replace('"alpha": 2', replacement))
                argv = ["low_energy_run", "solve", "--input", str(path),
                        "--options", str(options), "--output", str(output)]
                with self.subTest(kind=kind), patch.object(sys, "argv", argv), \
                     contextlib.redirect_stdout(io.StringIO()):
                    if kind == "duplicate":
                        with patch.object(low, "solve_matrix_free", side_effect=AssertionError("must reject before solve")), \
                             self.assertRaises(DefinitionError):
                            run.main()
                        self.assertFalse(output.exists())
                    else:
                        run.main()
                        self.assertEqual(load(output / "physical.json"), low.prepare_numerical_input(load(path)))

    def test_reopen_preserves_producer_versions_under_a_later_runtime(self):
        result = low.solve_matrix_free(physical("binary-cell"), **OPTIONS)
        original = result.summary()
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "result"
            binding = run.save(result, root)
            with patch.object(low.scipy, "__version__", "later-scipy"), \
                 patch.object(low.np, "__version__", "later-numpy"), \
                 patch.object(low, "lobpcg", side_effect=AssertionError("must not solve")):
                reopened, _ = run.reopen(root, expected_manifest_sha256=binding["sha256"], memory_bytes=2**29)
                self.assertEqual(result.summary(), original)
                self.assertEqual(reopened.summary(), original)

    def test_reopen_revalidates_pairs_without_solver_or_global_matrix(self):
        result = low.solve_matrix_free(physical("edge-qubits"), **OPTIONS)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "result"
            binding = run.save(result, root)
            with patch.object(low, "lobpcg", side_effect=AssertionError("must not solve")), \
                 patch.object(low, "index_coverage", side_effect=AssertionError("must not materialize")):
                reopened, evidence = run.reopen(root, expected_manifest_sha256=binding["sha256"], memory_bytes=2**29)
            self.assertEqual(evidence["status"], "returned_pairs_revalidated")
            self.assertEqual(evidence["spectral_coverage"], "unresolved")
            np.testing.assert_array_equal(reopened.states, result.states)
            np.testing.assert_array_equal(reopened.energies, result.energies)
            self.assertEqual(reopened.summary(), result.summary())
            with self.assertRaises(FileExistsError):
                run.save(result, root)

    def test_ordinary_load_preserves_real_and_complex_evidence_without_revalidation(self):
        from autotqft.realization import matrix_free
        for name, dtype in (("binary-cell", np.float64), ("square-fermion", np.complex128)):
            document = physical(name)
            result = low.solve_matrix_free(document, **OPTIONS)
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary) / "result"
                binding = run.save(result, root)
                before = {p.name: p.read_bytes() for p in root.iterdir()}
                with patch.object(matrix_free, "compile_hamiltonian", side_effect=AssertionError("No H compilation")), \
                     patch.object(low, "validate_pairs", side_effect=AssertionError("No repeated validation")), \
                     patch.object(low, "solve_matrix_free", side_effect=AssertionError("No solve")):
                    loaded, evidence = run.load_frame(root, expected_manifest_sha256=binding["sha256"], memory_bytes=2**29)
                self.assertIsNone(loaded.matrix)
                self.assertEqual(evidence["status"], "bound_producer_frame_loaded")
                self.assertEqual(loaded.summary(), result.summary())
                self.assertEqual(loaded.states.dtype, dtype)
                np.testing.assert_array_equal(loaded.states, result.states)
                np.testing.assert_array_equal(loaded.energies, result.energies)
                self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})
                with patch.object(low, "validate_pairs", wraps=low.validate_pairs) as validate:
                    run.reopen(root, expected_manifest_sha256=binding["sha256"], memory_bytes=2**29)
                validate.assert_called_once()

    def test_ordinary_load_rejects_bound_bad_array_metadata(self):
        result = low.solve_matrix_free(physical("binary-cell"), **OPTIONS)
        with tempfile.TemporaryDirectory() as temporary:
            for kind in ("float32", "complex64", "integer", "nonfinite", "shape", "energies"):
                with self.subTest(kind=kind):
                    root = Path(temporary) / kind
                    run.save(result, root)
                    states, energies = result.states.copy(), result.energies.copy()
                    if kind in {"float32", "complex64", "integer"}:
                        states = states.astype({"float32": np.float32, "complex64": np.complex64, "integer": np.int64}[kind])
                    elif kind == "nonfinite":
                        states[0, 0] = np.nan
                    elif kind == "shape":
                        states = states[:-1]
                    else:
                        energies[0] += 1
                    np.savez(root / "states.npz", energies=energies, states=states)
                    manifest = json.loads((root / "manifest.json").read_bytes())
                    raw = (root / "states.npz").read_bytes()
                    manifest["files"]["states.npz"] = {"sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)}
                    raw = json.dumps(manifest).encode()
                    (root / "manifest.json").write_bytes(raw)
                    with self.assertRaises(ValueError):
                        run.load_frame(root, expected_manifest_sha256=hashlib.sha256(raw).hexdigest(), memory_bytes=2**29)

    def test_missing_changed_unbound_and_unexpected_files_reject(self):
        result = low.solve_matrix_free(physical("binary-cell"), **OPTIONS)
        with tempfile.TemporaryDirectory() as temporary:
            for kind in ("missing", "changed", "unbound", "extra", "linked"):
                root = Path(temporary) / kind
                binding = run.save(result, root)
                expected = binding["sha256"]
                if kind == "missing":
                    (root / "states.npz").unlink()
                elif kind == "changed":
                    (root / "summary.json").write_text("{}\n")
                elif kind == "unbound":
                    expected = "0" * 64
                elif kind == "extra":
                    (root / "extra.json").write_text("{}\n")
                else:
                    (root / "states.npz").rename(Path(temporary) / "linked-states.npz")
                    (root / "states.npz").symlink_to(Path(temporary) / "linked-states.npz")
                for reader in (run.load_frame, run.reopen):
                    with self.subTest(kind=kind, reader=reader.__name__), self.assertRaises(ValueError):
                        reader(root, expected_manifest_sha256=expected, memory_bytes=2**29)

    def test_bound_wrong_basis_state_and_claim_are_rejected(self):
        result = low.solve_matrix_free(physical("edge-qubits"), **OPTIONS)
        with tempfile.TemporaryDirectory() as temporary:
            for kind in ("basis", "states", "coverage", "duplicate_physical_key"):
                root = Path(temporary) / kind
                run.save(result, root)
                summary = json.loads((root / "summary.json").read_bytes())
                if kind == "basis":
                    summary["basis"]["factors"].reverse()
                elif kind == "states":
                    broken = result.states.copy()
                    broken[:, 1] = broken[:, 0]
                    np.savez(root / "states.npz", energies=result.energies, states=broken)
                elif kind == "coverage":
                    summary["quality"]["coverage"] = "numerically_checked_lowest_prefix"
                else:
                    physical_path = root / "physical.json"
                    raw = physical_path.read_text()
                    physical_path.write_text(raw.replace('"instance":', '"instance": {}, "instance":', 1))
                (root / "summary.json").write_text(json.dumps(summary, allow_nan=False))
                manifest = json.loads((root / "manifest.json").read_bytes())
                for name in run.FILES:
                    raw = (root / name).read_bytes()
                    manifest["files"][name] = {"sha256": hashlib.sha256(raw).hexdigest(), "byte_count": len(raw)}
                raw = json.dumps(manifest).encode()
                (root / "manifest.json").write_bytes(raw)
                with self.subTest(kind=kind), self.assertRaises(ValueError):
                    run.reopen(root, expected_manifest_sha256=hashlib.sha256(raw).hexdigest(), memory_bytes=2**29)

    def test_failed_attempt_reopens_and_budget_refuses_before_arrays(self):
        result = low.solve_matrix_free(physical("square-fermion"), **{**OPTIONS, "max_iterations": 1})
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "result"
            binding = run.save(result, root)
            _, checked = run.reopen(root, expected_manifest_sha256=binding["sha256"], memory_bytes=2**29)
            self.assertEqual(checked["status"], "failed_attempt_reopened")
            self.assertEqual(checked["returned_count"], 0)
            with patch.object(np, "load", side_effect=AssertionError("must refuse first")):
                with self.assertRaises(low.dense_reference.ReferenceUnavailable):
                    run.reopen(root, expected_manifest_sha256=binding["sha256"], memory_bytes=1)


    def test_padded_archive_reopens_only_accepted_columns_and_preserves_working_diagnostics(self):
        result = low.solve_matrix_free(physical("edge-qubits"), **OPTIONS, block_padding=4)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "result"
            binding = run.save(result, root)
            with patch.object(low, "lobpcg", side_effect=AssertionError("must not solve")):
                reopened, checked = run.reopen(root, expected_manifest_sha256=binding["sha256"], memory_bytes=2**29)
            self.assertEqual(reopened.summary(), result.summary())
            self.assertEqual(reopened.states.shape[1], result.window["requested_count"])
            self.assertEqual(checked["spectral_coverage"], "unresolved")
            self.assertEqual(reopened.window["block_padding"], 4)
            self.assertTrue(all(a["returned_working_count"] == a["requested_count"] + 4
                                for a in reopened.attempts))



if __name__ == "__main__":
    unittest.main()
