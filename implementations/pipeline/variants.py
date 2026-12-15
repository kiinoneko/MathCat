"""Audited additional operations. The original method views stay unchanged."""
from dataclasses import dataclass
from typing import Callable

from .contracts import Contract, Port, A, I, V, FLAG
from ..terrain.distances import distance_table


@dataclass(frozen=True)
class Variant:
    method: str
    contract: Contract
    compute: Callable


VARIANTS = {
    "weighted_distances": Variant("metrics", Contract(
        {"points": A, "weights": V, "p": I},
        {"distances": Port(shape=("m", "m"), domain="distance"),
         "similarities": Port(shape=("m", "m"), domain="similarity"),
         "metric": FLAG, "sample_separates": FLAG, "exact_triangle_on_rounded_table": FLAG},
        "規格化済みの同じ軸順、非負重み、整数 p は1〜32。零重みは擬距離。",
        {}, "rational powers, rounded roots"), distance_table)
}


def select(method, profile):
    variant = VARIANTS.get(profile)
    if variant is None or variant.method != method:
        raise ValueError("unsupported method/profile pair")
    return variant


def descriptions():
    return {key: {"method": v.method, "conditions": v.contract.conditions,
                  "precision": v.contract.precision,
                  "inputs": {k: p.describe() for k, p in v.contract.inputs.items()},
                  "outputs": {k: p.describe() for k, p in v.contract.outputs.items()}}
            for key, v in VARIANTS.items()}
