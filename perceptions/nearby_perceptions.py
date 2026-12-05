from typing import Callable

from perceptions.perception import Perception
from simulation.nearby_scan import NearbyScan, Sighting

# Selector: de un NearbyScan, qué lista mirar (aliados, enemigos u objetos)
Selector = Callable[[NearbyScan], list[Sighting]]

ALLIES: Selector = lambda scan: scan.allies
ENEMIES: Selector = lambda scan: scan.enemies
OBJECTS: Selector = lambda scan: scan.objects


class CountNear(Perception):
    """allies_near, enemies_near, objects_near: cuántos hay en el radio de visión."""

    def __init__(self, name: str, selector: Selector):
        self.name = name
        self._selector = selector

    def read(self, ctx) -> int:
        return len(self._selector(ctx.nearby()))


class NearestInfo(Perception):
    """<kind>_dist, <kind>_dx, <kind>_dy: datos del más cercano.
    si no hay ninguno visible: dist = -1 y las direcciones = 0"""

    def __init__(self, name: str, selector: Selector,
                 getter: Callable[[Sighting], int], default: int):
        self.name = name
        self._selector = selector
        self._getter = getter
        self._default = default

    def read(self, ctx) -> int:
        nearest = NearbyScan.nearest(self._selector(ctx.nearby()))
        return self._getter(nearest) if nearest is not None else self._default


class RoarsNear(Perception):
    """cuántas criaturas rugieron en el tick anterior dentro del radio de visión."""
    name = "roars_near"

    def read(self, ctx) -> int:
        return len(ctx.sim.roars_heard_by(ctx.creature))


class LastRoar(Perception):
    """texto del último de esos rugidos, o "" si no oyó ninguno."""
    name = "last_roar"

    def read(self, ctx) -> str:
        heard = ctx.sim.roars_heard_by(ctx.creature)
        return heard[-1].text if heard else ""


def _build() -> list[Perception]:
    perceptions: list[Perception] = []
    for kind, selector in (("ally", ALLIES), ("enemy", ENEMIES), ("object", OBJECTS)):
        perceptions += [
            NearestInfo(f"{kind}_dist", selector, lambda s: s.distance, default=-1),
            NearestInfo(f"{kind}_dx",   selector, lambda s: s.dir_x,    default=0),
            NearestInfo(f"{kind}_dy",   selector, lambda s: s.dir_y,    default=0),
        ]
    perceptions += [
        CountNear("allies_near",  ALLIES),
        CountNear("enemies_near", ENEMIES),
        CountNear("objects_near", OBJECTS),
        RoarsNear(),
        LastRoar(),
    ]
    return perceptions


NEARBY_PERCEPTIONS = _build()