"""Golden benchmark #3: a small VQE ground-state search.

Uses a 2-qubit effective Hamiltonian in the style of the classic
parity-mapped, 2-qubit-reduced H2 molecule Hamiltonian from the Qiskit VQE
tutorials. The point of this benchmark is NOT to claim exact experimental
chemical accuracy -- it's to prove qcoherence can verify a realistic
*hybrid classical-quantum optimization loop*, the pattern nearly all
near-term quantum algorithms use. Ground truth is computed in-test via exact
numpy diagonalization, so correctness here depends only on linear algebra,
not on any external claim.
"""
import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp
from scipy.optimize import minimize

from qcoherence import run_statevector

# Effective 2-qubit Hamiltonian (parity-mapped H2, style of Qiskit's VQE tutorial).
H2_HAMILTONIAN = SparsePauliOp.from_list(
    [
        ("II", -1.052373245772859),
        ("ZI", 0.39793742484318045),
        ("IZ", -0.39793742484318045),
        ("ZZ", -0.01128010425623538),
        ("XX", 0.18093119978423156),
    ]
)


def exact_ground_energy() -> float:
    """Ground truth via direct diagonalization -- no VQE involved."""
    matrix = H2_HAMILTONIAN.to_matrix()
    eigenvalues = np.linalg.eigvalsh(matrix)
    return float(eigenvalues[0])


def ansatz(theta: float, phi: float) -> QuantumCircuit:
    """Minimal hardware-efficient ansatz: two single-qubit rotations + entangler."""
    qc = QuantumCircuit(2)
    qc.ry(theta, 0)
    qc.ry(phi, 1)
    qc.cx(0, 1)
    return qc


def expectation(params: np.ndarray) -> float:
    theta, phi = params
    state = run_statevector(ansatz(theta, phi))
    return float(state.expectation_value(H2_HAMILTONIAN).real)


@pytest.mark.quantum_test
def test_vqe_converges_to_exact_ground_energy():
    target = exact_ground_energy()

    result = minimize(
        expectation,
        x0=np.array([0.1, 0.1]),
        method="COBYLA",
        options={"maxiter": 500, "tol": 1e-8},
    )

    found_energy = result.fun
    assert abs(found_energy - target) < 1e-2, (
        f"VQE did not converge to the exact ground energy: "
        f"found={found_energy:.6f}, exact={target:.6f}, "
        f"diff={abs(found_energy - target):.6f} (tol=1e-2)"
    )
