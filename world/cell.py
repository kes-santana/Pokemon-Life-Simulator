from world.entity import Entity
from world.terrain import Terrain


class Cell:
    def __init__(self, terrain: Terrain):
        self.terrain = terrain
        self.occupant: Entity | None = None   # worldObject, un creature o un None

    # consultas de la celda 

    def is_free(self) -> bool:
        return self.occupant is None

    def can_walk(self) -> bool:
        return self.terrain.can_walk() and (
        self.occupant is None or self.occupant.can_walk())

    def top(self) -> Entity:
        """Lo que se ve y se golpea primero: el ocupante, o si no, el terreno."""
        return self.occupant if self.occupant is not None else self.terrain

    # cambios  

    def place(self, entity: Entity) -> None:
        if self.occupant is not None:
            raise ValueError("la casilla ya está ocupada")
        self.occupant = entity

    def clear(self) -> None:
        self.occupant = None