from world.terrain import Terrain, TerrainType
from world.behaviors import *

BEHAVIORS = {
    "walkable": lambda value: Blocking if value is False else None,
    "damage":   lambda value: Harmful,
}

def make_terrain_class(kind: TerrainType) -> type[Terrain]:
    """genera con type() la clase de un terreno según sus claves extra."""
    mixins = []
    for key, value in kind.extras.items():
        mixin = BEHAVIORS[key](value)
        if mixin is not None:
            mixins.append(mixin)
    return type(kind.name, (*mixins, Terrain), {})