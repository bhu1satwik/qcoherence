"""Backend execution helpers built on Qiskit Aer.

Kept deliberately thin: this module's only job is turning a QuantumCircuit
into either an exact Statevector (for ideal-state assertions) or a shot-based
counts dictionary (for realistic, noisy/measurement-based assertions).
Real-hardware execution (IBM Quantum Runtime) plugs in here later without
changing the assertion API.
"""
from __future__ import annotations

from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator


def run_statevector(circuit: QuantumCircuit) -> Statevector:
    """Return the exact statevector of a circuit (no measurements allowed).

    Use this for verifying what a circuit *should* produce in the ideal,
    noiseless case -- the baseline every other assertion is checked against.
    """
    if circuit.num_clbits > 0 or any(instr.operation.name == "measure" for instr in circuit.data):
        # Statevector.from_instruction ignores measurements incorrectly if present;
        # strip them so callers can pass the same circuit they'll later measure.
        circuit = circuit.remove_final_measurements(inplace=False)
    return Statevector.from_instruction(circuit)


def run_counts(circuit: QuantumCircuit, shots: int = 4096, seed: int | None = 7) -> dict:
    """Execute a circuit on Aer and return a measurement counts dictionary.

    Use this for assertions that need to reflect real sampling noise --
    e.g. verifying a distribution is close to expected rather than
    bit-for-bit exact.
    """
    if not any(instr.operation.name == "measure" for instr in circuit.data):
        circuit = circuit.copy()
        circuit.measure_all()

    backend = AerSimulator(seed_simulator=seed)
    compiled = transpile(circuit, backend)
    job = backend.run(compiled, shots=shots)
    return job.result().get_counts()
