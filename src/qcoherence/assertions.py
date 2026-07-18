"""The actual assertion library.

Every function here raises a plain AssertionError with a message that shows
expected vs. actual, so pytest's normal failure output "just works" --
no custom reporter needed. This is deliberately built on top of
qiskit.quantum_info, which already implements the correct math (fidelity,
partial trace, purity); this module's job is turning that math into
test-friendly assertions with sane tolerances and readable failures.
"""
from __future__ import annotations

import math
from typing import Mapping

from qiskit.quantum_info import Statevector, partial_trace, state_fidelity


def assert_state_equal(
    actual: Statevector,
    expected: Statevector,
    *,
    tol: float = 1e-6,
    msg: str | None = None,
) -> None:
    """Assert two quantum states are the same up to global phase.

    Uses state fidelity (F=1 means identical states) rather than raw
    amplitude comparison, because global phase is physically unobservable
    and naive `==` comparison would produce false failures.
    """
    fidelity = state_fidelity(actual, expected, validate=False)
    if fidelity < 1 - tol:
        raise AssertionError(
            msg
            or (
                f"States are not equal: fidelity={fidelity:.6f} "
                f"(expected >= {1 - tol:.6f})\n"
                f"  actual:   {actual}\n"
                f"  expected: {expected}"
            )
        )


def assert_distribution_close(
    actual_counts: Mapping[str, int],
    expected_probs: Mapping[str, float],
    *,
    shots: int | None = None,
    tol: float = 0.05,
    msg: str | None = None,
) -> None:
    """Assert a measured counts dict matches an expected probability distribution.

    Compares using total variation distance (half the L1 distance between the
    two distributions), which is bounded in [0, 1] and easy to reason about:
    tol=0.05 means "at most 5% of probability mass is misplaced." This is the
    right kind of check for real, shot-based results, where exact equality
    is never expected due to sampling noise.
    """
    total = shots if shots is not None else sum(actual_counts.values())
    if total == 0:
        raise AssertionError(msg or "No shots recorded in actual_counts.")

    all_keys = set(actual_counts) | set(expected_probs)
    tv_distance = 0.0
    for key in all_keys:
        actual_p = actual_counts.get(key, 0) / total
        expected_p = expected_probs.get(key, 0.0)
        tv_distance += abs(actual_p - expected_p)
    tv_distance /= 2

    if tv_distance > tol:
        raise AssertionError(
            msg
            or (
                f"Measured distribution deviates from expected: "
                f"total_variation_distance={tv_distance:.4f} (tol={tol})\n"
                f"  actual counts:    {dict(actual_counts)}\n"
                f"  expected probs:   {dict(expected_probs)}"
            )
        )


def _reduced_purity(state: Statevector, qubits: list[int]) -> float:
    n = state.num_qubits
    trace_out = [q for q in range(n) if q not in qubits]
    reduced = partial_trace(state, trace_out)
    return float((reduced.data @ reduced.data).trace().real)


def assert_entangled(
    state: Statevector,
    qubits: list[int],
    *,
    tol: float = 1e-6,
    msg: str | None = None,
) -> None:
    """Assert the given qubits are entangled with the rest of the system.

    For a pure global state, the reduced density matrix of a subsystem has
    purity < 1 iff that subsystem is entangled with the remainder. This is
    the standard, textbook-correct bipartite entanglement witness for pure
    states -- exactly the case you're in when testing an ideal (noiseless)
    circuit's statevector.
    """
    purity = _reduced_purity(state, qubits)
    if purity > 1 - tol:
        raise AssertionError(
            msg
            or (
                f"Qubits {qubits} are NOT entangled with the rest of the "
                f"system: reduced-state purity={purity:.6f} "
                f"(expected < {1 - tol:.6f} for entanglement)"
            )
        )


def assert_separable(
    state: Statevector,
    qubits: list[int],
    *,
    tol: float = 1e-6,
    msg: str | None = None,
) -> None:
    """Assert the given qubits are NOT entangled with the rest of the system
    (the complement of assert_entangled -- useful for catching circuits that
    accidentally introduce entanglement, e.g. a stray CNOT).
    """
    purity = _reduced_purity(state, qubits)
    if purity < 1 - tol:
        raise AssertionError(
            msg
            or (
                f"Qubits {qubits} ARE entangled with the rest of the system "
                f"(unexpectedly): reduced-state purity={purity:.6f} "
                f"(expected >= {1 - tol:.6f} for separability)"
            )
        )
