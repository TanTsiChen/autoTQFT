"""Small-torus exact diagonalization for numerical Testset 1. Run from the repo root."""

from pathlib import Path

import numpy as np

from autotqft.lattice import interpret, load
from autotqft.lattice.physical_conditions import resolve_charges
from autotqft.numerical import mes, modular
from autotqft.numerical.hamiltonian import Hamiltonian


INPUTS = Path("harness/benchmarks/numerical/set-1")


def diagonalize(case, shape=None):
    """Apply the physical conditions before constructing the small dense matrix."""
    document = load(INPUTS / case["model"])
    if shape is not None:
        document["instance"]["shape"] = shape
    model = interpret(document)
    H = Hamiltonian(model)
    charges = resolve_charges(model, load(INPUTS / case["physical_conditions"]))
    action = H.action() if charges is None else H.sector(**charges)[0]
    n = action.shape[0]
    if n > 512:
        raise ValueError("This dense example is limited to matrices of size 512 or smaller.")
    matrix = action @ np.eye(n, dtype=action.dtype)
    np.testing.assert_allclose(matrix, matrix.conj().T, rtol=0, atol=1e-12)
    energies, states = np.linalg.eigh(matrix)
    return H, energies, states


def local_z(H, states):
    """Range of the first spin's Z expectation in an unrestricted spin subspace."""
    # In the toric code and both Ising inputs, o1 is the Pauli Z operator.
    z = np.asarray(H.model.spaces[H.model.assignment[0]].matrix("o1"), dtype=np.float64)
    projected = states.conj().T @ (z @ states.reshape(2, -1)).reshape(states.shape)
    return np.linalg.eigvalsh(projected)[[0, -1]]


def toric_code_s(H, ground):
    """Find a basis of minimally entangled states for each of three torus cuts."""
    geometry = H.model.geometry
    bases = []
    # The cycles along the cuts are (1, 0), (0, 1) and (1, 1).
    for normal in [(0, -1), (1, 0), (1, -1)]:
        band = geometry.torus_band(normal)
        region = H.basis.indices([geometry.factors[i] for i in band["factor_indices"]])
        search = mes.minimize_entropy(ground, H.basis, region=region, starts=32, seed=0)
        # Independent starts can reach the same state up to phase.
        keep = []
        for i, trial in enumerate(search["attempts"]):
            if trial["optimizer_success"] and all(
                abs(search["overlap"][i, j]) < 1 - 1e-7 for j in keep
            ):
                keep.append(i)
        if len(keep) != 4:
            raise RuntimeError(f"Found {len(keep)} distinct minima for cut {normal}.")
        basis = search["frame"] @ search["coordinates"][:, keep]
        np.testing.assert_allclose(basis.conj().T @ basis, np.eye(4), rtol=0, atol=1e-6)
        bases.append(basis)

    a, b, c = bases
    return modular.s_from_three_cuts(b.conj().T @ a, b.conj().T @ c, c.conj().T @ a)["S"]


def main():
    print("Testset 1    cells   dim    First five energies relative to the ground state")
    for case in load(INPUTS / "cases.json"):
        name = case["case"]
        # Change the honeycomb torus once, keeping the filling fixed.
        shapes = [None, [2, 3]] if name == "case-102" else [None]
        for shape in shapes:
            H, energies, states = diagonalize(case, shape)
            x, y = H.model.geometry.shape
            levels = " ".join(f"{e:.7f}" for e in energies[:5] - energies[0])
            print(f"{name}     {x}x{y}     {len(energies):3d}    {levels}")
            if name == "case-101":
                toric, ground = H, states[:, :4]
            if name == "case-105":
                ising_range = local_z(H, states[:, :2])

    print("\nRange of the local Z expectation")
    ranges = [("Toric code", local_z(toric, ground)), ("Ising ferromagnet", ising_range)]
    for label, (low, high) in ranges:
        print(f"{label:18s} [{low:z.7f}, {high:z.7f}]")
    print("\nToric code modular S")
    print(np.round(np.real_if_close(toric_code_s(toric, ground), tol=1e-7), 6))


if __name__ == "__main__":
    main()
