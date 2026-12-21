"""Bounded inputs and scalar guards. No expression language."""
import json
import math
import operator

from .contracts import check, number

MAX_BYTES = 262144
MAX_STEPS = 24
OPS = {"eq": operator.eq, "ne": operator.ne, "lt": operator.lt, "le": operator.le,
       "gt": operator.gt, "ge": operator.ge}


def plan_limits(plan):
    if len(json.dumps(plan, ensure_ascii=False, allow_nan=False).encode()) > MAX_BYTES:
        raise ValueError("plan byte limit exceeded")

    def visit(data, depth):
        if depth > 20:
            raise ValueError("plan nesting limit exceeded")
        if isinstance(data, (list, dict)):
            for x in data.values() if isinstance(data, dict) else data:
                visit(x, depth+1)
        elif type(data) is int and data.bit_length() > 64:
            raise ValueError("integer input exceeds 64 bits")

    visit(plan, 0)
    if "max_calls" in plan and type(plan["max_calls"]) is not int:
        raise ValueError("integer max_calls required")


def argument_limits(value):
    if isinstance(value, (list, dict)):
        if len(value) > 16:
            raise ValueError("input axis limit exceeded")
        for item in value.values() if isinstance(value, dict) else value:
            argument_limits(item)
    elif type(value) is float:
        if not math.isfinite(value) or abs(value) > 1e30 or (value and abs(value) < 1e-30):
            raise ValueError("value outside pipeline numeric range")
    elif type(value) is int and value.bit_length() > 64:
        raise ValueError("integer input exceeds 64 bits")


def operation_limits(method, data):
    if data.get("steps", 0) > 100 or data.get("n", 0) > 100000:
        raise ValueError("operation budget exceeded")
    # Only local expansions have an order. The chain form forbids that key.
    if method == "differential" and data.get("op") == "local" and data["order"] > 16:
        raise ValueError("derivative order limit exceeded")
    if method == "markov":
        # Bound rational growth before exact powering of fractional stochastic rows.
        from fractions import Fraction
        cost = sum(sum(Fraction(x) for x in row).numerator.bit_length()
                   for row in data["transition"])
        if cost * data["steps"] > 6000:
            raise ValueError("rational power budget exceeded")


def guard(port, condition, value):
    if port.shape or port.unit != condition["unit"]:
        raise ValueError("condition requires a scalar in matching units")
    op = condition["op"]
    expected = condition["value"]
    check(port, expected, {})
    if port.dtype == "boolean":
        if op not in {"eq", "ne"}:
            raise ValueError("boolean condition requires eq or ne")
        return OPS[op](value, expected)
    if port.dtype not in {"real", "integer", "rational"}:
        raise ValueError("unsupported condition type")
    return OPS[op](number(value, port.dtype), number(expected, port.dtype))
