"""Checked binary64 arrays for small dense numerical problems."""
import json
from functools import wraps
import numpy as np
from .core import rational


def array(values, dim=1):
    def convert(x):
        if isinstance(x, (list, tuple)):
            return [convert(i) for i in x]
        return float(rational(x))
    out = np.asarray(convert(values), dtype=float)
    if out.ndim != dim or not out.size or not np.isfinite(out).all():
        raise ValueError("nonempty finite array of matching dimension required")
    return out


def checked(function):
    @wraps(function)
    def run(*args, **kwargs):
        try:
            with np.errstate(over="raise", invalid="raise", divide="raise"):
                result = function(*args, **kwargs)
                json.dumps(result, allow_nan=False)
                return result
        except (ArithmeticError, np.linalg.LinAlgError) as exc:
            raise ValueError("numerical range or factorization failure") from exc
    return run
