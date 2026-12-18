"""Explicit, audited transformations of values between ports."""
from dataclasses import replace
from fractions import Fraction

from .contracts import check, compatible, number


FACTORS = {
    "m_to_cm": ("m", "cm", Fraction(100)),
    "cm_to_m": ("cm", "m", Fraction(1, 100)),
    "s_to_ms": ("s", "ms", Fraction(1000)),
    "ms_to_s": ("ms", "s", Fraction(1, 1000)),
}


def converted_port(port, rule):
    if port.dtype not in {"real", "rational"} or port.scale != "ratio":
        raise ValueError("port cannot be converted")
    if rule == "to_real" and port.dtype == "rational":
        return replace(port, dtype="real")
    if rule == "to_rational" and port.dtype == "real":
        return replace(port, dtype="rational")
    if rule == "column" and len(port.shape) == 1:
        return replace(port, shape=(*port.shape, 1))
    if rule == "vector" and len(port.shape) == 2 and port.shape[1] == 1:
        return replace(port, shape=port.shape[:1])
    if rule in FACTORS:
        source, target, _ = FACTORS[rule]
        if port.unit == source and port.domain == "number":
            return replace(port, unit=target)
    raise ValueError(f"inapplicable conversion: {rule}")


def check_link(source, target, rules):
    for rule in rules:
        source = converted_port(source, rule)
    compatible(source, target)


def _map(data, function):
    if isinstance(data, list):
        return [_map(x, function) for x in data]
    return function(data)


def _flat(data):
    if isinstance(data, list):
        for item in data:
            yield from _flat(item)
    else:
        yield data


def convert(value, source, target, rules, atol, audit):
    """Append evidence even for a conversion rejected for lost precision."""
    tolerance = Fraction(number(atol, "real"))
    if tolerance < 0:
        raise ValueError("negative tolerance")
    check_link(source, target, rules)
    check(source, value, {})
    if not rules:
        check(target, value, {})
        return value
    exact = [Fraction(number(v, source.dtype)) for v in _flat(value)]
    for rule in rules:
        dest = converted_port(source, rule)
        factor = FACTORS[rule][2] if rule in FACTORS else Fraction(1)
        if rule == "column":
            result = [[x] for x in value]
        elif rule == "vector":
            result = [row[0] for row in value]
        else:
            encode = str if dest.dtype == "rational" else float
            result = _map(value, lambda x: encode(Fraction(number(x, source.dtype)) * factor))

        exact = [v * factor for v in exact]
        obtained = [Fraction(number(v, dest.dtype)) for v in _flat(result)]
        error = max(abs(x-y) for x, y in zip(exact, obtained, strict=True))
        lost_support = any(x != 0 and y == 0 for x, y in zip(exact, obtained))
        audit.append({"rule": rule, "factor": str(factor), "source": source.describe(),
                      "destination": dest.describe(), "max_abs_error": str(error),
                      "atol": atol, "loss": bool(error), "lost_support": lost_support})
        if error > tolerance:
            raise ValueError("conversion tolerance exceeded")
        if lost_support:
            raise ValueError("nonzero value rounded to zero")
        check(dest, result, {})
        source, value = dest, result
    check(target, value, {})
    return value
