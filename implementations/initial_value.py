"""Fixed-step integration of y'=Ay+b from time zero."""
from .numeric import array, checked
from .core import rational


@checked
def initial_value(scheme, a, b, initial, h, steps):
    a, b, y = array(a, 2), array(b), array(initial)
    h = float(rational(h))
    if scheme not in ("euler", "rk4") or h <= 0 or type(steps) is not int or not 0 <= steps <= 5000:
        raise ValueError("positive step, 0..5000 steps and euler/rk4 required")
    if len(y) > 32 or a.shape != (len(y), len(y)) or b.shape != y.shape:
        raise ValueError("matching dimensions <=32 required")
    states = [y.tolist()]
    for _ in range(steps):
        k1 = a@y+b
        if scheme == "euler":
            y = y+h*k1
        else:
            k2 = a@(y+h*k1/2)+b
            k3 = a@(y+h*k2/2)+b
            k4 = a@(y+h*k3)+b
            y = y+(h/6)*(k1+2*k2+2*k3+k4)
        states.append(y.tolist())
    return dict(times=[i*h for i in range(steps+1)], states=states)
