"""The actual pytest plugin registration.

This is what makes qcoherence a *native* pytest plugin rather than a
custom test-runner you have to subclass (which is how the existing
academic tools -- QuCheck, QUTest -- work today). Once installed,
`pytest` auto-discovers this module via the `pytest11` entry point in
pyproject.toml, and you get markers plus fixtures for free in any test
file -- no special base class, no special runner, just `def test_x():`.
"""
from __future__ import annotations

import pytest


def pytest_addoption(parser: "pytest.Parser") -> None:
    group = parser.getgroup("qcoherence")
    group.addoption(
        "--qc-shots",
        action="store",
        type=int,
        default=4096,
        help="Default number of shots for qcoherence distribution assertions.",
    )
    group.addoption(
        "--qc-seed",
        action="store",
        type=int,
        default=7,
        help="Seed for Aer simulator, for reproducible test runs.",
    )
    group.addoption(
        "--qc-hardware",
        action="store_true",
        default=False,
        help="Also run tests marked @pytest.mark.hardware (real IBM Quantum devices).",
    )


def pytest_configure(config: "pytest.Config") -> None:
    config.addinivalue_line(
        "markers",
        "quantum_test: marks a test as exercising a quantum circuit via qcoherence "
        "(run only these with `pytest -m quantum_test`).",
    )
    config.addinivalue_line(
        "markers",
        "hardware: marks a test as requiring real IBM Quantum hardware "
        "(skipped unless --qc-hardware is passed).",
    )


def pytest_collection_modifyitems(config: "pytest.Config", items: list) -> None:
    """Skip hardware tests by default so CI stays green without credentials."""
    if config.getoption("--qc-hardware"):
        return
    skip_hw = pytest.mark.skip(
        reason="Real-hardware test: run with --qc-hardware (requires IBM Quantum account)."
    )
    for item in items:
        if "hardware" in item.keywords:
            item.add_marker(skip_hw)


@pytest.fixture
def qc_shots(request: "pytest.FixtureRequest") -> int:
    """Default shot count for the session, overridable with --qc-shots."""
    return request.config.getoption("--qc-shots")


@pytest.fixture
def qc_seed(request: "pytest.FixtureRequest") -> int:
    """Aer simulator seed for the session, overridable with --qc-seed."""
    return request.config.getoption("--qc-seed")
