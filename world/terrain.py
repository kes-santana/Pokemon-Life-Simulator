from dataclasses import dataclass, field

from world.entity import Entity


@dataclass(frozen=True)
class TerrainType:
    name: str           # "Grass"  -> lo que devuelve name(x, y)
    char: str           # "."      -> carácter en los mapas y en consola
    resource_max: int   # 100      -> reserva máxima (y reserva inicial)
    regen: int          # 2        -> cuánto recupera por tick
    extras: dict = field(default_factory=dict) 

class Terrain(Entity):
    """el terreno de unaa casilla. siempre hay uno por casilla."""

    def __init__(self, kind: TerrainType):
        super().__init__(kind.name, kind.char, kind.resource_max)
        self.kind = kind

    def on_enter(self, creature, world) -> None:
        """se llama cuando una criatura pisa esta casilla. la base es nada."""

    # lo de entity

    def on_depleted(self) -> None:
        # Al llegar a 0 no pasa nada: el terreno sigue ahí con reserva 0
        # hasta que regen lo recupere. evitando que quede negativa.
        self.reserve = 0

    def can_walk(self) -> bool:
        return True    # el terreno base se pisa


    def regenerate(self) -> None:
        """recupera 'regen' de reserva, sin pasar de resource_max."""
        self.reserve = min(self.reserve + self.kind.regen, self.kind.resource_max)