"""Extension registry: the Stage 4 'platform, not just a tool' layer.

Third parties can register custom assertions and custom execution backends
without touching qcoherence's source, two ways:

1. Programmatically (in a conftest.py or plugin module):

     from qcoherence.registry import register_assertion

     @register_assertion("assert_ghz_like")
     def assert_ghz_like(state, *, tol=1e-6):
         ...

2. Via setuptools entry points, so a separate pip package can extend
   qcoherence just by being installed:

     [project.entry-points."qcoherence.assertions"]
     my_assertion = "mypkg.assertions:assert_my_thing"

     [project.entry-points."qcoherence.backends"]
     my_backend = "mypkg.backends:run_counts_on_my_device"

Registered extensions are looked up with `get_assertion(name)` /
`get_backend(name)`, and entry points are loaded lazily on first lookup.
"""
from __future__ import annotations

from importlib.metadata import entry_points
from typing import Callable

_ASSERTIONS: dict[str, Callable] = {}
_BACKENDS: dict[str, Callable] = {}
_ENTRYPOINTS_LOADED = False


def register_assertion(name: str) -> Callable[[Callable], Callable]:
    """Decorator: register a callable as a named qcoherence assertion."""
    def decorator(func: Callable) -> Callable:
        if name in _ASSERTIONS:
            raise ValueError(f"Assertion {name!r} is already registered.")
        _ASSERTIONS[name] = func
        return func
    return decorator


def register_backend(name: str) -> Callable[[Callable], Callable]:
    """Decorator: register a callable as a named execution backend.

    A backend callable takes (circuit, *, shots, **kwargs) and returns a
    counts mapping -- the same contract as qcoherence.backends.run_counts.
    """
    def decorator(func: Callable) -> Callable:
        if name in _BACKENDS:
            raise ValueError(f"Backend {name!r} is already registered.")
        _BACKENDS[name] = func
        return func
    return decorator


def _load_entrypoints() -> None:
    global _ENTRYPOINTS_LOADED
    if _ENTRYPOINTS_LOADED:
        return
    for ep in entry_points(group="qcoherence.assertions"):
        _ASSERTIONS.setdefault(ep.name, ep.load())
    for ep in entry_points(group="qcoherence.backends"):
        _BACKENDS.setdefault(ep.name, ep.load())
    _ENTRYPOINTS_LOADED = True


def get_assertion(name: str) -> Callable:
    _load_entrypoints()
    try:
        return _ASSERTIONS[name]
    except KeyError:
        raise KeyError(
            f"No assertion registered under {name!r}. "
            f"Available: {sorted(_ASSERTIONS)}"
        ) from None


def get_backend(name: str) -> Callable:
    _load_entrypoints()
    try:
        return _BACKENDS[name]
    except KeyError:
        raise KeyError(
            f"No backend registered under {name!r}. "
            f"Available: {sorted(_BACKENDS)}"
        ) from None


def list_assertions() -> list[str]:
    _load_entrypoints()
    return sorted(_ASSERTIONS)


def list_backends() -> list[str]:
    _load_entrypoints()
    return sorted(_BACKENDS)


# --- Built-ins registered on import -----------------------------------------

def _register_builtins() -> None:
    from . import assertions as _a
    from . import backends as _b
    from . import stats as _s

    for fname in ("assert_state_equal", "assert_distribution_close",
                  "assert_entangled", "assert_separable"):
        _ASSERTIONS.setdefault(fname, getattr(_a, fname))
    _ASSERTIONS.setdefault("assert_distribution_fits", _s.assert_distribution_fits)
    _BACKENDS.setdefault("aer_counts", _b.run_counts)
    _BACKENDS.setdefault("aer_statevector", _b.run_statevector)


_register_builtins()
