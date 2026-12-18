"""Right-continuous changes with separate motion and landscape diagnostics."""
from fractions import Fraction
from math import isfinite

from ..exact import column
from ..terrain.feasible import membership
from ..terrain.space import decode
from .discrete import iterate
from .flow import field, integrate, potential


def boundary_events(before, after):
    events = []
    for name, gap in before["slack"].items():
        u, v = Fraction(gap), Fraction(after["slack"][name])
        if u*v < 0:
            events.append(dict(name=name, kind="sign_change", chord_fraction=float(u/(u-v))))
        elif u and not v:
            events.append(dict(name=name, kind="touch"))
        elif v and not u:
            events.append(dict(name=name, kind="depart"))
    return events


def trajectory(request, times, phases):
    advance = integrate if request["mode"] == "continuous" else iterate
    samples, segments = [], []
    z = phases[0]["initial"]
    feasible_so_far = True
    for k, phase in enumerate(phases):
        start = phase["at"]
        end = phases[k+1]["at"] if k+1 < len(phases) else len(times)-1
        states, errors, trace = advance(request, phase, z, end-start)
        segments.append(dict(start=start, end=end, pipeline=trace))
        for j, z in enumerate(states):
            if k and j == 0:
                continue
            if not all(isfinite(x) for x in z):
                raise ValueError("non-finite state")
            i = start+j
            # The old law delivers z_i. Evaluate the new landscape at the same z_i.
            active = phases[k+1] if i == end and k+1 < len(phases) else phase
            value, grad = potential(active, z)
            status = membership(active["rows"], column(z))
            switch = active is not phase
            old_value = potential(phase, z)[0] if switch else value
            old_status = membership(phase["rows"], column(z)) if switch else status
            feasible_so_far &= old_status["feasible"] and status["feasible"]
            events, motion = [], None
            if i:
                prev = samples[-1]
                motion = old_value - prev["potential"]
                events = boundary_events(prev["constraints"], old_status)
            velocity = field(active, z) if request["mode"] == "continuous" else None
            samples.append(dict(
                index=i, time=times[i], phase_start=active["at"], z=z,
                raw=decode(z, active["space"]["normalization"]), field=velocity,
                potential=value, gradient=grad, motion_delta=motion, terrain_delta=value-old_value,
                constraints=status, before_change=old_status if switch else None,
                boundary_events=events, sampled_path_feasible=feasible_so_far,
                half_step_difference=errors[j]))
    return samples, segments
