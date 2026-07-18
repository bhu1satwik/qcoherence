"""Stage 2 tests: cross-framework ingestion via OpenQASM."""
import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from qcoherence import assert_state_equal, assert_entangled, run_statevector
from qcoherence.interop import from_qasm, to_qiskit

BELL_EXPECTED = Statevector(np.array([1, 0, 0, 1]) / np.sqrt(2))

BELL_QASM3 = """
OPENQASM 3.0;
include "stdgates.inc";
qubit[2] q;
h q[0];
cx q[0], q[1];
"""

BELL_QASM2 = """
OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
h q[0];
cx q[0],q[1];
"""


@pytest.mark.quantum_test
def test_qasm3_bell_roundtrip():
    qc = from_qasm(BELL_QASM3)
    state = run_statevector(qc)
    assert_state_equal(state, BELL_EXPECTED)
    assert_entangled(state, qubits=[0])


@pytest.mark.quantum_test
def test_qasm2_bell_roundtrip():
    qc = from_qasm(BELL_QASM2)
    state = run_statevector(qc)
    assert_state_equal(state, BELL_EXPECTED)


def test_to_qiskit_passthrough():
    qc = QuantumCircuit(1)
    qc.x(0)
    assert to_qiskit(qc) is qc


def test_to_qiskit_rejects_garbage():
    with pytest.raises(TypeError, match="Unsupported circuit type"):
        to_qiskit(12345)


def test_from_qasm_rejects_garbage():
    with pytest.raises(ValueError, match="Could not parse"):
        from_qasm("this is not qasm at all")


@pytest.mark.quantum_test
def test_cirq_bell_circuit_converts():
    """End-to-end: a circuit built in Cirq, verified by qcoherence assertions."""
    cirq = pytest.importorskip("cirq")
    q0, q1 = cirq.LineQubit.range(2)
    cirq_circuit = cirq.Circuit([cirq.H(q0), cirq.CNOT(q0, q1)])
    qc = to_qiskit(cirq_circuit)
    state = run_statevector(qc)
    assert_state_equal(state, BELL_EXPECTED)
    assert_entangled(state, qubits=[0])


@pytest.mark.quantum_test
def test_pennylane_bell_via_qasm():
    """End-to-end: a circuit built in PennyLane, exported to QASM, verified."""
    qml = pytest.importorskip("pennylane")

    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def bell():
        qml.Hadamard(wires=0)
        qml.CNOT(wires=[0, 1])
        return qml.state()

    # PennyLane's interchange path: export the tape to OpenQASM.
    qasm_text = qml.workflow.construct_tape(bell)().to_openqasm(measure_all=False)
    qc = to_qiskit(qasm_text)
    state = run_statevector(qc)
    assert_state_equal(state, BELL_EXPECTED)
