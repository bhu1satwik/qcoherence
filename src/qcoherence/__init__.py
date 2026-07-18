"""qcoherence: a native pytest plugin for testing and verifying quantum circuits.

Core idea: quantum programs can't be debugged with print statements because
observing a state collapses it. qcoherence gives you real pytest assertions
(state fidelity, measurement-distribution matching, entanglement checks,
chi-square goodness-of-fit) that run on Qiskit Aer -- and, opt-in, on real
IBM Quantum hardware -- so you can write normal `def test_x():` functions
instead of inheriting from a custom test-runner class.

Cross-framework: accepts circuits from Qiskit, OpenQASM 2/3 strings/files,
Cirq, and (via QASM export) PennyLane. Extensible: register custom
assertions and backends via qcoherence.registry.
"""

from .assertions import (
    assert_state_equal,
    assert_distribution_close,
    assert_entangled,
    assert_separable,
)
from .backends import run_statevector, run_counts
from .interop import from_qasm, to_qiskit
from .stats import assert_distribution_fits, chi_square_pvalue, holm_bonferroni

__version__ = "1.0.0"

__all__ = [
    "assert_state_equal",
    "assert_distribution_close",
    "assert_entangled",
    "assert_separable",
    "assert_distribution_fits",
    "chi_square_pvalue",
    "holm_bonferroni",
    "run_statevector",
    "run_counts",
    "from_qasm",
    "to_qiskit",
    "__version__",
]
