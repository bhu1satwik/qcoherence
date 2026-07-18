"""Statistical rigor for suite-level quantum testing.

Problem this solves: quantum tests are statistical by nature (shot noise),
so a suite of N distribution assertions each tested at significance alpha
will produce false failures at a rate much higher than alpha (the classic
multiple-comparisons problem). QuCheck's paper identified this for
property-based quantum testing; qcoherence implements the standard fix
(Holm-Bonferroni correction) as a reusable helper plus a chi-square
goodness-of-fit assertion that is *statistically principled* rather than
tolerance-based.

Two assertion styles are now available:
  - assert_distribution_close (assertions.py): simple total-variation
    tolerance. Intuitive, good for quick tests.
  - assert_distribution_fits (here): chi-square goodness-of-fit with a
    real p-value. Good when you need statistical defensibility, and
    composable with holm_bonferroni() across a suite.
"""
from __future__ import annotations

from typing import Mapping, Sequence

from scipy import stats as _scipy_stats


def chi_square_pvalue(
    counts: Mapping[str, int],
    expected_probs: Mapping[str, float],
) -> float:
    """Chi-square goodness-of-fit p-value of observed counts vs expected probabilities.

    High p-value = consistent with the expected distribution.
    Outcomes with expected probability 0 that were observed cause an
    immediate 0.0 p-value (impossible outcome observed = certain failure).
    """
    total = sum(counts.values())
    if total == 0:
        raise ValueError("counts is empty; no shots recorded")

    # Impossible outcome observed -> fail hard, no statistics needed.
    for key, n in counts.items():
        if n > 0 and expected_probs.get(key, 0.0) == 0.0:
            return 0.0

    keys = [k for k, p in expected_probs.items() if p > 0.0]
    observed = [counts.get(k, 0) for k in keys]
    expected = [expected_probs[k] * total for k in keys]

    # Renormalize tiny drift so scipy doesn't complain about sum mismatch.
    scale = sum(observed) / sum(expected) if sum(expected) else 1.0
    expected = [e * scale for e in expected]

    if len(keys) < 2:
        return 1.0 if counts.get(keys[0], 0) == total else 0.0

    result = _scipy_stats.chisquare(f_obs=observed, f_exp=expected)
    return float(result.pvalue)


def assert_distribution_fits(
    counts: Mapping[str, int],
    expected_probs: Mapping[str, float],
    *,
    alpha: float = 0.01,
    msg: str | None = None,
) -> float:
    """Assert observed counts fit the expected distribution (chi-square test).

    Fails when p < alpha. Returns the p-value so callers can collect them
    for suite-level Holm-Bonferroni correction.
    """
    p = chi_square_pvalue(counts, expected_probs)
    if p < alpha:
        raise AssertionError(
            msg
            or (
                f"Distribution does not fit expected (chi-square p={p:.6g} < "
                f"alpha={alpha}).\n  counts: {dict(counts)}\n"
                f"  expected: {dict(expected_probs)}"
            )
        )
    return p


def holm_bonferroni(pvalues: Sequence[float], alpha: float = 0.05) -> list[bool]:
    """Holm-Bonferroni step-down correction for multiple hypothesis tests.

    Returns a list of booleans aligned with the input: True means that test
    REJECTS its null hypothesis (i.e., that distribution genuinely deviates)
    at family-wise error rate alpha. Use when a suite runs many statistical
    assertions and you need to control the overall false-failure rate.
    """
    m = len(pvalues)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: pvalues[i])
    rejected = [False] * m
    for rank, idx in enumerate(order):
        threshold = alpha / (m - rank)
        if pvalues[idx] < threshold:
            rejected[idx] = True
        else:
            break  # step-down: once one fails to reject, all larger p-values also fail
    return rejected
