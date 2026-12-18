"""Separate point recurrences, distribution evolution and individual draws."""
from fractions import Fraction
from math import gcd

from ..markov import markov
from .bridge import run


def iterate(request, phase, initial, steps):
    rule = phase["rule"]
    calls = {f"axis_{i}": dict(rate=r, offset=b, initial=x, steps=steps)
             for i, (r, b, x) in enumerate(zip(rule["rates"], rule["offsets"], initial, strict=True))}
    if len(calls) == 1:
        calls["first"] = dict(calls["axis_0"], steps=1)
    out, trace = run(request, "dynamics", calls)
    axes = [out[f"axis_{i}"]["states"] for i in range(len(initial))]
    states = [[float(Fraction(x)) for x in z] for z in zip(*axes, strict=True)]
    return states, [None]*len(states), trace


def period(p, stationary):
    """On a closed irreducible support take the gcd of edge depth defects."""
    start = next(i for i, x in enumerate(stationary) if Fraction(x))
    depth, queue, divisor = {start: 0}, [start], 0
    for i in queue:
        for j, prob in enumerate(p[i]):
            if prob:
                if j not in depth:
                    depth[j] = depth[i] + 1
                    queue.append(j)
                divisor = gcd(divisor, depth[i] + 1 - depth[j])
    return divisor


def chain(request, times):
    rule = request["rule"]
    labels = rule["states"]
    start = labels.index(request["initial"])
    steps = len(times)-1
    initial = [int(i == start) for i in range(len(labels))]
    args = dict(transition=rule["transition"], initial=initial, steps=steps)
    out, trace = run(request, "markov", dict(one=dict(args, steps=1), final=args))
    walk = markov(rule["transition"], op="walk", start=start, steps=steps, seed=rule["seed"])
    p = [list(map(Fraction, row)) for row in out["one"]["power"]]
    classes = [dict(stationary=pi, period=period(p, pi),
                    states=[s for s, v in zip(labels, pi) if Fraction(v)])
               for pi in walk["stationary"]]
    info = dict(transition=out["one"]["power"], states=labels, seed=rule["seed"],
                generator="PCG64", closed_classes=classes,
                absorbing=[s for i, s in enumerate(labels) if p[i][i] == 1],
                unique_stationary=len(classes) == 1,
                converges_for_all_initial=all(c["period"] == 1 for c in classes))
    # Independently check binary matrix powering with successive row products.
    pi = list(map(Fraction, initial))
    samples = []
    for i, (t, j) in enumerate(zip(times, walk["trajectory"], strict=True)):
        if i:
            pi = [sum(x*y for x, y in zip(pi, col)) for col in zip(*p)]
        if sum(pi) != 1 or min(pi) < 0:
            raise ValueError("invalid propagated mass")
        samples.append(dict(index=i, time=t, state=labels[j], distribution=list(map(str, pi)),
                            sample_indicator_sd=[float(x*(1-x))**.5 for x in pi]))
    if samples[-1]["distribution"] != out["final"]["distribution"]:
        raise ValueError("power and iteration disagree")
    return samples, info, trace
