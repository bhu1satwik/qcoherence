"""Golden benchmark #2: the 3-qubit GHZ state.

|GHZ> = (|000> + |111>) / sqrt(2)
Extends the Bell benchmark to a 3-body entangled state -- catches bugs that
only show up when entanglement spans more than 2 qubits (e.g. wiring the
second CNOT to the wrong control qubit).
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


def ghz_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(3)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(1, 2)
    return qc


@pytest.mark.quantum_test
def test_ghz_state_is_exact():
    expected_vec = np.zeros(8)
    expected_vec[0b000] = 1 / np.sqrt(2)
    expected_vec[0b111] = 1 / np.sqrt(2)
    expected = Statevector(expected_vec)
    actual = run_statevector(ghz_circuit())
    assert_state_equal(actual, expected)


@pytest.mark.quantum_test
def test_ghz_all_qubits_entangled():
    state = run_statevector(ghz_circuit())
    for q in (0, 1, 2):
        assert_entangled(state, qubits=[q])


@pytest.mark.quantum_test
def test_ghz_measurement_distribution(qc_shots, qc_seed):
    counts = run_counts(ghz_circuit(), shots=qc_shots, seed=qc_seed)
    assert_distribution_close(counts, {"000": 0.5, "111": 0.5}, shots=qc_shots, tol=0.05)
