"""Golden benchmark #1: the Bell state.

|Phi+> = (|00> + |11>) / sqrt(2)
The simplest nontrivial entangled state -- if a testing framework can't
correctly verify this, nothing else it checks can be trusted either.
"""
import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from qcoherence import (
    assert_state_equal,
    assert_distribution_close,
    assert_entangled,
    run_statevector,
    run_counts,
)


def bell_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    return qc


@pytest.mark.quantum_test
def test_bell_state_is_exact():
    expected = Statevector(np.array([1, 0, 0, 1]) / np.sqrt(2))
    actual = run_statevector(bell_circuit())
    assert_state_equal(actual, expected)


@pytest.mark.quantum_test
def test_bell_qubits_are_entangled():
    state = run_statevector(bell_circuit())
    assert_entangled(state, qubits=[0])


@pytest.mark.quantum_test
def test_bell_measurement_distribution(qc_shots, qc_seed):
    counts = run_counts(bell_circuit(), shots=qc_shots, seed=qc_seed)
    assert_distribution_close(counts, {"00": 0.5, "11": 0.5}, shots=qc_shots, tol=0.05)
