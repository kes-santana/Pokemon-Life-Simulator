#actúa como el sistema de radar o visión de la criatura. 
# Permite que, al comenzar su turno, la criatura pueda escanear qué hay 
# a su alrededor dentro del radio que le permite su atributo de visión (vision)

from dataclasses import dataclass, field

from world.creature import Creature
from world.entity import Entity
from world.world import World

# para simplificar la creacion de clases que se usan para almacenar datos
@dataclass(frozen=True)
class Sighting:
    """algo visto dentro del radio de visión."""
    entity: Entity
    dx: int            # desplazamiento real
    dy: int
    distance: int

    @property
    def dir_x(self) -> int:       # signo: -1, 0 o 1, listo para move/attack
        return (self.dx > 0) - (self.dx < 0)

    @property
    def dir_y(self) -> int:
        return (self.dy > 0) - (self.dy < 0)

@dataclass 
class NearbyScan:
    allies: list[Sighting] = field(default_factory=list) #exclusivo para cada criatura 
    enemies: list[Sighting] = field(default_factory=list)
    objects: list[Sighting] = field(default_factory=list)

    @staticmethod
    def nearest(sightings: list[Sighting]) -> Sighting | None:
        # min compara cada elemento s utilizando unicamente la propiedad 
        # distance, y devuelve el que tenga menor distancia.
        return min(sightings, key=lambda s: s.distance, default=None)


def scan_nearby(world: World, creature: Creature) -> NearbyScan:
    scan = NearbyScan()

    for x, y, cell in world.cells_within(creature.x, creature.y, creature.vision):
        occupant = cell.occupant
        if occupant is None or occupant is creature:
            continue

        sighting = Sighting(
            occupant,
            x - creature.x,
            y - creature.y,
            world.distance(creature.x, creature.y, x, y),
        )
        if isinstance(occupant, Creature):
            target = scan.allies if creature.is_ally_of(occupant) else scan.enemies
            target.append(sighting)
        else:
            scan.objects.append(sighting)
    return scan