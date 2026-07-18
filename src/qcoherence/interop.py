"""Cross-framework circuit ingestion.

The moat play: every existing quantum testing tool is Qiskit-only.
qcoherence accepts circuits from any framework that can speak OpenQASM --
which in practice means Qiskit, Cirq, and PennyLane -- and normalizes them
to a Qiskit QuantumCircuit so the whole assertion library works unchanged.

Design choice: OpenQASM (2 and 3) is the interchange format, not
framework-specific object conversion. This keeps qcoherence's core free of
hard dependencies on Cirq/PennyLane: they are optional extras, imported
lazily only when a user actually hands us one of their circuit objects.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from qiskit import QuantumCircuit
from qiskit import qasm2 as _qasm2
from qiskit import qasm3 as _qasm3


def from_qasm(source: str | Path) -> QuantumCircuit:
    """Load a circuit from an OpenQASM 2 or 3 string or file path.

    Tries OpenQASM 3 first (the modern standard), then falls back to
    OpenQASM 2 (what Cirq and many older tools emit). Raises ValueError
    with both parse errors if neither works.
    """
    if isinstance(source, Path) or (isinstance(source, str) and "\n" not in source and source.endswith(".qasm")):
        text = Path(source).read_text()
    else:
        text = str(source)

    errors = []
    try:
        return _qasm3.loads(text)
    except Exception as exc:  # noqa: BLE001 - collect and re-raise below
        errors.append(f"OpenQASM 3 parse failed: {exc}")
    try:
        return _qasm2.loads(text)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"OpenQASM 2 parse failed: {exc}")
    raise ValueError(
        "Could not parse source as OpenQASM 3 or OpenQASM 2:\n  " + "\n  ".join(errors)
    )


def to_qiskit(circuit: Any) -> QuantumCircuit:
    """Normalize a circuit from any supported framework to a Qiskit QuantumCircuit.

    Supported inputs:
      - qiskit.QuantumCircuit (returned as-is)
      - str / pathlib.Path containing OpenQASM 2/3
      - cirq.Circuit (requires the optional `cirq-core` extra)
      - a PennyLane QNode/tape is NOT converted directly -- export it with
        PennyLane's `qml.to_openqasm` (or equivalent) and pass the QASM string.
        (PennyLane's own docs recommend QASM as the interchange path.)
    """
    if isinstance(circuit, QuantumCircuit):
        return circuit

    if isinstance(circuit, (str, Path)):
        return from_qasm(circuit)

    # Lazy Cirq support: only import if the object actually looks like a cirq.Circuit.
    cls = type(circuit)
    qualified = f"{cls.__module__}.{cls.__name__}"
    if qualified.startswith("cirq"):
        try:
            import cirq  # noqa: F401  (optional dependency)
            from cirq import qasm as _cirq_qasm  # noqa: F401
        except ImportError as exc:
            raise ImportError(
                "Received a Cirq circuit but cirq is not installed in this "
                "environment. Install with: pip install qcoherence[cirq]"
            ) from exc
        qasm_text = circuit.to_qasm()
        return from_qasm(qasm_text)

    raise TypeError(
        f"Unsupported circuit type {qualified}. Pass a qiskit QuantumCircuit, "
        "an OpenQASM 2/3 string/file, or a cirq.Circuit. For PennyLane, "
        "export to OpenQASM first and pass the string."
    )
