"""Make `from exercise import ...` mean *this* exercise's exercise.py.

Every exercise directory has its own `exercise.py`, and every spec imports it as
the top-level module name `exercise`. Python caches modules by name, so a plain
`uv run pytest` over all ten would hand the first `exercise` it imported to every
spec, and nine of them would test the wrong file.

So before each exercise's spec is collected — and again before each test runs —
we load that directory's `exercise.py` under the name `exercise` and point
`sys.modules["exercise"]` at it. Running one exercise at a time (the way the
READMEs tell you to work) never needs this; it exists so the whole-suite run
also does the right thing.
"""

from __future__ import annotations

import importlib.util
import sys

#: exercise directory -> the module object loaded from its exercise.py
_MODULES: dict[str, object] = {}


def _load(directory) -> object | None:
    key = str(directory)
    if key in _MODULES:
        return _MODULES[key]

    path = directory / "exercise.py"
    if not path.exists():
        return None

    spec = importlib.util.spec_from_file_location("exercise", path)
    module = importlib.util.module_from_spec(spec)
    # Register before executing so a module referring to itself finds one object.
    sys.modules["exercise"] = module
    spec.loader.exec_module(module)

    _MODULES[key] = module
    return module


def _activate(directory) -> None:
    key = str(directory)
    while key in sys.path:
        sys.path.remove(key)
    sys.path.insert(0, key)

    module = _MODULES.get(key) or _load(directory)
    if module is not None:
        sys.modules["exercise"] = module


def pytest_pycollect_makemodule(module_path, parent):
    _activate(module_path.parent)
    return None  # let pytest collect as usual


def pytest_runtest_setup(item):
    _activate(item.path.parent)
