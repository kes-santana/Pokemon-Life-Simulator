from typing import Iterator

from world.cell import Cell
from world.creature import Creature
from world.entity import Entity


class World:
    """es la grilla de casillas y todo lo que ocurre en ella."""

    def __init__(self, name: str, grid: list[list[Cell]]):
        self.name = name
        self.grid = grid                      
        self.height = len(grid)
        self.width = len(grid[0]) if grid else 0
        self.creatures: list[Creature] = []   # criaturas vivas

    # parte 1 : consultas de la grilla 

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def cell_at(self, x: int, y: int) -> Cell | None:
        """La casilla, o None si está fuera del mapa."""
        if not self.in_bounds(x, y):
            return None
        return self.grid[y][x]

    def cells(self) -> Iterator[Cell]:
        """Recorre todas las casillas."""
        for row in self.grid:
            yield from row

    def top_at(self, x: int, y: int) -> Entity | None:
        """Lo primero que se ve/golpea en (x, y): ocupante o terreno.
        None si está fuera del mapa. Lo usan name() y attack."""
        cell = self.cell_at(x, y)
        return cell.top() if cell else None

    def can_walk_at(self, x: int, y: int) -> bool:
        """Lo usa Move: False fuera del mapa, con objeto o con criatura."""
        cell = self.cell_at(x, y)
        return cell is not None and cell.can_walk()

    @staticmethod
    def distance(x1: int, y1: int, x2: int, y2: int) -> int:
        """Distancia del enunciado: el mayor de los dos desplazamientos
        (las 8 casillas vecinas están a distancia 1)."""
        return max(abs(x1 - x2), abs(y1 - y2))

    def cells_within(self, x: int, y: int, radius: int) -> Iterator[tuple[int, int, Cell]]:
        """Todas las casillas dentro del radio (cuadrado), dentro del mapa.
        Es la base del escaneo de 'lo cercano' (enemy_dist, ally_dx...)."""
        for cy in range(max(0, y - radius), min(self.height, y + radius + 1)):
            for cx in range(max(0, x - radius), min(self.width, x + radius + 1)):
                yield cx, cy, self.grid[cy][cx]

    # parte 2: criaturas -> el World las coloca, mueve y quita 

    def place_creature(self, creature: Creature, x: int, y: int) -> bool:
        """Coloca una criatura nueva. False si está fuera o la casilla
        está ocupada (objeto u otra criatura)."""
        cell = self.cell_at(x, y)
        if cell is None or not cell.can_walk():
            return False
        cell.place(creature)
        creature.x, creature.y = x, y
        self.creatures.append(creature)
        return True

    def move_creature(self, creature: Creature, x: int, y: int) -> bool:
        """Mueve a una casilla libre. False si no se puede."""
        destination = self.cell_at(x, y)
        if destination is None or not destination.can_walk():
            return False
        self.grid[creature.y][creature.x].clear()
        destination.place(creature)
        creature.x, creature.y = x, y
        destination.terrain.on_enter(creature, self)
        return True

    def remove_creature(self, creature: Creature) -> None:
        """Quita una criatura del mapa y de la lista (murió)."""
        cell = self.cell_at(creature.x, creature.y)
        if cell is not None and cell.occupant is creature:
            cell.clear()
        if creature in self.creatures:
            self.creatures.remove(creature)
        creature.alive = False

    def remove_if_dead(self, entity: Entity) -> None:
        """Llamar tras un attack/consume: si el objetivo era una criatura y
        quedó en 0, muere en el acto (sección 3.4). Si no, no hace nada."""
        if isinstance(entity, Creature) and not entity.alive:
            self.remove_creature(entity)

    # parte 3: objetos -> el World los quita si se agotan

    def remove_depleted_objects(self) -> None:
        for cell in self.cells():
            if cell.occupant is not None and not cell.occupant.is_dead() and cell.occupant.is_empty():
                cell.clear()
    
    
    # depuración en consola

    def render(self) -> str:
        """El mapa como texto, usando el char de cada entidad."""
        return "\n".join(
            "".join(cell.top().char for cell in row) for row in self.grid
        )