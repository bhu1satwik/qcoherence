# Contributing to qcoherence

Contributions are welcome - especially new assertions, new backends, and
compatibility fixes when upstream SDKs change.

## Setup

    pip install -e ".[all]"
    pytest

All 30 simulator tests should pass (the hardware test skips without an
IBM Quantum account).

## Adding an assertion

Add it to `src/qcoherence/assertions.py` (or your own package using the
`qcoherence.assertions` entry-point group - see `src/qcoherence/registry.py`),
raise a plain `AssertionError` with an expected-vs-actual message, and add a
test proving it both passes on correct input and fails on incorrect input.
The bug-demo style in `tests/test_bug_demo.py` is the model: every assertion
should be demonstrated catching a realistic mistake.

## Ground rules

- Every assertion must be deterministic given a seed, or statistically
  principled with an explicit alpha. No flaky tests.
- Keep the core dependency-light: Cirq, PennyLane, and IBM Runtime support
  live behind optional extras.
- Golden benchmarks must have mathematically verifiable expected values.
