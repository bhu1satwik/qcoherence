"""THE core demo: proving qcoherence catches a bug that print-statement
debugging cannot.

The bug: a developer means to write a Bell-state preparation circuit but
forgets the CNOT. The resulting circuit is a *product state*
(H|0> tensor |0>), not an entangled Bell state -- a classic, easy-to-miss
quantum bug, because printing the statevector alone doesn't tell you
whether a state is entangled; you have to actually compute it.
"""
import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from qcoherence import assert_state_equal, assert_entangled, run_statevector


def intended_bell_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)  # <-- the entangling gate
    return qc


def buggy_bell_circuit() -> QuantumCircuit:
    """Missing cx(0, 1): produces a separable product state, not a Bell state."""
    qc = QuantumCircuit(2)
    qc.h(0)
    # BUG: forgot qc.cx(0, 1)
    return qc


def test_naive_inspection_does_not_catch_the_bug():
    """This is what 'debugging with print statements' looks like -- and why
    it fails to catch the bug. Both statevectors look 'reasonable' printed
    out; nothing here flags that one of them is wrong.
    """
    state = run_statevector(buggy_bell_circuit())
    printed = str(np.round(state.data, 3))
    # The bug is invisible from casual inspection: it's a valid, normalized
    # quantum state. Only a correctness check against the *intended* state
    # (or an entanglement check) reveals the problem.
    assert printed is not None  # "looks fine" -- this is the trap.


def test_qcoherence_catches_the_missing_entangling_gate():
    """qcoherence catches it immediately via assert_entangled."""
    buggy_state = run_statevector(buggy_bell_circuit())

    with pytest.raises(AssertionError, match="NOT entangled"):
        assert_entangled(buggy_state, qubits=[0])


def test_qcoherence_catches_the_state_mismatch():
    """And independently, via assert_state_equal against the intended state."""
    expected = Statevector(np.array([1, 0, 0, 1]) / np.sqrt(2))
    buggy_state = run_statevector(buggy_bell_circuit())

    with pytest.raises(AssertionError, match="States are not equal"):
        assert_state_equal(buggy_state, expected)


def test_qcoherence_passes_on_the_fixed_circuit():
    """Fix the bug (add the cx), and both checks pass -- proving qcoherence
    isn't just failing everything, it correctly discriminates right from wrong.
    """
    expected = Statevector(np.array([1, 0, 0, 1]) / np.sqrt(2))
    fixed_state = run_statevector(intended_bell_circuit())

    assert_state_equal(fixed_state, expected)
    assert_entangled(fixed_state, qubits=[0])
