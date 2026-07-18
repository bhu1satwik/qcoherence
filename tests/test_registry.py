"""Stage 4 tests: the extension registry."""
import pytest

from qcoherence.registry import (
    get_assertion,
    get_backend,
    list_assertions,
    list_backends,
    register_assertion,
    register_backend,
)


def test_builtins_are_registered():
    assert "assert_state_equal" in list_assertions()
    assert "assert_distribution_fits" in list_assertions()
    assert "aer_counts" in list_backends()
    assert "aer_statevector" in list_backends()


def test_lookup_returns_working_callable():
    fn = get_assertion("assert_distribution_close")
    fn({"00": 50, "11": 50}, {"00": 0.5, "11": 0.5})  # should not raise


def test_custom_assertion_registration():
    @register_assertion("assert_always_happy_test_only")
    def _happy(*args, **kwargs):
        return "happy"

    assert get_assertion("assert_always_happy_test_only")() == "happy"


def test_duplicate_registration_rejected():
    with pytest.raises(ValueError, match="already registered"):
        @register_assertion("assert_state_equal")
        def _clash():
            pass


def test_unknown_lookup_lists_available():
    with pytest.raises(KeyError, match="Available"):
        get_assertion("assert_does_not_exist")
