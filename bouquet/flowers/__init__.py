"""Flower-head species registry.

A species is a function registered with ``@register("name")`` that rasterises
one head into the frame::

    @register("daisy")
    def draw(head, fx, fy, rx, ry, zt, dim, rot, plot):
        ...

``head`` is a :class:`FlowerHead`; ``fx, fy`` is its projected centre (in
cells), ``rx, ry`` its on-screen radii, ``zt`` its depth, ``dim`` a depth
darkening term, ``rot`` its screen-space petal rotation and
``plot(col, row, z, ch, color)`` writes through the depth buffer.

Adding a species means adding a module here and importing it below; the
renderer looks heads up by ``head.kind``.
"""

from typing import NamedTuple, Optional, Sequence, Tuple

_REGISTRY = {}


class FlowerHead(NamedTuple):
    pos: Tuple[float, float, float]
    kind: str
    petals: Sequence[int]          # colour ramp for the petals
    center: Optional[Sequence[int]]  # colour ramp for the centre, if any
    n_petals: int
    radius: float
    seed: float                    # initial petal rotation


def register(kind):
    def deco(fn):
        if kind in _REGISTRY:
            raise ValueError("flower kind already registered: %r" % kind)
        _REGISTRY[kind] = fn
        return fn
    return deco


def get(kind):
    try:
        return _REGISTRY[kind]
    except KeyError:
        raise KeyError("unknown flower kind %r (known: %s)" % (kind, ", ".join(sorted(_REGISTRY))))


def kinds():
    return sorted(_REGISTRY)


from . import daisy, rose, tulip  # noqa: E402,F401  (register built-in species)
