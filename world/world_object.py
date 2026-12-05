from dataclasses import dataclass

from world.entity import Entity


@dataclass(frozen=True) # genera automáticamente init y sus instancias son inmutables 
class ObjectType:
    """datos de un objeto, tal como los declara el archivo .ob."""
    name: str           # "Rock"  -> lo que devuelve name(x, y)
    char: str           # "*"     -> carácter en los mapas y en consola
    resource_max: int   # 100     -> reserva inicial


class WorldObject(Entity):
    """un objeto concreto sobre una casilla. nunca coexiste con una criatura."""

    def __init__(self, kind: ObjectType):
        super().__init__(kind.name, kind.char, kind.resource_max)
        self.kind = kind

    # implementación de lo abstracto

    def on_depleted(self) -> None:
        # No hace nada propio
        pass

    def can_walk(self) -> bool:
        return False     # bloquea: move() se detiene antes de él