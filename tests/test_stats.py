"""Stage 3 tests: chi-square fit assertion + Holm-Bonferroni correction."""
import pytest

from qcoherence import (
    assert_distribution_fits,
    chi_square_pvalue,
    holm_bonferroni,
    run_counts,
)
from tests.golden.test_bell import bell_circuit


@pytest.mark.quantum_test
def test_bell_counts_fit_expected_distribution(qc_shots, qc_seed):
    counts = run_counts(bell_circuit(), shots=qc_shots, seed=qc_seed)
    p = assert_distribution_fits(counts, {"00": 0.5, "11": 0.5}, alpha=0.001)
    assert 0.0 <= p <= 1.0


def test_fit_rejects_wrong_distribution():
    # 4096 shots that are clearly 75/25, tested against 50/50: must fail.
    counts = {"00": 3072, "11": 1024}
    with pytest.raises(AssertionError, match="chi-square"):
        assert_distribution_fits(counts, {"00": 0.5, "11": 0.5}, alpha=0.01)


def test_impossible_outcome_is_pvalue_zero():
    counts = {"00": 4000, "01": 96}  # "01" impossible for a Bell state
    assert chi_square_pvalue(counts, {"00": 0.5, "11": 0.5}) == 0.0


def test_holm_bonferroni_controls_family_error():
    # One clearly-significant p among harmless ones: only it gets rejected.
    pvalues = [0.0001, 0.20, 0.90, 0.04]
    rejected = holm_bonferroni(pvalues, alpha=0.05)
    assert rejected == [True, False, False, False]


def test_holm_bonferroni_empty():
    assert holm_bonferroni([]) == []
