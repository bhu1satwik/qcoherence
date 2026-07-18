"""qcoherence: a native pytest plugin for testing and verifying quantum circuits.

Core idea: quantum programs can't be debugged with print statements because
observing a state collapses it. qcoherence gives you real pytest assertions
(state fidelity, measurement-distribution matching, entanglement checks)
that run on Qiskit Aer, so you can write normal `def test_x():` functions
instead of inheriting from a custom test-runner class.
"""

from .assertions import (
    assert_state_equal,
    assert_distribution_close,
    assert_entangled,
    assert_separable,
)
from .backends import run_statevector, run_counts

__version__ = "0.1.0"

__all__ = [
    "assert_state_equal",
    "assert_distribution_close",
    "assert_entangled",
    "assert_separable",
    "run_statevector",
    "run_counts",
    "__version__",
]
