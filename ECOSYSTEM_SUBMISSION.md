# Draft: Qiskit Ecosystem submission for qcoherence

(Submit at: https://github.com/Qiskit/ecosystem — follow their current
submission issue template. This file is the draft text; delete from repo
before publishing if preferred.)

**Project name:** qcoherence

**One-line description:** A native pytest plugin for testing and verifying
quantum circuits, with cross-framework ingestion (OpenQASM/Cirq/PennyLane)
and opt-in real-hardware validation.

**Longer description:** qcoherence closes the gap between quantum software
testing research (Muskit, QuCAT, QuCheck, QUTest) and day-to-day developer
practice: instead of subclassing a bespoke test runner, developers write
ordinary pytest functions using assertions built on qiskit.quantum_info
(state fidelity, entanglement witnesses via reduced-state purity,
total-variation and chi-square distribution checks with Holm-Bonferroni
family-wise correction). Circuits from Cirq and PennyLane are ingested via
OpenQASM. An opt-in `--qc-hardware` mode re-runs golden benchmarks on real
IBM Quantum devices with NISQ-realistic tolerances.

**Categories:** Developer tools / Testing

**License:** MIT
