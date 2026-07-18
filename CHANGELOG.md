# Changelog

## 1.0.0 (2026-07-18)

Stage 1 — core:
- Assertion library: assert_state_equal (fidelity), assert_distribution_close
  (total variation), assert_entangled / assert_separable (reduced-state purity).
- Aer-backed run_statevector / run_counts helpers.
- Native pytest plugin: quantum_test marker, --qc-shots / --qc-seed options,
  qc_shots / qc_seed fixtures.
- Golden benchmarks: Bell, GHZ, VQE ground state vs exact diagonalization.
- Bug-catching demo (missing entangling gate).

Stage 2 — cross-framework:
- from_qasm: OpenQASM 3-first parsing with OpenQASM 2 fallback.
- to_qiskit: normalizes Qiskit / QASM strings / Cirq circuits; PennyLane via
  QASM export. Cirq and PennyLane verified end-to-end in the test suite.

Stage 3 — statistics and hardware:
- assert_distribution_fits: chi-square goodness-of-fit with real p-values.
- holm_bonferroni: family-wise error control across statistical suites.
- hardware module: run_counts_on_hardware (IBM Quantum Runtime, opt-in),
  assert_hardware_distribution_close (NISQ-realistic tolerance),
  @pytest.mark.hardware auto-skipped without --qc-hardware.

Stage 4 — extensibility:
- registry: register_assertion / register_backend decorators plus
  qcoherence.assertions / qcoherence.backends entry-point groups so external
  packages can extend qcoherence by simply being installed.
- Qiskit Ecosystem submission draft (ECOSYSTEM_SUBMISSION.md).

## 0.1.0 (2026-07-18)

Initial Stage 1 release.
