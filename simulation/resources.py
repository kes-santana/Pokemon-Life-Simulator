#coordinador general que une a todos esos loaders en el orden exacto que exige el proyecto al arrancar 
# primero lee los terrenos, luego los objetos, después los mapas y 
# finalmente las criaturas, aplicando la resiliencia para que si un archivo falla, 
# se reporte con su línea y la aplicación siga viva.

# es la parte del simulation que arranca con la parte inicial
from dataclasses import dataclass, field
from pathlib import Path

from shared.errors import LoadError
from loaders.library import TileLibrary
from loaders.map_loader import load_maps
from loaders.creatures_loaders import CreatureLibrary


@dataclass
class Resources:
    tiles: TileLibrary
    maps: dict[str, Path]
    creatures: CreatureLibrary
    errors: list[LoadError] = field(default_factory=list)   # todo lo que fue al log


def load_resources(base_path: Path, compile_fn) -> Resources:
    """carga en el orden del enunciado: terrenos, objetos, mapas, criaturas."""
    tiles = TileLibrary()
    tiles.load(base_path / "terrains", base_path / "objects")

    maps, map_errors = load_maps(base_path / "maps", tiles)

    creatures = CreatureLibrary()
    creatures.load(base_path / "creatures", compile_fn)

    errors = tiles.errors + map_errors + creatures.errors
    return Resources(tiles, maps, creatures, errors)