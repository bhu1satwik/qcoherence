"""Stage 3: hardware-mode wiring tests.

These verify the *plumbing* (marker-based skipping, graceful degradation
without credentials) -- the actual on-device run needs an IBM Quantum
account and is exercised by test_bell_on_real_hardware when the user
passes --qc-hardware.
"""
import numpy as np
import pytest

from qcoherence.hardware import assert_hardware_distribution_close
from tests.golden.test_bell import bell_circuit


def test_hardware_assertion_uses_loose_tolerance():
    # 12% deviation: fails the simulator default (tol=0.05), passes hardware default (0.15).
    noisy_counts = {"00": 1900, "11": 1700, "01": 250, "10": 246}
    assert_hardware_distribution_close(noisy_counts, {"00": 0.5, "11": 0.5})


def test_hardware_assertion_still_catches_real_failures():
    garbage_counts = {"00": 1000, "01": 1000, "10": 1000, "11": 1096}
    with pytest.raises(AssertionError):
        assert_hardware_distribution_close(garbage_counts, {"00": 0.5, "11": 0.5})


@pytest.mark.hardware
@pytest.mark.quantum_test
def test_bell_on_real_hardware(qc_shots):
    """The real thing: only runs with --qc-hardware + an IBM Quantum account."""
    from qcoherence.hardware import run_counts_on_hardware

    counts = run_counts_on_hardware(bell_circuit(), shots=qc_shots)
    assert_hardware_distribution_close(counts, {"00": 0.5, "11": 0.5})
