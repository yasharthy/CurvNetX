# src/curvnetx/registry.py
from typing import Dict, Type
from .base import CurvatureMethod

_METHODS: Dict[str, CurvatureMethod] = {}


def register_method(cls: Type[CurvatureMethod]) -> Type[CurvatureMethod]:
    """
    Class decorator to register a curvature method by its .name.
    """
    if not cls.name:
        raise ValueError(f"CurvatureMethod {cls} must define a non-empty .name")
    if cls.name in _METHODS:
        raise ValueError(f"Curvature method '{cls.name}' already registered")
    _METHODS[cls.name] = cls()
    return cls


def get_method(name: str) -> CurvatureMethod:
    try:
        return _METHODS[name]
    except KeyError:
        raise ValueError(
            f"Unknown curvature method '{name}'. "
            f"Available: {', '.join(sorted(_METHODS))}"
        )


def list_methods():
    return sorted(_METHODS.keys())
