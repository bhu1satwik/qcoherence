# qcoherence

A native **pytest plugin** for testing and verifying quantum circuits, built on Qiskit Aer.

## Why this exists

Only **31% of quantum developers use any quantum-specific testing tooling** — most still debug with print statements and circuit visualizations, because observing a quantum state collapses it, so classical debugging habits don't transfer. Several academic tools have tried to close this gap (Muskit, QuCAT, Quito, MorphQ, QuCheck, QUTest), but every one of them requires writing tests as custom classes that inherit from a project-specific base runner — none of them plug into plain `pytest`.

`qcoherence` is different: install it, and you get real assertions (`assert_state_equal`, `assert_distribution_close`, `assert_entangled`, `assert_separable`) usable in a normal `def test_x():` function. No base class, no custom runner — just `pytest`.

## Install

```bash
pip install -e .
```

## Quickstart

```python
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qcoherence import assert_state_equal, assert_entangled, run_statevector

def bell_circuit():
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    return qc

def test_bell_state():
    expected = Statevector(np.array([1, 0, 0, 1]) / np.sqrt(2))
    actual = run_statevector(bell_circuit())
    assert_state_equal(actual, expected)
    assert_entangled(actual, qubits=[0])
```

Run it like any other test suite: `pytest`.

## What's proven, not just claimed

`tests/test_bug_demo.py` demonstrates the actual value proposition: a Bell-state
circuit missing its entangling gate is a bug that looks completely fine under
naive inspection (it's a valid, normalized quantum state) but is caught
immediately by `assert_entangled` and `assert_state_equal`. Run it:

```bash
pytest tests/test_bug_demo.py -v
```

## Golden benchmarks

`tests/golden/` contains three verified reference circuits used as both
examples and a regression suite:

- **Bell state** — the minimal entangled state.
- **GHZ state** — 3-qubit entanglement, catches multi-qubit wiring bugs.
- **VQE ground-state search** — a small hybrid classical-quantum optimization
  loop (the pattern most near-term quantum algorithms use), checked against
  an exact `numpy` diagonalization computed in-test.

## Assertion API

| Function | Checks |
|---|---|
| `assert_state_equal(actual, expected, tol=1e-6)` | State fidelity ≈ 1 (equal up to global phase) |
| `assert_distribution_close(counts, expected_probs, tol=0.05)` | Total variation distance between measured and expected distributions |
| `assert_entangled(state, qubits)` | Reduced-state purity < 1 for the given qubits |
| `assert_separable(state, qubits)` | Reduced-state purity ≈ 1 for the given qubits |

## pytest integration

- `pytest -m quantum_test` — run only qcoherence-marked tests.
- `--qc-shots N` — set default shot count for distribution assertions (default 4096).
- `--qc-seed N` — set Aer simulator seed for reproducible runs (default 7).

## Roadmap

- Cross-framework circuit ingestion via OpenQASM 3 (Cirq, PennyLane).
- Real-hardware validation mode against IBM Quantum Runtime.
- Statistical multiple-testing correction for property-based test suites.
- Plugin architecture for custom assertions and backends.

## Prior art

This project builds on ideas published in the quantum software testing
research literature, particularly Muskit (mutation testing), QuCAT
(combinatorial testing), Quito (coverage-guided generation), MorphQ
(metamorphic testing), QuCheck (property-based testing), and QUTest
(native assertion testing). Its contribution is a native pytest integration
layer, not a new testing paradigm.

## License

MIT
