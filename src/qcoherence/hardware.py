"""Opt-in real-hardware validation via IBM Quantum Runtime.

None of the prior academic testing tools validate against real hardware --
they stop at simulators. This module lets any qcoherence test suite re-run
its golden benchmarks on an actual IBM Quantum device (free tier works) and
check whether results still hold under real noise.

Deliberately opt-in and cleanly degradable:
  - requires the optional `qiskit-ibm-runtime` extra
  - requires an IBM Quantum API token (env var QISKIT_IBM_TOKEN or saved account)
  - tests using it should be marked with @pytest.mark.hardware so CI can
    skip them by default (`pytest -m "not hardware"`)

Noise-aware by design: hardware assertions use looser tolerances than
simulator assertions, because a perfect-fidelity expectation on NISQ
hardware would fail every time and teach users to ignore failures.
"""
from __future__ import annotations

from typing import Mapping

from qiskit import QuantumCircuit, transpile


def run_counts_on_hardware(
    circuit: QuantumCircuit,
    *,
    backend_name: str | None = None,
    shots: int = 4096,
) -> dict:
    """Execute a circuit on real IBM Quantum hardware and return counts.

    If backend_name is None, picks the least-busy operational backend.
    Raises ImportError with install instructions if qiskit-ibm-runtime is
    missing, and a clear RuntimeError if no account/token is configured.
    """
    try:
        from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
    except ImportError as exc:
        raise ImportError(
            "Real-hardware validation requires qiskit-ibm-runtime. "
            "Install with: pip install qcoherence[hardware]"
        ) from exc

    try:
        service = QiskitRuntimeService()
    except Exception as exc:  # noqa: BLE001 - surface a friendly message
        raise RuntimeError(
            "No IBM Quantum account configured. Create a free account at "
            "https://quantum.ibm.com, then save your token once with:\n"
            "  QiskitRuntimeService.save_account(channel='ibm_quantum_platform', token='...')\n"
            "or set the QISKIT_IBM_TOKEN environment variable."
        ) from exc

    backend = (
        service.backend(backend_name)
        if backend_name
        else service.least_busy(operational=True, simulator=False)
    )

    measured = circuit
    if not any(instr.operation.name == "measure" for instr in circuit.data):
        measured = circuit.copy()
        measured.measure_all()

    compiled = transpile(measured, backend)
    sampler = SamplerV2(mode=backend)
    job = sampler.run([compiled], shots=shots)
    result = job.result()[0]
    # SamplerV2 returns per-register data; take the first classical register.
    databin = result.data
    register = next(iter(databin.__dict__.values()))
    return register.get_counts()


def assert_hardware_distribution_close(
    counts: Mapping[str, int],
    expected_probs: Mapping[str, float],
    *,
    tol: float = 0.15,
    msg: str | None = None,
) -> None:
    """Distribution assertion with a hardware-realistic default tolerance.

    Same total-variation-distance check as assert_distribution_close, but
    the default tol (0.15) reflects realistic NISQ noise floors, so a
    passing test means 'the circuit is doing the right thing on real
    hardware within expected noise', not 'the hardware is noiseless'.
    """
    from .assertions import assert_distribution_close

    assert_distribution_close(counts, expected_probs, tol=tol, msg=msg)
