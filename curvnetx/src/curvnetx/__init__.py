# src/curvnetx/__init__.py

from .calculator import CurvatureCalculator
from .base import CurvatureResult
from .registry import list_methods

# Import methods so they register themselves
# Import methods so they register themselves
from .methods import forman      # noqa: F401
from .methods import ollivier    # noqa: F401
from .methods import berc        # noqa: F401
from .methods import menger      # noqa: F401
from .methods import haantjes    # noqa: F401
from .methods import sectional   # noqa: F401
from .methods import resistance   # noqa: F401

__all__ = [
    "CurvatureCalculator",
    "CurvatureResult",
    "list_methods",
]
