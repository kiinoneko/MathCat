import unittest
from jsonschema import ValidationError

from implementations.decision.contract import parse, validate


def objective(c, key="loss", sense="min", **kw):
    return dict(id=key, unit="1", sense=sense, linear=c, scale=1, reason="fixture") | kw


def row(c, rhs, op="le", key="limit", **kw):
    return dict(id=key, coefficients=c, rhs=rhs, relation=op, unit="1", source="fixture") | kw


def model(c=(1,1), bounds=(0,1), domain="continuous"):
    variables = [dict(id=f"x{i}", meaning="choice", unit="1", lower=bounds[0],upper=bounds[1])
                 for i in range(len(c))]
    return dict(domain=domain,variables=variables,objectives=[objective(list(c))],constraints=[])


def job(m):
    return dict(schema_version="0.1.0", purpose="verify",source="fixture",
                assumptions="synthetic",uncertainty="unknown",model=m)


class Contract(unittest.TestCase):
    def test_domains(self):
        validate(job(model()))
        validate(job(model([1]*8,domain="integer")))
        for m in [model([1]*5),model(bounds=(0,16),domain="integer"),
                  model(bounds=(1,0)),model(domain="choices"),model(bounds=(None,1),domain="integer")]:
            with self.assertRaises(ValueError):
                validate(job(m))

    def test_preferences(self):
        m = model()
        m["objectives"].append(objective([0,1],"gain","max",weight=1))
        with self.assertRaises(ValueError):
            validate(job(m))
        m["objectives"][0]["weight"] = 2
        validate(job(m))
        m["objectives"][0]["scale"] = 0
        with self.assertRaises(ValidationError):
            validate(job(m))

    def test_shapes(self):
        for change in [dict(linear=[1]),dict(quadratic=[[1,2],[3,1]]),dict(quadratic=[[1]])]:
            m = model()
            m["objectives"][0].update(change)
            with self.assertRaises(ValueError):
                validate(job(m))

    def test_integrity(self):
        for change in [dict(source=" "),dict(extra=True),dict(assumptions=None)]:
            with self.assertRaises(ValidationError):
                validate(job(model()) | change)
        m = model()
        m["constraints"] = [row([1,0],1)]*2
        with self.assertRaises(ValueError):
            validate(job(m))

    def test_wire(self):
        for raw in [b'NaN', b'{"a":1,"a":2}', b' '*262145]:
            with self.assertRaises(ValueError):
                parse(raw)
