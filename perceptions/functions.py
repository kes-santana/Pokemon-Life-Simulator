# see y name 
from perceptions.constants import NONE, GROUND, OBJECT, ALLY, ENEMY
from perceptions.perception import Function
from shared.errors import InstinctRuntimeError
from world.creature import Creature
from world.world import World


def _coordinates(args: list, line: int) -> tuple[int, int]:
    """valida que x e y sean números (el texto da error de ejecución)."""
    x, y = args
    if not isinstance(x, int) or not isinstance(y, int):
        raise InstinctRuntimeError("las coordenadas deben ser números", line)
    return x, y


def _in_sight(ctx, x: int, y: int) -> bool:
    """ responde si está (x, y) dentro del radio de visión de la criatura"""
    c = ctx.creature
    return World.distance(c.x, c.y, x, y) <= c.vision


class See(Function):
    """see(x, y): qué hay en esa casilla, como una de las cinco constantes."""
    name = "see"
    arity = 2

    def call(self, ctx, args: list, line: int) -> int:
        x, y = _coordinates(args, line)

        # fuera del radio de visión: se comprueba antes 
        if not _in_sight(ctx, x, y):
            return NONE

        # fuera del mapa pero dentro del radio: el borde es un muro
        cell = ctx.world.cell_at(x, y)
        if cell is None:
            return OBJECT

        # casilla del mapa 
        occupant = cell.occupant
        if occupant is None:
            return GROUND
        if isinstance(occupant, Creature):
            return ALLY if ctx.creature.is_ally_of(occupant) else ENEMY
        return OBJECT


class Name(Function):
    """name(x, y): nombre de lo que hay en la casilla (criatura, objeto o terreno).
    devuelve "" si está fuera del radio de visión o fuera del mapa."""
    name = "name"
    arity = 2

    def call(self, ctx, args: list, line: int) -> str:
        x, y = _coordinates(args, line)
        if not _in_sight(ctx, x, y):
            return ""
        entity = ctx.world.top_at(x, y)       # None si está fuera del mapa
        return entity.name if entity is not None else ""